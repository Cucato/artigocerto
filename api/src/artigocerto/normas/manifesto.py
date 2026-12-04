"""O manifesto versionado lista as Normas do Acervo e de onde cada uma vem."""

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import yaml


@dataclass(frozen=True)
class EntradaManifesto:
    slug: str
    urn: str
    apelido: str
    fase: int
    planalto_url: str
    observacao: str = ""
    texto: Literal["vigente", "original"] = "vigente"
    """"original" só para Norma nunca alterada e sem compilação na fonte (ex.: Decreto 7.962):
    o texto original é o vigente. A observação deve dizer onde isso foi conferido."""


def ler_manifesto(caminho: Path) -> list[EntradaManifesto]:
    dados = yaml.safe_load(caminho.read_text(encoding="utf-8"))
    return [EntradaManifesto(**entrada) for entrada in dados["normas"]]
