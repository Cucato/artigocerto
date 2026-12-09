"""O caminho de uma Pergunta: recuperação (embedding + busca) e geração (prompt + LLM + validação).

O comando `avaliar` usa estas funções, e `POST /perguntas` (issue #9) vai usar as mesmas, para que
a avaliação meça exatamente o que a pessoa recebe.
"""

import asyncio
import time
from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass

from psycopg import AsyncConnection
from pydantic import BaseModel, Field, ValidationError

from artigocerto.busca.consultas import (
    IndexacaoAtiva,
    TrechoSimilar,
    buscar_similares,
    hidratar_trechos,
)
from artigocerto.busca.embedding import Vetores, Vetorizador
from artigocerto.busca.modelos import TrechoRecuperado
from artigocerto.resposta.llm import ESQUEMA_SAIDA_LLM, LLM, Mensagem, SaidaInvalidaDoLLM
from artigocerto.resposta.prompt import montar_prompt

TAMANHO_MAXIMO_PERGUNTA = 500
LIMITE_TRECHOS = 20

Buscador = Callable[[AsyncConnection, IndexacaoAtiva, Vetores, int], Awaitable[list[TrechoSimilar]]]
Montador = Callable[[str, Sequence[TrechoRecuperado]], list[Mensagem]]


@dataclass(frozen=True)
class Recuperacao:
    trechos: list[TrechoRecuperado]
    """Do mais próximo ao mais distante da Pergunta."""
    segundos: float
    """Embedding da Pergunta, consulta e hidratação."""


async def recuperar(
    conexao: AsyncConnection,
    vetorizador: Vetorizador,
    indexacao: IndexacaoAtiva,
    pergunta: str,
    limite: int = LIMITE_TRECHOS,
    buscar: Buscador = buscar_similares,
) -> Recuperacao:
    inicio = time.perf_counter()
    # O embedding ocupa a CPU por dezenas de milissegundos: fora do laço de eventos.
    vetores = await asyncio.to_thread(vetorizador.vetorizar_perguntas, [pergunta])
    similares = await buscar(conexao, indexacao, vetores[0], limite)
    trechos = await hidratar_trechos(conexao, similares)
    return Recuperacao(trechos, time.perf_counter() - inicio)


class _CitacaoDoLLM(BaseModel):
    marcador: int
    dispositivos: list[str] = Field(min_length=1)


class _SaidaDoLLM(BaseModel):
    encontrou: bool
    resposta: str
    citacoes: list[_CitacaoDoLLM]


@dataclass(frozen=True)
class Citacao:
    marcador: int
    dispositivos: tuple[str, ...]
    """Ids citáveis, todos entre os Dispositivos recuperados."""


@dataclass(frozen=True)
class Geracao:
    encontrou: bool
    """O que o LLM disse sobre haver base no contexto."""
    resposta: str
    citacoes: tuple[Citacao, ...]
    """Só as que sobraram com pelo menos um id válido."""
    citacoes_invalidas: tuple[str, ...]
    """Ids devolvidos pelo LLM que não estão entre os recuperados: descartados e contados."""
    segundos: float
    """Só a chamada ao LLM."""

    @property
    def recusa(self) -> bool:
        """Sem base segundo o LLM, ou sem nenhuma Citação válida."""
        return not self.encontrou or not self.citacoes


async def gerar(
    llm: LLM,
    pergunta: str,
    trechos: Sequence[TrechoRecuperado],
    montar: Montador = montar_prompt,
) -> Geracao:
    mensagens = montar(pergunta, trechos)
    inicio = time.perf_counter()
    bruto = await llm.gerar_json(mensagens, ESQUEMA_SAIDA_LLM)
    segundos = time.perf_counter() - inicio
    try:
        saida = _SaidaDoLLM.model_validate(bruto)
    except ValidationError as erro:
        # Sem o conteúdo na mensagem: o LLM pode ter repetido a Pergunta.
        raise SaidaInvalidaDoLLM("a saída do LLM não segue ESQUEMA_SAIDA_LLM") from erro

    recuperados = {d.id_citavel for t in trechos for d in t.dispositivos}
    citacoes: list[Citacao] = []
    invalidas: list[str] = []
    for citacao in saida.citacoes:
        ids = tuple(dict.fromkeys(citacao.dispositivos))
        invalidas.extend(i for i in ids if i not in recuperados)
        validos = tuple(i for i in ids if i in recuperados)
        if validos:
            citacoes.append(Citacao(citacao.marcador, validos))
    return Geracao(
        encontrou=saida.encontrou,
        resposta=saida.resposta,
        citacoes=tuple(citacoes),
        citacoes_invalidas=tuple(invalidas),
        segundos=segundos,
    )
