"""Metadados de uma Norma a partir do JSON-LD (schema.org Legislation) do normas.leg.br."""

from dataclasses import dataclass
from datetime import date
from typing import Any

_TIPOS = {
    "constituicao": "constituicao",
    "lei": "lei",
    "lei.complementar": "lei-complementar",
    "decreto.lei": "decreto-lei",
    "decreto": "decreto",
}


class NormaSemTextoVigente(Exception):
    """A Norma não tem uma versão compilada vigente em português."""

    def __init__(self, urn: str) -> None:
        super().__init__(f"{urn} não tem texto compilado vigente em português no normas.leg.br")


@dataclass(frozen=True)
class Metadados:
    urn: str
    tipo: str
    nome_oficial: str
    ementa: str
    data_assinatura: date
    estruturada: bool


def ler_metadados(dados: dict[str, Any]) -> Metadados:
    urn = str(dados["legislationIdentifier"])
    # O tipo vem da URN (urn:lex:br:federal:<tipo>:<data>;<número>): o campo legislationType
    # às vezes é um objeto com @id, às vezes um rótulo como "Decreto Numerado".
    tipo_lexml = urn.split(":")[4]
    return Metadados(
        urn=urn,
        tipo=_TIPOS.get(tipo_lexml, tipo_lexml),
        nome_oficial=str(dados["headline"]),
        ementa=str(dados.get("abstract", "")),
        data_assinatura=date.fromisoformat(str(dados["legislationDate"])),
        # Mesmo critério do portal: Normas estruturadas trazem a árvore de Dispositivos.
        estruturada=bool(dados.get("hasPart")),
    )


def url_do_texto(dados: dict[str, Any], versao_desejada: str = "Current") -> str:
    """URL do HTML em português da versão pedida ("Current" = compilado vigente; "Original").

    O `contentUrl` do JSON aponta para `/api/binario/`, que responde 404; o portal troca o
    prefixo por `/api/public/binario/`.
    """
    for versao in dados.get("encoding", []):
        # Algumas Normas não informam o idioma; a CF tem traduções "en" e "fr", que ficam de fora.
        if versao.get("version") == versao_desejada and versao.get("inLanguage") in ("pt", None):
            return str(versao["contentUrl"]).replace("/api/binario/", "/api/public/binario/")
    raise NormaSemTextoVigente(dados.get("legislationIdentifier", "?"))
