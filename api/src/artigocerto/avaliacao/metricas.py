"""Métricas da avaliação: resultados coletados → os números da tabela.

Ponto de encaixe do núcleo do RAG: o Luan implementa (CLAUDE.md, "Regra de aprendizado").
Leia antes docs/conceitos/avaliacao.md.
"""

from collections.abc import Sequence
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

    Função pura. O que ela precisa garantir:

    - Métricas de recuperação olham só `trechos` (ordem da busca) e os artigos esperados; elas
      existem também no modo só de recuperação.
    - Métricas de geração ficam None no modo só de recuperação (`recusa is None` em todos).
    - Uma métrica sem nenhuma Pergunta no denominador fica None, nunca 0 nem divisão por zero
      (ex.: um Conjunto sem Perguntas não respondíveis não tem Recusa correta).
    - Na posição do MRR e no recall@5 conta a posição do Trecho; várias janelas do mesmo artigo
      ocupam várias posições.
    - Latências em milissegundos; percentis sobre todas as Perguntas da execução.

    Os docstrings de `Metricas` sugerem os denominadores; confirme ou mude, e registre a decisão
    nos testes, junto com o método de percentil.
    """
    raise NotImplementedError("métricas da avaliação: issue #17, implementadas pelo Luan")
