"""Metadados de uma Norma a partir do JSON-LD (schema.org Legislation) do normas.leg.br."""

from dataclasses import dataclass
from datetime import date
from typing import Any, Literal

# Tipo na URN LexML → Tipo de norma no ArtigoCerto.
_TIPOS = {
    "constituicao": "constituicao",
    "emenda.constitucional": "emenda-constitucional",
    "lei": "lei",
    "lei.complementar": "lei-complementar",
    "decreto.lei": "decreto-lei",
    "decreto": "decreto",
    "medida.provisoria": "medida-provisoria",
}

TextoDaFonte = Literal["vigente", "original"]
"""Qual versão do texto a ingestão usa: a compilação vigente ou, por exceção, o original."""
_VERSAO_NA_FONTE: dict[TextoDaFonte, str] = {"vigente": "Current", "original": "Original"}


class MetadadosInvalidos(Exception):
    """O JSON da fonte não traz o que a ingestão precisa, ou traz algo inesperado."""


class VersaoDoTextoAusente(MetadadosInvalidos):
    def __init__(self, urn: str, texto: TextoDaFonte) -> None:
        descricao = "a compilação vigente" if texto == "vigente" else "o texto original"
        super().__init__(f"{urn}: o normas.leg.br não traz {descricao} em português")


@dataclass(frozen=True)
class Metadados:
    urn: str
    tipo: str
    nome_oficial: str
    ementa: str
    data_assinatura: date
    estruturada: bool


def _tipo_da_urn(urn: str) -> str:
    # urn:lex:br:federal:<tipo>:<data>;<número>. O campo legislationType não serve: às vezes é
    # um objeto com @id, às vezes um rótulo como "Decreto Numerado".
    partes = urn.split(":")
    if len(partes) < 6 or partes[:3] != ["urn", "lex", "br"]:
        raise MetadadosInvalidos(f"URN fora do padrão LexML: {urn}")
    if partes[4] not in _TIPOS:
        raise MetadadosInvalidos(f"{urn}: Tipo de norma desconhecido ({partes[4]})")
    return _TIPOS[partes[4]]


def ler_metadados(dados: dict[str, Any]) -> Metadados:
    urn = str(dados["legislationIdentifier"])
    return Metadados(
        urn=urn,
        tipo=_tipo_da_urn(urn),
        nome_oficial=str(dados["headline"]),
        ementa=str(dados.get("abstract", "")),
        data_assinatura=date.fromisoformat(str(dados["legislationDate"])),
        # Mesmo critério do portal: Normas estruturadas trazem a árvore de Dispositivos.
        estruturada=bool(dados.get("hasPart")),
    )


def _versoes(dados: dict[str, Any]) -> list[dict[str, Any]]:
    """As entradas de `encoding`: uma lista, ou um objeto só quando a Norma tem uma versão
    (caso do Decreto 13.135/2026, que só tem o texto original)."""
    encoding = dados.get("encoding")
    if isinstance(encoding, dict):
        return [encoding]
    # Sem `encoding` (ou com algo inesperado), não há versão: a ingestão acusa o erro do domínio.
    return [v for v in encoding if isinstance(v, dict)] if isinstance(encoding, list) else []


def tem_compilacao(dados: dict[str, Any]) -> bool:
    return any(v.get("version") == "Current" for v in _versoes(dados))


def url_do_texto(dados: dict[str, Any], texto: TextoDaFonte = "vigente") -> str:
    """URL do HTML em português da versão pedida.

    Prefere a versão marcada como "pt"; aceita a sem idioma (algumas Normas não informam) e
    descarta traduções (a CF tem "en" e "fr"). Mais de uma candidata do mesmo nível é erro.

    O `contentUrl` do JSON aponta para `/api/binario/`, que responde 404; o portal troca o
    prefixo por `/api/public/binario/`.
    """
    urn = str(dados.get("legislationIdentifier", "?"))
    versoes = [v for v in _versoes(dados) if v.get("version") == _VERSAO_NA_FONTE[texto]]
    for idioma in ("pt", None):
        candidatas = [v for v in versoes if v.get("inLanguage") == idioma]
        if len(candidatas) > 1:
            raise MetadadosInvalidos(f"{urn}: mais de uma versão {texto!r} com idioma {idioma}")
        if candidatas:
            url = str(candidatas[0]["contentUrl"])
            return url.replace("/api/binario/", "/api/public/binario/")
    raise VersaoDoTextoAusente(urn, texto)
