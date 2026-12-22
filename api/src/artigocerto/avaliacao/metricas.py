"""Métricas da avaliação: resultados coletados → os números da tabela.

Núcleo do RAG (CLAUDE.md, "Regra de aprendizado"); o conceito está em docs/conceitos/avaliacao.md.
"""

import math
import re
import statistics
from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum

from artigocerto.avaliacao.coleta import ResultadoColetado, TrechoColetado
from artigocerto.avaliacao.conjunto import TipoDePergunta, pertence_ao_artigo
from artigocerto.resposta.fluxo import Citacao

K_RECALL = 5
POSICAO_DO_FUNDO = 10
"""A diferença de distância é entre o 1º Trecho e este: longe do topo, dentro dos 20 da busca."""
NAO_RESPONDIVEIS = "nao_respondiveis"
"""O grupo das Perguntas de todos os Tipos não respondíveis, na distribuição de distâncias."""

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
    latencia_reescrita_p50_ms: float | None = None
    """Só a chamada ao LLM da reescrita (#108); None sem reescrita e nos resultados antigos."""
    latencia_reescrita_p95_ms: float | None = None
    falhas_do_llm: int | None = None
    """Geração: Perguntas em que a saída do LLM não passou na validação (#114); None sem o LLM e
    nos resultados antigos."""
    tokens_de_entrada_medio: float | None = None
    """Média por chamada da Resposta, quando o LLM informa os tokens (#114)."""
    tokens_de_saida_medio: float | None = None
    custo_de_tabela_medio_usd: float | None = None
    """Média por chamada, ao preço pago do catálogo (llm-por-api.md, seção 8); None sem preço."""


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
      ocupam várias posições. Um Trecho é de um artigo esperado se cobre algum Dispositivo
      dele (`trecho_do_artigo`), mesmo que o artigo do Trecho seja outro (#70).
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
      Os da reescrita (#108) usam as Perguntas que foram reescritas, inclusive as em que a
      reescrita falhou e a busca voltou para a Pergunta original: o tempo foi gasto.
    - Uma falha do LLM (#114) conta como Pergunta em que o LLM rodou: erro no Acerto, fora da
      Recusa correta e da indevida (não houve Recusa), fora das Respostas fora do formato (não
      houve Resposta) e dentro dos percentis do LLM (llm-por-api.md, seção 6).
    - Tokens e custo são médias das chamadas que os informaram; None se nenhuma informou.
    """
    if not resultados:
        raise ValueError("nenhum resultado para medir")
    respondiveis = [r for r in resultados if r.pergunta.respondivel]
    com_llm = [r for r in resultados if r.rodou_o_llm]
    respondiveis_com_llm = [r for r in com_llm if r.pergunta.respondivel]
    nao_respondiveis_com_llm = [r for r in com_llm if not r.pergunta.respondivel]
    latencias_busca = [r.latencia_busca_ms for r in resultados]
    latencias_llm = [r.latencia_llm_ms for r in com_llm if r.latencia_llm_ms is not None]
    latencias_reescrita = [
        r.latencia_reescrita_ms for r in resultados if r.latencia_reescrita_ms is not None
    ]
    usos = [r.uso_do_llm for r in com_llm if r.uso_do_llm is not None]

    return Metricas(
        recall_em_5=_media([acertou_em_k(r) for r in respondiveis]),
        mrr=_media([reciproca(r) for r in respondiveis]),
        acerto_de_artigo=_media([citou_artigo_esperado(r) for r in respondiveis_com_llm]),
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
        latencia_busca_p50_ms=percentil(latencias_busca, 50),
        latencia_busca_p95_ms=percentil(latencias_busca, 95),
        latencia_llm_p50_ms=percentil(latencias_llm, 50) if latencias_llm else None,
        latencia_llm_p95_ms=percentil(latencias_llm, 95) if latencias_llm else None,
        latencia_reescrita_p50_ms=percentil(latencias_reescrita, 50)
        if latencias_reescrita
        else None,
        latencia_reescrita_p95_ms=percentil(latencias_reescrita, 95)
        if latencias_reescrita
        else None,
        falhas_do_llm=sum(r.falha_do_llm is not None for r in com_llm) if com_llm else None,
        tokens_de_entrada_medio=_media(
            [u.tokens_entrada for u in usos if u.tokens_entrada is not None]
        ),
        tokens_de_saida_medio=_media([u.tokens_saida for u in usos if u.tokens_saida is not None]),
        custo_de_tabela_medio_usd=_media(
            [u.custo_de_tabela_usd for u in usos if u.custo_de_tabela_usd is not None]
        ),
    )


def distancia_do_1o(resultado: ResultadoColetado) -> float | None:
    """Distância do Trecho mais próximo, antes do corte; None se a busca não devolveu nenhum.

    A menor das distâncias, e não a primeira: na léxica e na híbrida, a ordem da busca não é por
    distância (#107). É ela que decide a Recusa pelo corte; na vetorial, é a do 1º Trecho, e na
    híbrida, a mesma da vetorial (docs/conceitos/busca-lexica-e-rrf.md, seção 6.1).
    """
    return min(resultado.distancias) if resultado.distancias else None


def diferenca_do_1o_ao_10o(resultado: ResultadoColetado) -> float | None:
    """Distância do 10º Trecho menos a do 1º: grande se o 1º se destaca, pequena num platô.

    None com menos de 10 Trechos (só num Acervo minúsculo). Ver docs/conceitos/avaliacao.md,
    seção 10.2. Sobre as distâncias em ordem crescente: na vetorial, é a ordem da busca; na
    léxica e na híbrida, mede o espalhamento dos Trechos devolvidos, que não se compara com o pico
    ou o platô da vetorial (#107).
    """
    if len(resultado.distancias) < POSICAO_DO_FUNDO:
        return None
    ordenadas = sorted(resultado.distancias)
    return ordenadas[POSICAO_DO_FUNDO - 1] - ordenadas[0]


@dataclass(frozen=True)
class Resumo:
    perguntas: int
    """Quantas Perguntas do grupo têm a medida (todas, quando a busca devolveu 10 Trechos)."""
    minimo: float
    mediana: float
    maximo: float


@dataclass(frozen=True)
class DistanciasDoGrupo:
    grupo: str
    """Um Tipo de pergunta (`respondivel`, ...) ou `NAO_RESPONDIVEIS`, os quatro juntos."""
    distancia_do_1o: Resumo
    """Todo grupo da distribuição tem pelo menos uma Pergunta com distância."""
    diferenca_do_1o_ao_10o: Resumo | None
    """None se nenhuma Pergunta do grupo tem 10 Trechos."""


def distancias_por_tipo(resultados: Sequence[ResultadoColetado]) -> list[DistanciasDoGrupo]:
    """Mínimo, mediana e máximo das duas distâncias, por Tipo de pergunta (#45, #68).

    Função pura. Os Tipos vêm na ordem de `TipoDePergunta`, e depois as não respondíveis
    juntas, se houver alguma. Um Tipo sem nenhuma Pergunta com distância (resultado antigo)
    fica de fora, em vez de aparecer com zeros. A mediana é a de `statistics.median`: com
    número par de Perguntas, a média das duas do meio.
    """
    grupos: list[tuple[str, list[ResultadoColetado]]] = [
        (tipo.value, [r for r in resultados if r.pergunta.tipo is tipo]) for tipo in TipoDePergunta
    ]
    nao_respondiveis = [r for r in resultados if not r.pergunta.respondivel]
    if nao_respondiveis:
        grupos.append((NAO_RESPONDIVEIS, nao_respondiveis))
    distribuicao = []
    for grupo, membros in grupos:
        distancia = resumir([distancia_do_1o(r) for r in membros])
        if distancia is not None:
            diferenca = resumir([diferenca_do_1o_ao_10o(r) for r in membros])
            distribuicao.append(DistanciasDoGrupo(grupo, distancia, diferenca))
    return distribuicao


def resumir(valores: Sequence[float | None]) -> Resumo | None:
    """Mínimo, mediana e máximo dos valores medidos (os None ficam de fora); None se nenhum."""
    medidos = [v for v in valores if v is not None]
    if not medidos:
        return None
    return Resumo(len(medidos), min(medidos), statistics.median(medidos), max(medidos))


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


def trecho_do_artigo(trecho: TrechoColetado, artigo: str) -> bool:
    """O Trecho é do artigo se o artigo dele for esse, ou se cobrir algum Dispositivo dele (#70).

    No v1, todos os Dispositivos são do artigo do Trecho, e as duas condições coincidem. Uma
    janela do chunking ingênuo pode cobrir Dispositivos de vários artigos
    (docs/conceitos/chunking.md, seção 5.4). Usa `pertence_ao_artigo`, como o Acerto de artigo.
    """
    return trecho.artigo == artigo or any(
        pertence_ao_artigo(d, artigo) for d in trecho.dispositivos
    )


def artigos_do_trecho(trecho: TrechoColetado) -> tuple[str, ...]:
    """O artigo do Trecho e os dos Dispositivos que ele cobre, sem repetir: para as tabelas.

    O artigo de um Dispositivo é o id dele até o primeiro "_" ("cdc:art49_cpt" → "cdc:art49").
    As métricas não dependem disto: usam `trecho_do_artigo`.
    """
    return tuple(dict.fromkeys([trecho.artigo, *(d.split("_", 1)[0] for d in trecho.dispositivos)]))


def posicao_do_esperado(resultado: ResultadoColetado) -> int | None:
    """Posição (a partir de 1) do primeiro Trecho de um artigo esperado; None se nenhum veio."""
    for posicao, trecho in enumerate(resultado.trechos, start=1):
        if any(trecho_do_artigo(trecho, artigo) for artigo in resultado.pergunta.artigos):
            return posicao
    return None


def acertou_em_k(resultado: ResultadoColetado) -> float:
    """1 se o artigo esperado veio nos 5 primeiros Trechos: o recall@5 de uma Pergunta."""
    posicao = posicao_do_esperado(resultado)
    return float(posicao is not None and posicao <= K_RECALL)


def reciproca(resultado: ResultadoColetado) -> float:
    """1/posição do artigo esperado, 0 se não veio: o MRR de uma Pergunta."""
    posicao = posicao_do_esperado(resultado)
    return 0.0 if posicao is None else 1 / posicao


def chance_de_acaso(ganhos: int, perdas: int) -> float:
    """Chance de acaso de um desequilíbrio tão grande quanto `ganhos` contra `perdas` (#69).

    Teste exato bicaudal (o de McNemar, quando o que se compara é acerto e erro): se duas
    execuções fossem igualmente boas, cada Pergunta em que elas discordam iria para um lado ou
    para o outro com 50% de chance, como uma moeda. As Perguntas em que concordam não contam. Ver
    docs/conceitos/modelos-de-embedding.md, seção 7.
    """
    lances = ganhos + perdas
    if lances == 0:
        return 1.0
    casos = sum(math.comb(lances, k) for k in range(min(ganhos, perdas) + 1))
    cauda = casos / (1 << lances)
    return min(1.0, 2 * cauda)


def _ids_citados(resultado: ResultadoColetado) -> set[str]:
    return {i for citacao in resultado.citacoes for i in citacao.dispositivos}


def citou_artigo_esperado(resultado: ResultadoColetado) -> bool:
    """Alguma Citação válida de um artigo esperado; uma Recusa ou uma falha do LLM não citam."""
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


def percentil(amostras: Sequence[float], p: int) -> float:
    """Posição mais próxima: o menor valor com pelo menos `p`% das amostras até ele.

    Devolve sempre uma latência que aconteceu. Aritmética inteira na posição, para 95% de 20
    dar exatamente a 19ª.
    """
    ordenadas = sorted(amostras)
    posicao = -(-p * len(ordenadas) // 100)
    return ordenadas[max(posicao, 1) - 1]
