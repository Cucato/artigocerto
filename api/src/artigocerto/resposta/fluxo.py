"""O caminho de uma Pergunta: recuperação (embedding + busca) e geração (prompt + LLM + validação).

O comando `avaliar` e `POST /perguntas` usam as mesmas funções, com o mesmo corte de similaridade,
para que a avaliação meça exatamente o que a pessoa recebe.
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
    buscar_lexicos,
    buscar_similares,
    distancias_ate,
    hidratar_trechos,
    textos_dos_trechos,
)
from artigocerto.busca.embedding import Vetores, Vetorizador
from artigocerto.busca.fusao import fundir_por_rrf
from artigocerto.busca.modelos import Busca, TrechoRecuperado
from artigocerto.busca.reranking import Reranking, reordenar, uma_janela_por_artigo
from artigocerto.resposta.llm import ESQUEMA_SAIDA_LLM, LLM, Mensagem, SaidaInvalidaDoLLM
from artigocerto.resposta.prompt import montar_prompt
from artigocerto.resposta.reescrita import PerguntaReescrita, Reescrita, reescrever

TAMANHO_MAXIMO_PERGUNTA = 500
LIMITE_TRECHOS = 20
CORTE_DISTANCIA = 0.75
"""Corte de similaridade frouxo: Trechos mais distantes que isto da Pergunta nem chegam ao LLM.

Só barra o obviamente sem relação. Medido com o EmbeddingGemma no Acervo da fase 1: Perguntas
respondíveis têm o Trecho mais próximo entre 0,43 e 0,47 (e o 20º abaixo de 0,67); receita de
bolo, futebol, manipulação e texto sem sentido ficam acima de 0,78. A calibração é da fase 2.
"""

Buscador = Callable[[AsyncConnection, IndexacaoAtiva, Vetores, int], Awaitable[list[TrechoSimilar]]]
Montador = Callable[[str, Sequence[TrechoRecuperado]], list[Mensagem]]


@dataclass(frozen=True)
class Recuperacao:
    trechos: list[TrechoRecuperado]
    """Na ordem da busca (na vetorial, do mais próximo ao mais distante da Pergunta) ou, com o
    reranker, na ordem dele; só os que passaram do corte."""
    segundos: float
    """Embedding da Pergunta, consulta, reranker (se houver) e hidratação; sem a reescrita, que
    tem o seu tempo."""
    distancias: tuple[float, ...] = ()
    """Distâncias até a Pergunta original de tudo o que a busca devolveu, na ordem dela e antes
    do corte (#68): a avaliação as grava para calibrar o corte, inclusive quando ele barra a
    Pergunta inteira. Na léxica, na híbrida e com a reescrita, a ordem não é por distância
    (#107, #108). O reranker não mexe nelas (#109)."""
    reescrita: PerguntaReescrita | None = None
    """O que a reescrita produziu (#108); None quando ela está desligada, como na API."""


async def recuperar(
    conexao: AsyncConnection,
    vetorizador: Vetorizador,
    indexacao: IndexacaoAtiva,
    pergunta: str,
    limite: int = LIMITE_TRECHOS,
    buscar: Buscador = buscar_similares,
    corte_distancia: float = CORTE_DISTANCIA,
    busca: Busca = Busca.VETORIAL,
    reescrita: Reescrita | None = None,
    llm: LLM | None = None,
    reranking: Reranking | None = None,
) -> Recuperacao:
    """Reescrita opcional, embedding, busca, corte de similaridade, reranker opcional e hidratação.

    `buscar` é a busca vetorial, trocável nos testes; ela roda na vetorial e na híbrida. A
    léxica é sempre `buscar_lexicos`, e a híbrida pede as duas com o mesmo `limite`.

    Com `reescrita`, o `llm` reescreve a Pergunta antes da busca (#108,
    docs/conceitos/reescrita-da-pergunta.md): na `so`, a busca usa só o texto reescrito; na
    `fusao`, funde pelo RRF a busca da Pergunta e a da reescrita, e a da Pergunta desempata. Se
    a reescrita falha, a busca é a da Pergunta original, como sem reescrita.

    O corte vale para cada Trecho, pela distância vetorial até a Pergunta original, em qualquer
    `busca` e com ou sem reescrita: sem nenhum Trecho dentro dele, a lista fica vazia e a
    Pergunta vira Recusa sem o LLM. A reescrita nunca tira uma Recusa pelo corte, em nenhuma
    busca: nenhum Trecho fica mais perto da Pergunta que o mais próximo do Acervo. Na `so`, ela
    pode acrescentar uma; na vetorial com a `fusao`, a Recusa pelo corte é exatamente a de sem
    reescrita, porque o 1º da vetorial fica entre os fundidos (reescrita-da-pergunta.md, seção
    6). Na híbrida, sem reescrita, a Recusa pelo corte é a da vetorial (busca-lexica-e-rrf.md,
    seção 6); com a `fusao`, ela funde duas vezes e só vale a primeira garantia.

    O reranker roda depois do corte e só reordena o que passou dele (docs/conceitos/reranking.md,
    seção 4): os Trechos são os mesmos, e a Recusa pelo corte também. Com nenhum Trecho ou um só,
    não há o que reordenar, e o modelo não roda. Com a reescrita, o reranker lê a Pergunta
    original, como o corte e a Resposta. A API não usa reranker (#109).
    """
    if reescrita is not None and llm is None:
        raise ValueError("a reescrita da Pergunta precisa de um LLM")
    reescrita_feita = None if llm is None or reescrita is None else await reescrever(llm, pergunta)
    consulta = None if reescrita_feita is None else reescrita_feita.consulta

    inicio = time.perf_counter()
    # O embedding ocupa a CPU por dezenas de milissegundos: fora do laço de eventos. A Pergunta
    # vai sozinha, como sem reescrita, para que o vetor dela seja exatamente o de sempre.
    vetor = (await asyncio.to_thread(vetorizador.vetorizar_perguntas, [pergunta]))[0]
    if consulta is None:
        similares = await _buscar(conexao, indexacao, pergunta, vetor, limite, buscar, busca)
    else:
        vetor_da_consulta = (await asyncio.to_thread(vetorizador.vetorizar_perguntas, [consulta]))[
            0
        ]
        achados = await _buscar(
            conexao, indexacao, consulta, vetor_da_consulta, limite, buscar, busca
        )
        # A distância de cada Trecho passa a ser até a Pergunta original: é ela que o corte vê.
        da_reescrita = await distancias_ate(conexao, indexacao, vetor, achados)
        if reescrita is Reescrita.SO:
            similares = da_reescrita
        else:
            da_pergunta = await _buscar(conexao, indexacao, pergunta, vetor, limite, buscar, busca)
            similares = _fundir(da_pergunta, da_reescrita, limite)
    proximos = [s for s in similares if s.distancia <= corte_distancia]
    if reranking is not None and len(proximos) > 1:
        proximos = await _reordenar(conexao, reranking, pergunta, proximos)
    trechos = await hidratar_trechos(conexao, proximos)
    return Recuperacao(
        trechos,
        time.perf_counter() - inicio,
        tuple(s.distancia for s in similares),
        reescrita_feita,
    )


async def _buscar(
    conexao: AsyncConnection,
    indexacao: IndexacaoAtiva,
    texto: str,
    vetor: Vetores,
    limite: int,
    buscar: Buscador,
    busca: Busca,
) -> list[TrechoSimilar]:
    """Os Trechos de uma busca, com a distância até `vetor`."""
    if busca is Busca.VETORIAL:
        return await buscar(conexao, indexacao, vetor, limite)
    lexicos = await buscar_lexicos(conexao, indexacao, texto, vetor, limite)
    if busca is Busca.LEXICA:
        return lexicos
    vetoriais = await buscar(conexao, indexacao, vetor, limite)
    return _fundir(vetoriais, lexicos, limite)


def _fundir(
    primeira: list[TrechoSimilar], segunda: list[TrechoSimilar], limite: int
) -> list[TrechoSimilar]:
    """Os `limite` primeiros do RRF das duas listas; a primeira desempata.

    Um Trecho nas duas listas tem a mesma distância nas duas: é sempre até o mesmo vetor.
    """
    distancias = {s.trecho_id: s.distancia for s in (*primeira, *segunda)}
    ordem = fundir_por_rrf([[s.trecho_id for s in primeira], [s.trecho_id for s in segunda]])
    return [TrechoSimilar(i, distancias[i]) for i in ordem[:limite]]


async def _reordenar(
    conexao: AsyncConnection,
    reranking: Reranking,
    pergunta: str,
    similares: list[TrechoSimilar],
) -> list[TrechoSimilar]:
    textos = await textos_dos_trechos(conexao, [s.trecho_id for s in similares])
    # Um Trecho apagado entre a busca e esta consulta sairia na hidratação, como sem o reranker.
    presentes = [s for s in similares if s.trecho_id in textos]
    # As 20 inferências ocupam a CPU por centenas de milissegundos: fora do laço de eventos.
    pontuacoes = await asyncio.to_thread(
        reranking.reordenador.pontuar, pergunta, [textos[s.trecho_id].texto for s in presentes]
    )
    reordenados = reordenar(presentes, pontuacoes.tolist())
    if reranking.uma_janela_por_artigo:
        artigos = [textos[s.trecho_id].artigo_id for s in reordenados]
        reordenados = uma_janela_por_artigo(reordenados, artigos)
    return reordenados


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
    segundos: float | None
    """Só a chamada ao LLM; None quando o corte de similaridade dispensou a chamada."""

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
    if not trechos:
        # Nada passou do corte de similaridade: Recusa sem gastar uma chamada ao LLM.
        return Geracao(
            encontrou=False, resposta="", citacoes=(), citacoes_invalidas=(), segundos=None
        )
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
