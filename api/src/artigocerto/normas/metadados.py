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
    id_tipo = str(dados["legislationType"]["@id"])
    tipo_lexml = id_tipo.split("tipo.norma:")[-1]
    return Metadados(
        urn=str(dados["legislationIdentifier"]),
        tipo=_TIPOS.get(tipo_lexml, tipo_lexml),
        nome_oficial=str(dados["headline"]),
        ementa=str(dados.get("abstract", "")),
        data_assinatura=date.fromisoformat(str(dados["legislationDate"])),
        # Mesmo critério do portal: Normas estruturadas trazem a árvore de Dispositivos.
        estruturada=bool(dados.get("hasPart")),
    )


def url_texto_vigente(dados: dict[str, Any]) -> str:
    """URL do HTML compilado vigente em português.

    O `contentUrl` do JSON aponta para `/api/binario/`, que responde 404; o portal troca o
    prefixo por `/api/public/binario/`.
    """
    for versao in dados.get("encoding", []):
        if versao.get("version") == "Current" and versao.get("inLanguage") == "pt":
            return str(versao["contentUrl"]).replace("/api/binario/", "/api/public/binario/")
    raise NormaSemTextoVigente(dados.get("legislationIdentifier", "?"))
