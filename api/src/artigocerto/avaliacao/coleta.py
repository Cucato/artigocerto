"""Roda cada Pergunta do Conjunto de avaliação pelo mesmo caminho da API e guarda o que saiu."""

from collections.abc import Sequence
from dataclasses import dataclass, replace

from psycopg import AsyncConnection

from artigocerto.avaliacao.conjunto import PerguntaDeAvaliacao
from artigocerto.avaliacao.consultas import (
    DescricaoDaIndexacao,
    descrever_indexacao_ativa,
    ids_fora_do_acervo,
)
from artigocerto.busca.consultas import buscar_similares
from artigocerto.busca.embedding import Vetorizador
from artigocerto.resposta.fluxo import (
    CORTE_DISTANCIA,
    Buscador,
    Citacao,
    Montador,
    gerar,
    recuperar,
)
from artigocerto.resposta.llm import LLM
from artigocerto.resposta.prompt import montar_prompt


class AvaliacaoImpossivel(Exception):
    pass


@dataclass(frozen=True)
class TrechoColetado:
    trecho_id: int
    artigo: str
    """Id citável do artigo do Trecho ("cdc:art49"): várias janelas repetem o mesmo artigo."""
    dispositivos: tuple[str, ...]
    distancia: float


@dataclass(frozen=True)
class ResultadoColetado:
    """O que uma Pergunta produziu; é a entrada das métricas."""

    pergunta: PerguntaDeAvaliacao
    trechos: tuple[TrechoColetado, ...]
    """Na ordem da busca: o primeiro é o mais próximo da Pergunta."""
    latencia_busca_ms: float
    recusa: bool | None = None
    """None no modo só de recuperação (o LLM não rodou), como os campos abaixo."""
    resposta: str | None = None
    citacoes: tuple[Citacao, ...] = ()
    citacoes_invalidas: tuple[str, ...] = ()
    latencia_llm_ms: float | None = None
    """None também quando o corte de similaridade recusou sem chamar o LLM."""


@dataclass(frozen=True)
class Coleta:
    indexacao: DescricaoDaIndexacao
    resultados: list[ResultadoColetado]


async def coletar(
    conexao: AsyncConnection,
    conjunto: Sequence[PerguntaDeAvaliacao],
    vetorizador: Vetorizador,
    llm: LLM | None,
    buscar: Buscador = buscar_similares,
    montar: Montador = montar_prompt,
    corte_distancia: float = CORTE_DISTANCIA,
) -> Coleta:
    """Roda o Conjunto de avaliação; sem `llm`, só a recuperação (modo do CI noturno)."""
    indexacao = await descrever_indexacao_ativa(conexao)
    if indexacao is None:
        raise AvaliacaoImpossivel("não há Indexação ativa; rode `indexar`")
    if indexacao.hash_modelo != vetorizador.identidade.hash:
        raise AvaliacaoImpossivel(
            f"a Indexação ativa ({indexacao.id}) foi feita com outro modelo de embedding"
        )
    esperados = {i for p in conjunto for i in (*p.artigos, *p.dispositivos, *p.decisivos)}
    if inexistentes := await ids_fora_do_acervo(conexao, esperados):
        raise AvaliacaoImpossivel(
            "ids esperados que não existem no Acervo (ou não estão vigentes): "
            + ", ".join(sorted(inexistentes))
        )

    resultados = []
    for pergunta in conjunto:
        recuperacao = await recuperar(
            conexao,
            vetorizador,
            indexacao.ativa,
            pergunta.pergunta,
            buscar=buscar,
            corte_distancia=corte_distancia,
        )
        resultado = ResultadoColetado(
            pergunta=pergunta,
            trechos=tuple(
                TrechoColetado(
                    t.trecho_id,
                    t.artigo_id_citavel,
                    tuple(d.id_citavel for d in t.dispositivos),
                    t.distancia,
                )
                for t in recuperacao.trechos
            ),
            latencia_busca_ms=recuperacao.segundos * 1000,
        )
        if llm is not None:
            geracao = await gerar(llm, pergunta.pergunta, recuperacao.trechos, montar)
            resultado = replace(
                resultado,
                recusa=geracao.recusa,
                resposta=geracao.resposta,
                citacoes=geracao.citacoes,
                citacoes_invalidas=geracao.citacoes_invalidas,
                latencia_llm_ms=None if geracao.segundos is None else geracao.segundos * 1000,
            )
        resultados.append(resultado)
    return Coleta(indexacao, resultados)
