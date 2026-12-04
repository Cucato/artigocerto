"""O manifesto versionado lista as Normas do Acervo e de onde cada uma vem."""

from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass(frozen=True)
class EntradaManifesto:
    slug: str
    urn: str
    apelido: str
    fase: int
    planalto_url: str
    observacao: str = ""


def ler_manifesto(caminho: Path) -> list[EntradaManifesto]:
    dados = yaml.safe_load(caminho.read_text(encoding="utf-8"))
    return [EntradaManifesto(**entrada) for entrada in dados["normas"]]
