"""O relatório Markdown de Divergências, versionado em dados/divergencias.md.

Para texto e forma, mostra só os pedaços que mudam; as regras de leitura estão em
docs/conceitos/correcoes-de-fonte.md, seção 9.4.
"""

import difflib
from datetime import date

from artigocerto.normas.verificador import (
    Divergencia,
    TipoDivergencia,
    VerificacaoDaNorma,
    normalizar,
)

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
