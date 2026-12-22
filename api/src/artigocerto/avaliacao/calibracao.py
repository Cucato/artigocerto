"""Calibração do corte de similaridade (#45, #71): regras de Recusa simuladas sobre as distâncias.

Núcleo do RAG (CLAUDE.md, "Regra de aprendizado"); o conceito está em
docs/conceitos/corte-de-similaridade.md. Nada aqui chama o banco nem o LLM: as distâncias já
estão nos resultados do `avaliar`, gravadas antes do corte (#68).
"""

import math
from collections.abc import Sequence
from dataclasses import dataclass

from artigocerto.avaliacao.coleta import TOLERANCIA_DISTANCIA, ResultadoColetado
from artigocerto.avaliacao.comparacao import Medida
from artigocerto.avaliacao.conjunto import TipoDePergunta
from artigocerto.avaliacao.metricas import (
    diferenca_do_1o_ao_10o,
    distancia_do_1o,
    posicao_do_esperado,
)
from artigocerto.avaliacao.relatorio import (
    Execucao,
    formatar_corte,
    formatar_distancia,
    formatar_numero,
)
from artigocerto.busca.modelos import Busca

CORTES = (0.45, 0.50, 0.55, 0.60, 0.65, 0.70, 0.75)
"""Candidatos de corte pela distância do 1º Trecho: da mediana das respondíveis ao corte de hoje."""
DIFERENCAS = (0.02, 0.03, 0.04, 0.05, 0.06)
"""Candidatos de limite da diferença 1º–10º: as não respondíveis ficam entre 0,006 e 0,065."""
COMBINADAS = tuple(
    (corte, diferenca) for corte in (0.45, 0.50, 0.55) for diferenca in (0.04, 0.05, 0.06)
)
"""Longe **e** num platô: cortes abaixo da respondível mais distante, limites no meio do platô."""
FAIXA_DISTANCIA = 0.05
FAIXA_DIFERENCA = 0.02
LISTAR_ATE = 6
"""Acima disto, a tabela mostra só quantas Perguntas a regra barra, sem os ids."""


class CalibracaoImpossivel(Exception):
    pass


@dataclass(frozen=True)
class Regra:
    """Quando a Pergunta é barrada antes do LLM.

    Com `corte`, barra se a distância do 1º Trecho passar dele (igual passa, como no
    `recuperar`). Com `diferenca`, barra se a diferença 1º–10º ficar abaixo dela (sem a medida,
    menos de 10 Trechos, não barra). Com os dois, barra só se as duas condições valerem.
    """

    corte: float | None = None
    diferenca: float | None = None

    def __post_init__(self) -> None:
        if self.corte is None and self.diferenca is None:
            raise ValueError("a regra precisa de um corte, de uma diferença ou dos dois")

    @property
    def poda_o_contexto(self) -> bool:
        """Só o corte sozinho é o de produção, que também tira do prompt os Trechos acima dele.

        A diferença e a regra combinada seriam só uma porta: a Pergunta passa inteira ou não.
        """
        return self.corte is not None and self.diferenca is None

    def barra(self, resultado: ResultadoColetado) -> bool:
        if self.corte is not None:
            distancia = distancia_do_1o(resultado)
            if distancia is None or distancia <= self.corte:
                return False
        if self.diferenca is not None:
            diferenca = diferenca_do_1o_ao_10o(resultado)
            if diferenca is None or diferenca >= self.diferenca:
                return False
        return True

    def descrever(self) -> str:
        partes = []
        if self.corte is not None:
            partes.append(f"distância do 1º > {formatar_corte(self.corte)}")
        if self.diferenca is not None:
            partes.append(f"diferença 1º–10º < {formatar_corte(self.diferenca)}")
        return " e ".join(partes)


@dataclass(frozen=True)
class Simulacao:
    regra: Regra
    nao_respondiveis_barradas: tuple[str, ...]
    """A Recusa correta que a regra garante sozinha, sem depender do LLM."""
    respondiveis_barradas: tuple[str, ...]
    """A Recusa indevida que a regra cria sozinha."""
    esperado_podado: tuple[str, ...]
    """Respondíveis que passam, mas cujo 1º Trecho de artigo esperado fica acima do corte: o LLM
    não vê o artigo. Só com `regra.poda_o_contexto`; vazio nas outras regras."""


def simular(resultados: Sequence[ResultadoColetado], regra: Regra) -> Simulacao:
    """Aplica a regra às Perguntas, na ordem em que vieram. Função pura.

    Uma respondível sem o artigo esperado entre os Trechos gravados não conta como podada: o
    artigo já não estava lá, com corte ou sem.
    """
    barradas = [r for r in resultados if regra.barra(r)]
    podadas = []
    if regra.poda_o_contexto:
        assert regra.corte is not None
        for r in resultados:
            if not r.pergunta.respondivel or regra.barra(r):
                continue
            posicao = posicao_do_esperado(r)
            if posicao is not None and r.trechos[posicao - 1].distancia > regra.corte:
                podadas.append(r.pergunta.id)
    return Simulacao(
        regra=regra,
        nao_respondiveis_barradas=tuple(
            r.pergunta.id for r in barradas if not r.pergunta.respondivel
        ),
        respondiveis_barradas=tuple(r.pergunta.id for r in barradas if r.pergunta.respondivel),
        esperado_podado=tuple(podadas),
    )


def juntar(execucoes: Sequence[Execucao], maior_corte: float) -> list[ResultadoColetado]:
    """As Perguntas das execuções, cada uma uma vez, na ordem em que aparecem.

    Levanta `CalibracaoImpossivel` se as execuções forem de Indexações diferentes (as distâncias
    não se misturam), se alguma não tiver as distâncias (antes da #68), se alguma tiver rodado
    com um corte menor que `maior_corte` (os Trechos acima dele não foram gravados, e não se sabe
    se o artigo esperado estava lá), se a mesma Pergunta vier diferente em duas execuções, ou se
    alguma não for da busca vetorial com a Pergunta original (a calibração supõe os Trechos mais
    próximos da Pergunta, e a léxica, a híbrida e a reescrita da Pergunta devolvem outros, #107,
    #108), ou se alguma tiver reranker (a poda do contexto olha o primeiro Trecho do artigo
    esperado na ordem da busca vetorial, e o reranker muda essa ordem, #109).
    """
    if not execucoes:
        raise ValueError("nenhuma execução para calibrar")
    if outras := sorted({e.busca for e in execucoes if e.busca is not Busca.VETORIAL}):
        raise CalibracaoImpossivel(
            f"a calibração do corte só usa a busca vetorial, e há execuções da {', '.join(outras)}"
        )
    if reescritas := sorted({str(e.reescrita) for e in execucoes if e.reescrita is not None}):
        raise CalibracaoImpossivel(
            "a calibração do corte só usa a busca com a Pergunta original, e há execuções com a"
            f" reescrita {', '.join(reescritas)}"
        )
    if rerankers := sorted({e.reranker for e in execucoes if e.reranker is not None}):
        raise CalibracaoImpossivel(
            "a calibração do corte usa a ordem da busca vetorial, e há execuções com o reranker"
            f" {', '.join(rerankers)}"
        )
    indexacoes = {(e.coleta.indexacao.id, e.coleta.indexacao.hash_modelo) for e in execucoes}
    if len(indexacoes) > 1:
        raise CalibracaoImpossivel(
            "as execuções são de Indexações diferentes, e as distâncias de uma não se misturam"
            " com as de outra"
        )
    vistas: dict[str, ResultadoColetado] = {}
    for execucao in execucoes:
        corte = execucao.coleta.corte_distancia
        if corte is None or corte < maior_corte:
            raise CalibracaoImpossivel(
                f"a execução de {execucao.quando:%Y-%m-%d %H:%M} usou o corte"
                f" {formatar_corte(corte)}, menor que o candidato {formatar_corte(maior_corte)};"
                " rode o `avaliar` com CORTE_DISTANCIA=2"
            )
        for resultado in execucao.coleta.resultados:
            pergunta = resultado.pergunta
            if not resultado.distancias:
                raise CalibracaoImpossivel(
                    f"{pergunta.id} não tem as distâncias (resultado de antes da #68)"
                )
            anterior = vistas.get(pergunta.id)
            if anterior is None:
                vistas[pergunta.id] = resultado
            elif not _mesma_pergunta(anterior, resultado):
                raise CalibracaoImpossivel(
                    f"{pergunta.id} aparece em duas execuções com texto, Tipo ou distâncias"
                    " diferentes"
                )
    return list(vistas.values())


def _mesma_pergunta(a: ResultadoColetado, b: ResultadoColetado) -> bool:
    return (
        a.pergunta.pergunta == b.pergunta.pergunta
        and a.pergunta.tipo is b.pergunta.tipo
        and len(a.distancias) == len(b.distancias)
        and all(
            abs(x - y) <= TOLERANCIA_DISTANCIA
            for x, y in zip(a.distancias, b.distancias, strict=True)
        )
    )


def relatorio_de_calibracao(execucoes: Sequence[tuple[str, Execucao]]) -> str:
    """O relatório Markdown da calibração: distribuição por faixa e as regras simuladas.

    Função pura. Simula `CORTES`, `DIFERENCAS` e `COMBINADAS` sobre as Perguntas de
    `juntar`, que confere se as execuções podem ser misturadas.
    """
    maior_corte = max(CORTES + tuple(c for c, _ in COMBINADAS))
    resultados = juntar([e for _, e in execucoes], maior_corte)
    indexacao = execucoes[0][1].coleta.indexacao
    respondiveis = [r for r in resultados if r.pergunta.respondivel]
    nao_respondiveis = [r for r in resultados if not r.pergunta.respondivel]
    por_tipo = ", ".join(
        f"{tipo.value} {n}"
        for tipo in TipoDePergunta
        if (n := sum(r.pergunta.tipo is tipo for r in resultados))
    )
    linhas = [
        "# Calibração do corte de similaridade",
        "",
        "Gerado pelo `calibrar-corte`. Conceito em `docs/conceitos/corte-de-similaridade.md`.",
        "",
        f"- Indexação {indexacao.id}: {indexacao.modelo}",
        "- Execuções: " + ", ".join(f"`{nome}`" for nome, _ in execucoes),
        f"- Perguntas: {len(resultados)}, cada uma uma vez ({len(respondiveis)} respondíveis e"
        f" {len(nao_respondiveis)} não respondíveis: {por_tipo})",
        "",
        "Uma Pergunta é barrada quando a regra a recusa antes do LLM. Nas não respondíveis, isso"
        " é Recusa correta garantida sem o LLM; nas respondíveis, Recusa indevida criada pela"
        " regra. O corte sozinho também tira do prompt os Trechos acima dele: a última coluna"
        " conta as respondíveis que passam sem o artigo esperado.",
        "",
        *_pontas(respondiveis, nao_respondiveis),
        *_histograma(
            "Distância do 1º Trecho, por faixa",
            resultados,
            distancia_do_1o,
            FAIXA_DISTANCIA,
        ),
        *_histograma(
            "Diferença 1º–10º, por faixa",
            resultados,
            diferenca_do_1o_ao_10o,
            FAIXA_DIFERENCA,
        ),
        *_tabela(
            "Corte pela distância do 1º Trecho",
            resultados,
            [Regra(corte=c) for c in CORTES],
        ),
        *_tabela(
            "Limite da diferença 1º–10º",
            resultados,
            [Regra(diferenca=d) for d in DIFERENCAS],
        ),
        *_tabela(
            "Distância e diferença juntas (longe e num platô)",
            resultados,
            [Regra(corte=c, diferenca=d) for c, d in COMBINADAS],
        ),
    ]
    return "\n".join(linhas) + "\n"


def _pontas(
    respondiveis: Sequence[ResultadoColetado], nao_respondiveis: Sequence[ResultadoColetado]
) -> list[str]:
    """As duas pontas que decidem se um corte separa os grupos (avaliacao.md, seção 10.3)."""
    if not respondiveis or not nao_respondiveis:
        return []
    mais_distante = max(respondiveis, key=_distancia_do_1o)
    mais_proxima = min(nao_respondiveis, key=_distancia_do_1o)
    acima = sorted(
        (r for r in nao_respondiveis if _distancia_do_1o(r) > _distancia_do_1o(mais_distante)),
        key=_distancia_do_1o,
    )
    return [
        "## As pontas",
        "",
        f"- Respondível mais distante: `{mais_distante.pergunta.id}`, a"
        f" {formatar_distancia(_distancia_do_1o(mais_distante))}.",
        f"- Não respondível mais próxima: `{mais_proxima.pergunta.id}`"
        f" ({mais_proxima.pergunta.tipo.value}),"
        f" a {formatar_distancia(_distancia_do_1o(mais_proxima))}.",
        f"- Não respondíveis acima da respondível mais distante: {len(acima)} de"
        f" {len(nao_respondiveis)}"
        + (": " + ", ".join(_com_distancia(r) for r in acima) if acima else "")
        + ".",
        "",
    ]


def _distancia_do_1o(resultado: ResultadoColetado) -> float:
    distancia = distancia_do_1o(resultado)
    assert distancia is not None  # `juntar` só deixa passar Perguntas com distâncias
    return distancia


def _com_distancia(resultado: ResultadoColetado) -> str:
    return f"`{resultado.pergunta.id}` ({formatar_distancia(_distancia_do_1o(resultado))})"


def _histograma(
    titulo: str,
    resultados: Sequence[ResultadoColetado],
    medida: Medida,
    largura: float,
) -> list[str]:
    """Uma linha por faixa [início, fim), uma coluna por Tipo: o gráfico da calibração."""
    medidos = [(v, r) for r in resultados if (v := medida(r)) is not None]
    if not medidos:
        return []
    tipos = [t for t in TipoDePergunta if any(r.pergunta.tipo is t for _, r in medidos)]
    # Uma folga de 1e-9 para 0,45 cair na faixa 0,45–0,50, e não na de baixo, pelo arredondamento.
    faixa = {id(r): math.floor(v / largura + 1e-9) for v, r in medidos}
    primeira, ultima = min(faixa.values()), max(faixa.values())
    linhas = [
        f"## {titulo}",
        "",
        "| Faixa | " + " | ".join(t.value for t in tipos) + " |",
        "| --- |" + " --- |" * len(tipos),
    ]
    for n in range(primeira, ultima + 1):
        celulas = []
        for tipo in tipos:
            quantas = sum(1 for _, r in medidos if r.pergunta.tipo is tipo and faixa[id(r)] == n)
            celulas.append(f"{'•' * quantas} {quantas}" if quantas else "")
        rotulo = f"{formatar_numero(n * largura)}–{formatar_numero((n + 1) * largura)}"
        linhas.append(f"| {rotulo} | " + " | ".join(celulas) + " |")
    sem_medida = len(resultados) - len(medidos)
    if sem_medida:
        linhas += ["", f"{sem_medida} Perguntas sem a medida (menos de 10 Trechos) ficam de fora."]
    return [*linhas, ""]


def _tabela(
    titulo: str, resultados: Sequence[ResultadoColetado], regras: Sequence[Regra]
) -> list[str]:
    respondiveis = sum(r.pergunta.respondivel for r in resultados)
    nao_respondiveis = len(resultados) - respondiveis
    linhas = [
        f"## {titulo}",
        "",
        "| Regra | Não respondíveis barradas | Respondíveis barradas | Perdem o artigo esperado |",
        "| --- | --- | --- | --- |",
    ]
    for regra in regras:
        simulacao = simular(resultados, regra)
        podadas = (
            _contagem(simulacao.esperado_podado, respondiveis) if regra.poda_o_contexto else "—"
        )
        linhas.append(
            f"| {regra.descrever()}"
            f" | {_contagem(simulacao.nao_respondiveis_barradas, nao_respondiveis)}"
            f" | {_contagem(simulacao.respondiveis_barradas, respondiveis)}"
            f" | {podadas} |"
        )
    return [*linhas, ""]


def _contagem(ids: Sequence[str], total: int) -> str:
    contagem = f"{len(ids)} de {total}"
    if not ids or len(ids) > LISTAR_ATE:
        return contagem
    return f"{contagem}: " + ", ".join(f"`{i}`" for i in ids)
