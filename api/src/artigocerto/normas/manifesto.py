"""O manifesto versionado lista as Normas do Acervo e de onde cada uma vem."""

from dataclasses import dataclass
from pathlib import Path
from typing import get_args

import yaml

from artigocerto.normas.metadados import TextoDaFonte


class ManifestoInvalido(Exception):
    pass


@dataclass(frozen=True)
class EntradaManifesto:
    slug: str
    urn: str
    apelido: str
    fase: int
    planalto_url: str
    observacao: str = ""
    texto: TextoDaFonte = "vigente"
    """"original" só para Norma nunca alterada e sem compilação na fonte (ex.: Decreto 7.962):
    o texto original é o vigente. A observação deve dizer onde isso foi conferido; a ingestão
    falha se a fonte passar a ter compilação."""

    def __post_init__(self) -> None:
        if self.texto not in get_args(TextoDaFonte):
            raise ManifestoInvalido(f"{self.slug}: texto deve ser 'vigente' ou 'original'")
        if self.texto == "original" and not self.observacao:
            raise ManifestoInvalido(f"{self.slug}: `texto: original` exige uma observação")


def ler_manifesto(caminho: Path) -> list[EntradaManifesto]:
    dados = yaml.safe_load(caminho.read_text(encoding="utf-8"))
    return [EntradaManifesto(**entrada) for entrada in dados["normas"]]
