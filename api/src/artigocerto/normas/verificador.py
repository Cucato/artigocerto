"""Verificador de Divergência (ADR 0003): o Acervo comparado com a página compilada do Planalto.

O Acervo é o snapshot com as Correções de fonte aplicadas, o mesmo que o `carregar` põe no banco.
A comparação é por Dispositivo, pelo id do LexML, depois de normalizar o que não muda o sentido
(espaços, aspas, traços, "nº" e ordinais). Nada é corrigido: o resultado é uma lista de
candidatas a Correção de fonte, e o HTML heterogêneo do Planalto gera falsos positivos.
As regras estão em docs/conceitos/correcoes-de-fonte.md, seção 9.
"""

import difflib
import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date
from enum import StrEnum
from pathlib import Path

import httpx2

from artigocerto.normas.correcoes import Correcao, aplicar_correcoes
from artigocerto.normas.manifesto import EntradaManifesto
from artigocerto.normas.modelos import Dispositivo, Situacao, TipoDispositivo
from artigocerto.normas.planalto import ClientePlanalto, ler_planalto


class TipoDivergencia(StrEnum):
    TEXTO = "texto"
    """Os dois vigentes, com palavras diferentes."""
    FORMA = "forma"
    """Os dois vigentes, com as mesmas palavras: muda só pontuação, acento, maiúscula ou hífen."""
    SITUACAO = "situacao"
    """Vigente de um lado e revogado ou vetado do outro."""
    NUMERACAO = "numeracao"
    """O mesmo texto no mesmo artigo, com outro id e outro rótulo (parágrafo único, § 1º)."""
    SO_NO_ACERVO = "so_no_acervo"
    """Vigente no Acervo, sem Dispositivo com esse id no Planalto."""
    SO_NO_PLANALTO = "so_no_planalto"
    """Vigente no Planalto, sem Dispositivo com esse id no Acervo."""


@dataclass(frozen=True)
class Divergencia:
    id_local: str
    rotulo: str
    """Caminho legível do Dispositivo: "Art. 49, Parágrafo único"."""
    tipo: TipoDivergencia
    acervo: str
    """Texto vigente no Acervo, ou a Situação, quando ele não vige."""
    planalto: str
    correcao: str | None = None
    """Id da Correção de fonte aplicada ao Dispositivo: a Divergência pode ser dela."""


@dataclass
class VerificacaoDaNorma:
    slug: str
    apelido: str
    planalto_url: str
    comparados: int = 0
    """Dispositivos (fora os artigos, que não têm texto) presentes nos dois lados."""
    divergencias: list[Divergencia] = field(default_factory=list)
    corrigidos: int = 0
    """Dispositivos do Acervo (fora os artigos) com Correção de fonte."""
    avisos: list[str] = field(default_factory=list)
    """Avisos do parser ao ler a página do Planalto."""
    erro: str | None = None
    """A página não pôde ser baixada ou lida: a Norma não foi verificada."""

    def contar(self, tipo: TipoDivergencia) -> int:
        return sum(1 for d in self.divergencias if d.tipo is tipo)


# Aspas e traços que variam de uma fonte para outra sem mudar o texto. Em escapes, porque se
# confundem com as aspas e o hífen comuns: aspas curvas, angulares e primas; travessões, hífen
# Unicode e sinal de menos.
_ASPAS_DUPLAS = "\u201c\u201d\u201e\u201f\u00ab\u00bb\u2033"
_ASPAS_SIMPLES = "\u2018\u2019\u201a\u201b\u2032\u00b4`"
_TRACOS = "\u2013\u2014\u2012\u2015\u2010\u2011\u2212"
_TROCAS = str.maketrans(
    {
        **dict.fromkeys(_ASPAS_DUPLAS, '"'),
        **dict.fromkeys(_ASPAS_SIMPLES, "'"),
        **dict.fromkeys(_TRACOS, "-"),
        "\u2026": "...",  # reticências num caractere só
        "\xad": None,  # hífen invisível
        "\u200b": None,  # espaço de largura zero
        "ü": "u",  # trema: "cinqüenta" e "cinquenta" (Acordo Ortográfico)
        "Ü": "U",
        "°": "º",
    }
)
# Linha só com Notas entre parênteses, que o parser juntou ao texto: "(Rejeitada)", "(Revogado
# pela Medida Provisória nº 1.068, de 2021)".
_LINHA_DE_NOTA = re.compile(r"^\s*(?:\([^()]*(?:\([^()]*\)[^()]*)*\)\s*)+[.;,]?\s*$")
# 'coletivo".' e 'coletivo."': a pontuação dentro ou fora das aspas varia entre as fontes.
_ASPAS_ANTES_DA_PONTUACAO = re.compile(r'"([.;,])')
_RETICENCIAS = re.compile(r"\.(?:\s*\.){2,}")
_ESPACO_ANTES = re.compile(r"\s+([,.;:)\]])")
_ESPACO_DEPOIS = re.compile(r"([(\[])\s+")
_TRACO = re.compile(r"\s*-\s*")
# "n°", "n.º", "no 123" (sem o símbolo, em leis antigas): sempre "nº ".
_NUMERO = re.compile(r"\b[Nn]\s*\.?\s*[ºo]\s*\.?\s*(?=\d)")
# "1o", "1 o", "1°": ordinal, quando o "o" não começa uma palavra ("2 ou 3").
_ORDINAL = re.compile(r"(\d)\s*[ºo](?![A-Za-zÀ-ú])")


def normalizar(texto: str) -> str:
    """O texto sem as diferenças que não mudam o sentido: espaços, aspas, traços e ordinais."""
    texto = unicodedata.normalize("NFC", texto).translate(_TROCAS)
    linhas = [linha for linha in texto.splitlines() if not _LINHA_DE_NOTA.match(linha)]
    texto = " ".join(" ".join(linhas).split())
    texto = _RETICENCIAS.sub("...", texto)
    texto = _ASPAS_ANTES_DA_PONTUACAO.sub(r'\1"', texto)
    texto = _ESPACO_ANTES.sub(r"\1", texto)
    texto = _ESPACO_DEPOIS.sub(r"\1", texto)
    texto = _TRACO.sub("-", texto)
    texto = _NUMERO.sub("nº ", texto)
    return _ORDINAL.sub(r"\1º", texto)


def so_palavras(texto: str) -> str:
    """Só letras e algarismos, sem acento nem maiúscula: o que sobra quando muda só a forma."""
    decomposto = unicodedata.normalize("NFD", normalizar(texto).lower())
    return "".join(c for c in decomposto if c.isalnum() and not unicodedata.combining(c))


def _vige(dispositivo: Dispositivo) -> bool:
    return dispositivo.situacao is Situacao.VIGENTE


def _rotulo_completo(dispositivo: Dispositivo, por_id: dict[str, Dispositivo]) -> str:
    """ "Art. 49." + "Parágrafo único." + "II -" vira "Art. 49, Parágrafo único, II"."""
    partes = []
    atual: Dispositivo | None = dispositivo
    while atual is not None:
        partes.append(atual.rotulo.strip().rstrip(" .-–—").strip())
        atual = por_id.get(atual.pai) if atual.pai else None
    return ", ".join(reversed(partes))


def _ordem(acervo: list[Dispositivo], planalto: list[Dispositivo]) -> dict[str, float]:
    """A ordem do Acervo; o que só o Planalto tem entra logo depois do vizinho de cima."""
    ordem: dict[str, float] = {d.id_local: float(i) for i, d in enumerate(acervo)}
    anterior = -1.0
    for dispositivo in planalto:
        if dispositivo.id_local in ordem:
            anterior = ordem[dispositivo.id_local]
        else:
            anterior += 1e-6
            ordem[dispositivo.id_local] = anterior
    return ordem


def _renumerados(
    so_no_acervo: list[Dispositivo], so_no_planalto: list[Dispositivo]
) -> dict[str, Dispositivo]:
    """id do Acervo → Dispositivo do Planalto com o mesmo texto, no mesmo artigo e com outro id.

    É o parágrafo único que virou § 1º: a fonte às vezes mantém o id antigo (Código Civil,
    art. 44), e às vezes o rótulo também (art. 228).
    """
    livres = list(so_no_planalto)
    pares = {}
    for a in so_no_acervo:
        if not (palavras := so_palavras(a.texto_vigente)):
            continue
        for p in livres:
            if p.artigo == a.artigo and so_palavras(p.texto_vigente) == palavras:
                pares[a.id_local] = p
                livres.remove(p)
                break
    return pares


def _mesmo_rotulo(a: Dispositivo, p: Dispositivo) -> bool:
    return normalizar(a.rotulo).rstrip(" .-") == normalizar(p.rotulo).rstrip(" .-")


def comparar(
    acervo: list[Dispositivo], planalto: list[Dispositivo], correcoes: dict[str, str]
) -> tuple[list[Divergencia], int]:
    """As Divergências por Dispositivo e quantos Dispositivos estão nos dois lados.

    `correcoes` é id_local → id da Correção de fonte, como em `NormaCorrigida.referencias`.
    Artigos não têm texto: entram só pelos Dispositivos de dentro. O que não vige dos dois
    lados, ou só existe de um lado e lá não vige, não é Divergência. O mesmo texto com outro
    id no mesmo artigo é o mesmo Dispositivo, renumerado: só diverge se o rótulo mudar.
    """
    do_acervo = {d.id_local: d for d in acervo if d.tipo is not TipoDispositivo.ARTIGO}
    do_planalto = {d.id_local: d for d in planalto if d.tipo is not TipoDispositivo.ARTIGO}
    renumerados = _renumerados(
        [d for i, d in do_acervo.items() if i not in do_planalto and _vige(d)],
        [d for i, d in do_planalto.items() if i not in do_acervo and _vige(d)],
    )
    pareados_no_planalto = {p.id_local for p in renumerados.values()}
    rotulos_acervo = {d.id_local: d for d in acervo}
    rotulos_planalto = {d.id_local: d for d in planalto}
    ordem = _ordem(acervo, planalto)
    divergencias = []
    comparados = 0
    for id_local in sorted(do_acervo.keys() | do_planalto.keys(), key=ordem.__getitem__):
        if id_local in pareados_no_planalto and id_local not in do_acervo:
            continue
        a = do_acervo.get(id_local)
        p = do_planalto.get(id_local) or renumerados.get(id_local)
        tipo: TipoDivergencia | None = None
        if a is not None and p is not None:
            comparados += 1
            if p.id_local != a.id_local:
                if not _mesmo_rotulo(a, p):
                    tipo = TipoDivergencia.NUMERACAO
            elif _vige(a) != _vige(p):
                tipo = TipoDivergencia.SITUACAO
            elif _vige(a) and normalizar(a.texto_vigente) != normalizar(p.texto_vigente):
                mesmas_palavras = so_palavras(a.texto_vigente) == so_palavras(p.texto_vigente)
                tipo = TipoDivergencia.FORMA if mesmas_palavras else TipoDivergencia.TEXTO
        elif a is not None and _vige(a):
            tipo = TipoDivergencia.SO_NO_ACERVO
        elif p is not None and _vige(p):
            tipo = TipoDivergencia.SO_NO_PLANALTO
        if tipo is None:
            continue
        if tipo is TipoDivergencia.NUMERACAO:
            assert a is not None and p is not None
            no_acervo, no_planalto = f"{a.rotulo} ({a.id_local})", f"{p.rotulo} ({p.id_local})"
        else:
            no_acervo, no_planalto = _conteudo(a), _conteudo(p)
        divergencias.append(
            Divergencia(
                id_local=id_local,
                rotulo=(
                    _rotulo_completo(a, rotulos_acervo)
                    if a is not None
                    else _rotulo_completo(p, rotulos_planalto)  # type: ignore[arg-type]
                ),
                tipo=tipo,
                acervo=no_acervo,
                planalto=no_planalto,
                correcao=correcoes.get(id_local),
            )
        )
    return divergencias, comparados


def _conteudo(dispositivo: Dispositivo | None) -> str:
    if dispositivo is None:
        return ""
    return dispositivo.texto_vigente if _vige(dispositivo) else f"({dispositivo.situacao})"


ARQUIVO_PLANALTO = "planalto.html"
"""A página do Planalto, guardada junto das respostas brutas do normas.leg.br."""


def verificar_norma(
    entrada: EntradaManifesto,
    acervo: list[Dispositivo],
    correcoes: list[Correcao],
    diretorio_brutos: Path,
    cliente: ClientePlanalto | None,
) -> VerificacaoDaNorma:
    """Compara uma Norma do snapshot, com as Correções de fonte dela, com a página do Planalto.

    Com cliente, baixa a página e a guarda em `brutos/<slug>/planalto.html`; sem cliente, usa a
    guardada. Uma página que não pôde ser baixada ou lida vira erro na verificação dessa Norma,
    e as outras seguem.
    """
    verificacao = VerificacaoDaNorma(entrada.slug, entrada.apelido, entrada.planalto_url)
    arquivo = diretorio_brutos / entrada.slug / ARQUIVO_PLANALTO
    try:
        if cliente is not None:
            bruto = cliente.baixar(entrada.planalto_url)
            arquivo.parent.mkdir(parents=True, exist_ok=True)
            arquivo.write_bytes(bruto)
        elif arquivo.exists():
            bruto = arquivo.read_bytes()
        else:
            verificacao.erro = "a página do Planalto não foi baixada; rode sem --sem-rede"
            return verificacao
    except httpx2.HTTPError as erro:
        verificacao.erro = f"o Planalto não respondeu ({erro})"
        return verificacao
    corrigida = aplicar_correcoes(acervo, [c for c in correcoes if c.norma == entrada.slug])
    planalto = ler_planalto(bruto, entrada.articulado)
    verificacao.divergencias, verificacao.comparados = comparar(
        corrigida.dispositivos, planalto.dispositivos, corrigida.referencias
    )
    tipos = {d.id_local: d.tipo for d in corrigida.dispositivos}
    verificacao.corrigidos = sum(
        1 for id_local in corrigida.referencias if tipos.get(id_local) is not TipoDispositivo.ARTIGO
    )
    verificacao.avisos = planalto.avisos
    return verificacao


# --- Relatório ---------------------------------------------------------------------------------

_TITULOS = {
    TipoDivergencia.TEXTO: "Texto",
    TipoDivergencia.SITUACAO: "Situação",
    TipoDivergencia.NUMERACAO: "Numeração",
    TipoDivergencia.SO_NO_ACERVO: "Só no Acervo",
    TipoDivergencia.SO_NO_PLANALTO: "Só no Planalto",
    TipoDivergencia.FORMA: "Só forma",
}
_CONTEXTO = 6
"""Palavras de contexto em volta de cada diferença."""
_MAXIMO_DE_TRECHOS = 3
_MAXIMO_DE_CARACTERES = 300


def _trecho(palavras: list[str], de: int, ate: int) -> str:
    """As palavras `de:ate` em negrito, com algumas em volta; ‸ marca o lugar de um acréscimo."""
    return " ".join(
        [
            "…" if de > _CONTEXTO else "",
            *palavras[max(0, de - _CONTEXTO) : de],
            f"**{' '.join(palavras[de:ate])}**" if ate > de else "‸",
            *palavras[ate : ate + _CONTEXTO],
            "…" if ate + _CONTEXTO < len(palavras) else "",
        ]
    ).strip()


def diferenca(acervo: str, planalto: str) -> tuple[str, str]:
    """Só os pedaços que mudam, com algumas palavras em volta, de cada lado.

    "… qualquer **contrato,** ou convenção …" e "… qualquer **contrato** ou convenção …".
    """
    a, p = normalizar(acervo).split(), normalizar(planalto).split()
    blocos = difflib.SequenceMatcher(None, a, p, autojunk=False).get_opcodes()
    mudancas = [b for b in blocos if b[0] != "equal"][:_MAXIMO_DE_TRECHOS]
    no_acervo = [_trecho(a, de, ate) for _, de, ate, _, _ in mudancas]
    no_planalto = [_trecho(p, de, ate) for _, _, _, de, ate in mudancas]
    return " / ".join(no_acervo) or "—", " / ".join(no_planalto) or "—"


def _celula(texto: str) -> str:
    texto = " ".join(texto.split()).replace("|", "\\|")
    if len(texto) > _MAXIMO_DE_CARACTERES:
        texto = texto[: _MAXIMO_DE_CARACTERES - 1].rstrip() + "…"
    return texto or "—"


def _linha(divergencia: Divergencia) -> str:
    if divergencia.tipo in (TipoDivergencia.TEXTO, TipoDivergencia.FORMA):
        acervo, planalto = diferenca(divergencia.acervo, divergencia.planalto)
    else:
        acervo, planalto = divergencia.acervo, divergencia.planalto
    correcao = f" (Correção `{divergencia.correcao}`)" if divergencia.correcao else ""
    return (
        f"| `{divergencia.id_local}` | {_celula(divergencia.rotulo)}{correcao} "
        f"| {_celula(acervo)} | {_celula(planalto)} |"
    )


_CABECALHO_TABELA = ["| Dispositivo | Rótulo | Acervo | Planalto |", "| --- | --- | --- | --- |"]

_TIPOS_PRINCIPAIS = [
    TipoDivergencia.TEXTO,
    TipoDivergencia.SITUACAO,
    TipoDivergencia.NUMERACAO,
    TipoDivergencia.SO_NO_ACERVO,
    TipoDivergencia.SO_NO_PLANALTO,
]


_INTRODUCAO = [
    "Cada linha é uma **candidata** a Correção de fonte, não um erro confirmado: o HTML do "
    "Planalto é heterogêneo (ADR 0003) e gera falsos positivos, e o Planalto também erra. Nada "
    "aqui foi corrigido. Antes de comparar, o texto é normalizado: espaços, aspas, traços, "
    '"nº", ordinais, trema e linhas só com Notas de alteração. Os tipos:',
    "",
    "- **Texto:** vigente nos dois lados, com palavras diferentes. Só os trechos que mudam "
    "aparecem, em negrito; ‸ marca o lugar de uma palavra que só o outro lado tem.",
    "- **Situação:** vigente de um lado e revogado ou vetado do outro.",
    "- **Numeração:** o mesmo texto, no mesmo artigo, com outro rótulo: parágrafo único de um "
    "lado e § 1º do outro.",
    "- **Só no Acervo** e **Só no Planalto:** vigente de um lado, sem Dispositivo com o mesmo id "
    "do outro. Costuma ser um parágrafo que o parser leu errado numa das páginas.",
    "- **Só forma:** as mesmas palavras, com pontuação, acento, maiúscula ou hífen diferentes. "
    "Ficam recolhidas no fim de cada Norma.",
    "",
    'Uma Divergência marcada "Correção" é de um Dispositivo que já tem Correção de fonte: se o '
    "Planalto discorda dela, a Correção precisa ser revista. A coluna **Corrigidos** do resumo "
    "conta os Dispositivos com Correção de fonte e, entre parênteses, quantos divergem.",
]


def _secao(titulo: str, divergencias: list[Divergencia]) -> list[str]:
    return ["", f"### {titulo} ({len(divergencias)})", "", *_CABECALHO_TABELA] + [
        _linha(d) for d in divergencias
    ]


def _recolhido(resumo: str, linhas: list[str]) -> list[str]:
    return ["", "<details>", f"<summary>{resumo}</summary>", "", *linhas, "", "</details>"]


def escrever_relatorio(verificacoes: list[VerificacaoDaNorma], quando: date) -> str:
    """O relatório Markdown de Divergências, versionado em dados/divergencias.md."""
    tipos = [*_TIPOS_PRINCIPAIS, TipoDivergencia.FORMA]
    linhas = [
        "# Divergências entre o Acervo e o Planalto",
        "",
        f"Gerado pelo `verificar` em {quando:%d/%m/%Y}. O Acervo é o snapshot com as Correções "
        "de fonte aplicadas (`dados/correcoes.yaml`), o mesmo que o `carregar` põe no banco; o "
        "Planalto é a página compilada de cada Norma (`planalto_url` do manifesto), sem o texto "
        "riscado.",
        "",
        *_INTRODUCAO,
        "",
        "## Resumo",
        "",
        "| Norma | Comparados | " + " | ".join(_TITULOS[t] for t in tipos) + " | Corrigidos |",
        "| --- | " + " | ".join("---:" for _ in range(len(tipos) + 2)) + " |",
    ]
    for v in verificacoes:
        if v.erro is not None:
            linhas.append(f"| {v.apelido} | não verificada |" + " |" * (len(tipos) + 1))
            continue
        divergentes = len({d.id_local for d in v.divergencias if d.correcao})
        contagens = " | ".join(str(v.contar(t)) for t in tipos)
        corrigidos = f"{v.corrigidos} ({divergentes})" if v.corrigidos else "—"
        linhas.append(f"| {v.apelido} | {v.comparados} | {contagens} | {corrigidos} |")
    for v in verificacoes:
        linhas += ["", f"## {v.apelido}", "", f"Página: <{v.planalto_url}>"]
        if v.erro is not None:
            linhas += ["", f"Não verificada: {v.erro}."]
            continue
        if not any(d.tipo is not TipoDivergencia.FORMA for d in v.divergencias):
            linhas += ["", "Nenhuma Divergência além das de forma."]
        for tipo in _TIPOS_PRINCIPAIS:
            if do_tipo := [d for d in v.divergencias if d.tipo is tipo]:
                linhas += _secao(_TITULOS[tipo], do_tipo)
        if forma := [d for d in v.divergencias if d.tipo is TipoDivergencia.FORMA]:
            tabela = [*_CABECALHO_TABELA, *(_linha(d) for d in forma)]
            linhas += _recolhido(f"Só forma ({len(forma)})", tabela)
        if v.avisos:
            avisos = [f"- {_celula(aviso)}" for aviso in v.avisos]
            linhas += _recolhido(f"Avisos ao ler a página do Planalto ({len(v.avisos)})", avisos)
    return "\n".join(linhas) + "\n"
