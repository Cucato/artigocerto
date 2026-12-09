"""Métricas da avaliação: resultados coletados → os números da tabela.

Núcleo do RAG (CLAUDE.md, "Regra de aprendizado"); o conceito está em docs/conceitos/avaliacao.md.
"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass

from artigocerto.avaliacao.coleta import ResultadoColetado

K_RECALL = 5


@dataclass(frozen=True)
class Metricas:
    """Frações entre 0 e 1; None quando a métrica não se aplica à execução."""

    recall_em_5: float | None
    """Recuperação: Perguntas respondíveis com algum artigo esperado nos 5 primeiros Trechos."""
    mrr: float | None
    """Recuperação: média de 1/posição do primeiro Trecho de artigo esperado (0 se não veio)."""
    acerto_de_artigo: float | None
    """Geração: Perguntas respondíveis com alguma Citação válida de artigo esperado."""
    acerto_de_dispositivo: float | None
    """Geração: das respondíveis com Dispositivos esperados, as que citaram algum deles."""
    citacoes_invalidas: int | None
    """Geração: total de ids inventados pelo LLM (descartados pela validação)."""
    recusa_correta: float | None
    """Geração: Perguntas não respondíveis que terminaram em Recusa."""
    recusa_indevida: float | None
    """Geração: Perguntas respondíveis que terminaram em Recusa."""
    latencia_busca_p50_ms: float
    latencia_busca_p95_ms: float
    latencia_llm_p50_ms: float | None
    latencia_llm_p95_ms: float | None


def calcular_metricas(resultados: Sequence[ResultadoColetado]) -> Metricas:
    """Calcula as métricas de uma execução do `avaliar` (issue #17).

    Função pura. O que ela garante (decisões registradas em tests/test_metricas.py):

    - Métricas de recuperação olham só `trechos` (ordem da busca) e os artigos esperados; elas
      existem também no modo só de recuperação.
    - Métricas de geração olham só os resultados em que o LLM rodou (`recusa` não None); no modo
      só de recuperação ficam todas None.
    - Uma métrica sem nenhuma Pergunta no denominador fica None, nunca 0 nem divisão por zero
      (ex.: um Conjunto sem Perguntas não respondíveis não tem Recusa correta).
    - Na posição do MRR e no recall@5 conta a posição do Trecho; várias janelas do mesmo artigo
      ocupam várias posições.
    - Acerto de artigo e de Dispositivo dividem por todas as respondíveis (com Dispositivos
      esperados, no segundo caso): uma Recusa conta como erro, mesmo que traga Citações.
    - Acerto de Dispositivo exige o id exato de um Dispositivo esperado.
    - Latências em milissegundos; percentis pela posição mais próxima (*nearest rank*), sobre
      todas as Perguntas da execução.
    """
    if not resultados:
        raise ValueError("nenhum resultado para medir")
    respondiveis = [r for r in resultados if r.pergunta.respondivel]
    com_llm = [r for r in resultados if r.recusa is not None]
    respondiveis_com_llm = [r for r in com_llm if r.pergunta.respondivel]
    nao_respondiveis_com_llm = [r for r in com_llm if not r.pergunta.respondivel]
    latencias_llm = [r.latencia_llm_ms for r in com_llm if r.latencia_llm_ms is not None]

    return Metricas(
        recall_em_5=_fracao(
            respondiveis, lambda r: (p := _posicao_do_esperado(r)) is not None and p <= K_RECALL
        ),
        mrr=_media(respondiveis, _reciprocal_rank),
        acerto_de_artigo=_fracao(respondiveis_com_llm, _citou_artigo_esperado),
        acerto_de_dispositivo=_fracao(
            [r for r in respondiveis_com_llm if r.pergunta.dispositivos],
            _citou_dispositivo_esperado,
        ),
        citacoes_invalidas=(sum(len(r.citacoes_invalidas) for r in com_llm) if com_llm else None),
        recusa_correta=_fracao(nao_respondiveis_com_llm, lambda r: bool(r.recusa)),
        recusa_indevida=_fracao(respondiveis_com_llm, lambda r: bool(r.recusa)),
        latencia_busca_p50_ms=_percentil([r.latencia_busca_ms for r in resultados], 50),
        latencia_busca_p95_ms=_percentil([r.latencia_busca_ms for r in resultados], 95),
        latencia_llm_p50_ms=_percentil(latencias_llm, 50) if latencias_llm else None,
        latencia_llm_p95_ms=_percentil(latencias_llm, 95) if latencias_llm else None,
    )


def _posicao_do_esperado(resultado: ResultadoColetado) -> int | None:
    """Posição (a partir de 1) do primeiro Trecho de um artigo esperado; None se nenhum veio."""
    for posicao, trecho in enumerate(resultado.trechos, start=1):
        if trecho.artigo in resultado.pergunta.artigos:
            return posicao
    return None


def _reciprocal_rank(resultado: ResultadoColetado) -> float:
    posicao = _posicao_do_esperado(resultado)
    return 0.0 if posicao is None else 1 / posicao


def _ids_citados(resultado: ResultadoColetado) -> set[str]:
    return {i for citacao in resultado.citacoes for i in citacao.dispositivos}


def _citou_artigo_esperado(resultado: ResultadoColetado) -> bool:
    # Id de Dispositivo = id do artigo + "_" + resto ("cdc:art49_cpt"), como em conjunto.py.
    return not resultado.recusa and any(
        i.startswith(f"{artigo}_")
        for i in _ids_citados(resultado)
        for artigo in resultado.pergunta.artigos
    )


def _citou_dispositivo_esperado(resultado: ResultadoColetado) -> bool:
    return not resultado.recusa and bool(
        _ids_citados(resultado) & set(resultado.pergunta.dispositivos)
    )


def _fracao(
    resultados: Sequence[ResultadoColetado], acertou: Callable[[ResultadoColetado], bool]
) -> float | None:
    return _media(resultados, lambda r: 1.0 if acertou(r) else 0.0)


def _media(
    resultados: Sequence[ResultadoColetado], valor: Callable[[ResultadoColetado], float]
) -> float | None:
    if not resultados:
        return None
    return sum(valor(r) for r in resultados) / len(resultados)


def _percentil(amostras: Sequence[float], percentil: int) -> float:
    """Posição mais próxima: o menor valor com pelo menos `percentil`% das amostras até ele.

    Devolve sempre uma latência que aconteceu. Aritmética inteira na posição, para 95% de 20
    dar exatamente a 19ª.
    """
    ordenadas = sorted(amostras)
    posicao = -(-percentil * len(ordenadas) // 100)
    return ordenadas[max(posicao, 1) - 1]
