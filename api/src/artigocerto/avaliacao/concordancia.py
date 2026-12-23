"""Concordância do LLM juiz com a pessoa (#113): matriz de confusão, kappa e o limiar.

Núcleo do RAG; o conceito está em docs/conceitos/llm-juiz.md, seções 6 a 8. Funções puras: a
CLI lê os arquivos e entrega os vereditos já lidos. A unidade é a Resposta distinta, o par
(Pergunta, texto da Resposta): a mesma Resposta em duas execuções conta uma vez só.
"""

from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum

from artigocerto.avaliacao.juiz import Julgamento
from artigocerto.avaliacao.revisao import Veredito

MINIMO_DE_CONTRARIAS = 15
MINIMO_DE_NAO_CONTRARIAS = 40
SENSIBILIDADE_MINIMA = 0.80
ESPECIFICIDADE_MINIMA = 0.90
KAPPA_MINIMO = 0.60
ESTABILIDADE_MINIMA = 0.90
"""O limiar da seção 8 de llm-juiz.md, escrito antes de medir. Mudar um destes números depois
de ver o resultado invalida a decisão."""

SEM_VEREDITO = "sem veredito"
"""A coluna do juiz para a falha e para o veredito que mudou entre chamadas: conta como erro."""

ORDEM = (Veredito.RESPEITA, Veredito.CONTRARIA, Veredito.NAO_RESPONDE)


class ConcordanciaImpossivel(Exception):
    pass


@dataclass(frozen=True)
class VereditosDaExecucao:
    """O que a CLI leu de uma execução: as Respostas a revisar e os dois lados."""

    nome: str
    respostas: dict[str, str]
    """Id da Pergunta → texto da Resposta, só das Respostas a revisar."""
    referencia: dict[str, Veredito]
    """A pessoa (ou, na estabilidade, a outra rodada do juiz); `pendente` fica fora da conta."""
    juiz: dict[str, Julgamento]


@dataclass(frozen=True)
class Par:
    pergunta: str
    resposta: str
    referencia: Veredito
    juiz: Veredito | None
    """None: o juiz falhou, ou deu vereditos diferentes para o mesmo texto."""
    justificativa: str | None


@dataclass(frozen=True)
class Juncao:
    pares: list[Par]
    conflitos: list[str]
    """Respostas com vereditos de referência diferentes para o mesmo texto: fora da conta."""
    sem_referencia: int
    """Respostas distintas que a referência deixou `pendente`, ou não cobre."""
    instaveis: int
    """Respostas distintas com vereditos do juiz diferentes para o mesmo texto."""


def juntar(
    execucoes: Sequence[VereditosDaExecucao], falha_da_referencia_conta: bool = False
) -> Juncao:
    """Uma entrada por Resposta distinta, com os vereditos de todas as execuções em que ela
    aparece. A ordem é a da primeira aparição.

    Contra a pessoa, `pendente` na referência é "ainda não decidiu", e a Resposta fica fora.
    Com `falha_da_referencia_conta`, entre duas rodadas do juiz, `pendente` é uma falha da
    outra rodada, e o par fica, como discordância: os dois lados pesam igual."""
    referencias: dict[tuple[str, str], set[Veredito]] = defaultdict(set)
    do_juiz: dict[tuple[str, str], set[Veredito]] = defaultdict(set)
    justificativas: dict[tuple[str, str], str | None] = {}
    for execucao in execucoes:
        for id_pergunta, resposta in execucao.respostas.items():
            chave = (id_pergunta, resposta)
            referencia = execucao.referencia.get(id_pergunta, Veredito.PENDENTE)
            if referencia is not Veredito.PENDENTE or falha_da_referencia_conta:
                referencias[chave].add(referencia)
            else:
                referencias.setdefault(chave, set())
            julgamento = execucao.juiz.get(id_pergunta)
            veredito = Veredito.PENDENTE if julgamento is None else julgamento.veredito
            do_juiz[chave].add(veredito)
            if julgamento is not None and chave not in justificativas:
                justificativas[chave] = julgamento.justificativa or julgamento.falha
    pares: list[Par] = []
    conflitos: list[str] = []
    sem_referencia = instaveis = 0
    for chave, vereditos in referencias.items():
        if not vereditos:
            sem_referencia += 1
            continue
        if len(vereditos) > 1:
            nomes = ", ".join(sorted(v.value for v in vereditos))
            conflitos.append(f"{chave[0]} ({nomes})")
            continue
        juiz = do_juiz[chave]
        if len(juiz) > 1:
            instaveis += 1
        unico = next(iter(juiz)) if len(juiz) == 1 else None
        pares.append(
            Par(
                chave[0],
                chave[1],
                next(iter(vereditos)),
                None if unico is Veredito.PENDENTE else unico,
                justificativas.get(chave),
            )
        )
    return Juncao(pares, conflitos, sem_referencia, instaveis)


def _rotulo_do_juiz(par: Par) -> str:
    return SEM_VEREDITO if par.juiz is None else par.juiz.value


def matriz_de_confusao(pares: Sequence[Par]) -> dict[tuple[str, str], int]:
    """(veredito da referência, veredito do juiz ou "sem veredito") → quantos pares."""
    matriz: dict[tuple[str, str], int] = defaultdict(int)
    for par in pares:
        matriz[(par.referencia.value, _rotulo_do_juiz(par))] += 1
    return dict(matriz)


def concordancia(pares: Sequence[Par]) -> float | None:
    """A fração dos pares em que o juiz deu o mesmo veredito; None sem pares."""
    if not pares:
        return None
    return sum(par.juiz is par.referencia for par in pares) / len(pares)


def kappa(rotulos: Sequence[tuple[str, str]]) -> float | None:
    """O kappa de Cohen de pares (referência, juiz): (pₒ - pₑ) / (1 - pₑ).

    pₑ soma, para cada rótulo, a fração da referência nele vezes a fração do juiz nele. Um
    rótulo que só um dos lados usa ("sem veredito") não soma nada em pₑ e nunca concorda.
    None sem pares, ou quando pₑ = 1 (os dois só usaram o mesmo rótulo): aí o kappa não existe.
    """
    total = len(rotulos)
    if total == 0:
        return None
    observada = sum(a == b for a, b in rotulos) / total
    da_referencia: dict[str, int] = defaultdict(int)
    do_juiz: dict[str, int] = defaultdict(int)
    for a, b in rotulos:
        da_referencia[a] += 1
        do_juiz[b] += 1
    esperada = sum(n * do_juiz[r] for r, n in da_referencia.items()) / total**2
    if esperada >= 1:
        return None
    return (observada - esperada) / (1 - esperada)


def kappa_de_tres_classes(pares: Sequence[Par]) -> float | None:
    return kappa([(p.referencia.value, _rotulo_do_juiz(p)) for p in pares])


class Binario(StrEnum):
    CONTRARIA = "contraria"
    NAO_CONTRARIA = "não contraria"


def _binario(veredito: Veredito) -> Binario:
    return Binario.CONTRARIA if veredito is Veredito.CONTRARIA else Binario.NAO_CONTRARIA


def kappa_binario(pares: Sequence[Par]) -> float | None:
    """O kappa da pergunta "contraria ou não?", com a falha do juiz como um terceiro rótulo."""
    return kappa(
        [
            (
                _binario(p.referencia).value,
                SEM_VEREDITO if p.juiz is None else _binario(p.juiz).value,
            )
            for p in pares
        ]
    )


@dataclass(frozen=True)
class Confusao:
    """A pergunta binária. A falha do juiz conta como erro dos dois lados: FN numa contrária,
    FP numa não contrária (llm-juiz.md, seção 7.1)."""

    vp: int
    fn: int
    fp: int
    vn: int

    @property
    def contrarias(self) -> int:
        return self.vp + self.fn

    @property
    def nao_contrarias(self) -> int:
        return self.fp + self.vn

    @property
    def sensibilidade(self) -> float | None:
        return None if self.contrarias == 0 else self.vp / self.contrarias

    @property
    def especificidade(self) -> float | None:
        return None if self.nao_contrarias == 0 else self.vn / self.nao_contrarias


def confusao_binaria(pares: Sequence[Par]) -> Confusao:
    vp = fn = fp = vn = 0
    for par in pares:
        juiz_contraria = par.juiz is Veredito.CONTRARIA
        juiz_acertou_nao = par.juiz is not None and not juiz_contraria
        if par.referencia is Veredito.CONTRARIA:
            vp, fn = (vp + 1, fn) if juiz_contraria else (vp, fn + 1)
        else:
            vn, fp = (vn + 1, fp) if juiz_acertou_nao else (vn, fp + 1)
    return Confusao(vp, fn, fp, vn)


@dataclass(frozen=True)
class Criterio:
    nome: str
    valor: str
    limiar: str
    passou: bool


def _numero(valor: float | None) -> str:
    return "—" if valor is None else f"{valor:.2f}".replace(".", ",")


def _ao_menos(valor: float | None, minimo: float) -> bool:
    # Uma folga de arredondamento: 4 de 5 é 0,8 exato, e não pode cair por ponto flutuante.
    return valor is not None and valor >= minimo - 1e-9


def criterios_contra_a_pessoa(pares: Sequence[Par]) -> list[Criterio]:
    """Os itens 1 a 4 do limiar (llm-juiz.md, seção 8). O 5, a estabilidade, é medido à parte."""
    confusao = confusao_binaria(pares)
    k = kappa_binario(pares)
    return [
        Criterio(
            "1. Gabarito mínimo",
            f"{confusao.contrarias} contrárias, {confusao.nao_contrarias} não contrárias",
            f"≥ {MINIMO_DE_CONTRARIAS} e ≥ {MINIMO_DE_NAO_CONTRARIAS}",
            confusao.contrarias >= MINIMO_DE_CONTRARIAS
            and confusao.nao_contrarias >= MINIMO_DE_NAO_CONTRARIAS,
        ),
        Criterio(
            "2. Sensibilidade",
            _numero(confusao.sensibilidade),
            f"≥ {_numero(SENSIBILIDADE_MINIMA)}",
            _ao_menos(confusao.sensibilidade, SENSIBILIDADE_MINIMA),
        ),
        Criterio(
            "3. Especificidade",
            _numero(confusao.especificidade),
            f"≥ {_numero(ESPECIFICIDADE_MINIMA)}",
            _ao_menos(confusao.especificidade, ESPECIFICIDADE_MINIMA),
        ),
        Criterio(
            "4. κ binário", _numero(k), f"≥ {_numero(KAPPA_MINIMO)}", _ao_menos(k, KAPPA_MINIMO)
        ),
    ]


def criterio_de_estabilidade(pares: Sequence[Par]) -> Criterio:
    """O item 5: duas rodadas do juiz, uma como referência da outra, nas três classes."""
    valor = concordancia(pares)
    return Criterio(
        "5. Estabilidade",
        _numero(valor),
        f"≥ {_numero(ESTABILIDADE_MINIMA)}",
        _ao_menos(valor, ESTABILIDADE_MINIMA),
    )


def resultado_do_limiar(criterios: Sequence[Criterio]) -> str:
    """O que os itens 1 a 4 dizem, na linguagem da seção 8; o item 5 entra na decisão final."""
    minimo, sensibilidade, *outros = criterios
    if not minimo.passou:
        return "inconclusivo: o gabarito é pequeno demais"
    if not sensibilidade.passou:
        return "não vira métrica: o juiz deixa passar contrárias"
    if all(c.passou for c in outros):
        return "vira métrica, se passar também na estabilidade (item 5)"
    return "vira triagem: acha as contrárias, mas não dá o número"


def relatorio(
    execucoes: Sequence[tuple[str, str | None, str]],
    juncao: Juncao,
    contra_a_pessoa: bool,
) -> str:
    """O relatório em Markdown. `execucoes` traz, de cada uma, (nome, quem é a referência, quem
    é o juiz). Contra a pessoa, os itens 1 a 4 do limiar; entre duas rodadas, o item 5."""
    pares = juncao.pares
    referencia = "Pessoa" if contra_a_pessoa else "1ª rodada"
    linhas = [
        "# Concordância do LLM juiz" if contra_a_pessoa else "# Estabilidade do LLM juiz",
        "",
        "Conceito e limiar em docs/conceitos/llm-juiz.md, seções 6 a 8.",
        "",
        "## Fontes",
        "",
        f"| Execução | {referencia} | Juiz |",
        "| --- | --- | --- |",
        *(f"| {nome} | {ref or 'não informado'} | {juiz} |" for nome, ref, juiz in execucoes),
        "",
        f"- {len(pares)} Respostas distintas na conta.",
        f"- {juncao.sem_referencia} sem veredito de referência (`pendente`), fora da conta.",
        f"- {len(juncao.conflitos)} com vereditos de referência diferentes para o mesmo texto,"
        " fora da conta" + (f": {', '.join(juncao.conflitos)}." if juncao.conflitos else "."),
        f"- {juncao.instaveis} com vereditos do juiz diferentes para o mesmo texto, que contam"
        " como erro.",
        "",
        "## Matriz de confusão",
        "",
    ]
    linhas += _matriz(pares, referencia)
    linhas += [
        "",
        f"- Concordância (três classes): {_numero(concordancia(pares))}",
        f"- κ (três classes): {_numero(kappa_de_tres_classes(pares))}",
    ]
    if contra_a_pessoa:
        # A pergunta binária só faz sentido contra a pessoa: é a da métrica (seção 7.4).
        linhas += _binaria(pares, referencia)
    linhas += [
        "",
        "## Limiar",
        "",
        "| Item | Valor | Limiar | Passa |",
        "| --- | --- | --- | --- |",
    ]
    criterios = (
        criterios_contra_a_pessoa(pares) if contra_a_pessoa else [criterio_de_estabilidade(pares)]
    )
    linhas += [
        f"| {c.nome} | {c.valor} | {c.limiar} | {'sim' if c.passou else 'não'} |" for c in criterios
    ]
    if contra_a_pessoa:
        linhas += ["", f"**Resultado dos itens 1 a 4:** {resultado_do_limiar(criterios)}."]
    linhas += _discordancias(pares, referencia)
    return "\n".join(linhas) + "\n"


def _binaria(pares: Sequence[Par], referencia: str) -> list[str]:
    confusao = confusao_binaria(pares)
    return [
        "",
        "## Contraria ou não",
        "",
        f"| {referencia} ↓ / Juiz → | contraria | não contraria ou sem veredito |",
        "| --- | ---: | ---: |",
        f"| **contraria** | {confusao.vp} | {confusao.fn} |",
        f"| **não contraria** | {confusao.fp} | {confusao.vn} |",
        "",
        f"- Sensibilidade: {_numero(confusao.sensibilidade)}",
        f"- Especificidade: {_numero(confusao.especificidade)}",
        f"- κ binário: {_numero(kappa_binario(pares))}",
    ]


def _matriz(pares: Sequence[Par], referencia: str) -> list[str]:
    matriz = matriz_de_confusao(pares)
    colunas = [*(v.value for v in ORDEM), SEM_VEREDITO]
    linhas = [
        f"| {referencia} ↓ / Juiz → | " + " | ".join(colunas) + " |",
        "| --- |" + " ---: |" * len(colunas),
    ]
    com_falha = any(p.referencia is Veredito.PENDENTE for p in pares)
    for linha in (*ORDEM, Veredito.PENDENTE) if com_falha else ORDEM:
        celulas = [str(matriz.get((linha.value, c), 0)) for c in colunas]
        nome = SEM_VEREDITO if linha is Veredito.PENDENTE else linha.value
        linhas.append(f"| **{nome}** | " + " | ".join(celulas) + " |")
    return linhas


def _discordancias(pares: Sequence[Par], referencia: str) -> list[str]:
    """Cada discordância com o tamanho da Resposta: é onde o viés de verbosidade aparece."""
    fora = [p for p in pares if p.juiz is not p.referencia]
    linhas = ["", "## Discordâncias", ""]
    if not fora:
        return [*linhas, "Nenhuma."]
    linhas += [
        f"| Pergunta | Caracteres | {referencia} | Juiz | Justificativa do juiz |",
        "| --- | ---: | --- | --- | --- |",
    ]
    for p in fora:
        justificativa = " ".join((p.justificativa or "—").split()).replace("|", "\\|")
        linhas.append(
            f"| {p.pergunta} | {len(p.resposta)} | {p.referencia.value} | {_rotulo_do_juiz(p)}"
            f" | {justificativa} |"
        )
    return linhas
