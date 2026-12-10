"""Métricas da avaliação: resultados coletados → os números da tabela.

Núcleo do RAG (CLAUDE.md, "Regra de aprendizado"); o conceito está em docs/conceitos/avaliacao.md.
"""

import re
from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum

from artigocerto.avaliacao.coleta import ResultadoColetado
from artigocerto.avaliacao.conjunto import pertence_ao_artigo
from artigocerto.resposta.fluxo import Citacao

K_RECALL = 5

_ID_CITAVEL = re.compile(r"\b[a-z0-9]+(?:-[a-z0-9]+)*:art\d[0-9a-z_-]*")
"""Qualquer id no formato `norma:artN...` ("cdc:art49", "cdc:art6_cpt_inc1"), exista ou não."""
_MARCADOR = re.compile(r"\[(\d+(?: *, *\d+)*)\]")
"""`[1]`, ou `[1, 2]` para dois marcadores juntos, como `cartoes._renumerar_marcadores` aceita."""


class ProblemaDeFormato(StrEnum):
    """O que impede a pessoa de ligar o texto da Resposta aos cartões de Citação."""

    ID_NO_TEXTO = "id no texto"
    MARCADOR_SEM_CITACAO = "marcador sem Citação"
    SEM_MARCADOR = "sem marcador"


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
    respostas_fora_do_formato: int | None
    """Geração: Respostas com id no texto, marcador sem Citação ou nenhum marcador."""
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
    - Citações inválidas contam ids distintos por Pergunta.
    - Respostas fora do formato contam só Respostas (numa Recusa a pessoa não vê o texto), uma
      vez cada, com qualquer problema de `problemas_de_formato`.
    - Latências em milissegundos; percentis pela posição mais próxima (*nearest rank*). Os da
      busca usam todas as Perguntas da execução; os do LLM, só as em que o LLM rodou. Uma
      Pergunta barrada pelo corte de similaridade (Recusa sem chamada ao LLM) tem
      `latencia_llm_ms` None e fica fora deles, mas conta na Recusa e na latência da busca.
    """
    if not resultados:
        raise ValueError("nenhum resultado para medir")
    posicoes = [_posicao_do_esperado(r) for r in resultados if r.pergunta.respondivel]
    com_llm = [r for r in resultados if r.recusa is not None]
    respondiveis_com_llm = [r for r in com_llm if r.pergunta.respondivel]
    nao_respondiveis_com_llm = [r for r in com_llm if not r.pergunta.respondivel]
    latencias_busca = [r.latencia_busca_ms for r in resultados]
    latencias_llm = [r.latencia_llm_ms for r in com_llm if r.latencia_llm_ms is not None]

    return Metricas(
        recall_em_5=_media([p is not None and p <= K_RECALL for p in posicoes]),
        mrr=_media([0.0 if p is None else 1 / p for p in posicoes]),
        acerto_de_artigo=_media([_citou_artigo_esperado(r) for r in respondiveis_com_llm]),
        acerto_de_dispositivo=_media(
            [
                _citou_dispositivo_esperado(r)
                for r in respondiveis_com_llm
                if r.pergunta.dispositivos
            ]
        ),
        # O mesmo id inventado em duas Citações da mesma Resposta é uma alucinação só.
        citacoes_invalidas=sum(len(set(r.citacoes_invalidas)) for r in com_llm)
        if com_llm
        else None,
        respostas_fora_do_formato=sum(bool(problemas_da_resposta(r)) for r in com_llm)
        if com_llm
        else None,
        recusa_correta=_media([bool(r.recusa) for r in nao_respondiveis_com_llm]),
        recusa_indevida=_media([bool(r.recusa) for r in respondiveis_com_llm]),
        latencia_busca_p50_ms=_percentil(latencias_busca, 50),
        latencia_busca_p95_ms=_percentil(latencias_busca, 95),
        latencia_llm_p50_ms=_percentil(latencias_llm, 50) if latencias_llm else None,
        latencia_llm_p95_ms=_percentil(latencias_llm, 95) if latencias_llm else None,
    )


def problemas_da_resposta(resultado: ResultadoColetado) -> list[ProblemaDeFormato] | None:
    """None se não houve Resposta: o LLM não rodou, ou houve Recusa e a pessoa não vê o texto."""
    if resultado.recusa is None or resultado.recusa:
        return None
    return problemas_de_formato(resultado.resposta or "", resultado.citacoes)


def problemas_de_formato(resposta: str, citacoes: Sequence[Citacao]) -> list[ProblemaDeFormato]:
    """Os problemas do texto do LLM, na ordem de `ProblemaDeFormato`; vazio se nenhum.

    Olha o texto antes de `cartoes._renumerar_marcadores`, que conserta parte disso para a
    pessoa: mede se o LLM seguiu o prompt, como as Citações inválidas medem o que a validação
    descartou. `citacoes` são as que sobraram da validação: um marcador cuja Citação só tinha
    ids inventados não tem cartão, e conta como marcador sem Citação.
    """
    marcadores = {int(n) for grupo in _MARCADOR.findall(resposta) for n in grupo.split(",")}
    problemas = []
    if _ID_CITAVEL.search(resposta):
        problemas.append(ProblemaDeFormato.ID_NO_TEXTO)
    if marcadores - {c.marcador for c in citacoes}:
        problemas.append(ProblemaDeFormato.MARCADOR_SEM_CITACAO)
    if not marcadores:
        problemas.append(ProblemaDeFormato.SEM_MARCADOR)
    return problemas


def _posicao_do_esperado(resultado: ResultadoColetado) -> int | None:
    """Posição (a partir de 1) do primeiro Trecho de um artigo esperado; None se nenhum veio."""
    for posicao, trecho in enumerate(resultado.trechos, start=1):
        if trecho.artigo in resultado.pergunta.artigos:
            return posicao
    return None


def _ids_citados(resultado: ResultadoColetado) -> set[str]:
    return {i for citacao in resultado.citacoes for i in citacao.dispositivos}


def _citou_artigo_esperado(resultado: ResultadoColetado) -> bool:
    return not resultado.recusa and any(
        pertence_ao_artigo(i, artigo)
        for i in _ids_citados(resultado)
        for artigo in resultado.pergunta.artigos
    )


def _citou_dispositivo_esperado(resultado: ResultadoColetado) -> bool:
    return not resultado.recusa and bool(
        _ids_citados(resultado) & set(resultado.pergunta.dispositivos)
    )


def _media(valores: Sequence[float]) -> float | None:
    """Média; de booleanos, a fração de acertos. None sem nenhum valor no denominador."""
    return sum(valores) / len(valores) if valores else None


def _percentil(amostras: Sequence[float], percentil: int) -> float:
    """Posição mais próxima: o menor valor com pelo menos `percentil`% das amostras até ele.

    Devolve sempre uma latência que aconteceu. Aritmética inteira na posição, para 95% de 20
    dar exatamente a 19ª.
    """
    ordenadas = sorted(amostras)
    posicao = -(-percentil * len(ordenadas) // 100)
    return ordenadas[max(posicao, 1) - 1]
