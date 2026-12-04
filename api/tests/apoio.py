"""Apoio compartilhado pelos testes: Acervo de fixtures com recortes reais do normas.leg.br."""

import shutil
from pathlib import Path

from typer.testing import CliRunner

from artigocerto.__main__ import app

FIXTURES = Path(__file__).parent / "fixtures" / "brutos"

MANIFESTO = """
normas:
  - slug: cdc
    urn: urn:lex:br:federal:lei:1990-09-11;8078
    apelido: CDC
    fase: 1
    planalto_url: https://www.planalto.gov.br/ccivil_03/leis/l8078.htm
  - slug: clt
    urn: urn:lex:br:federal:decreto.lei:1943-05-01;5452
    apelido: CLT
    fase: 2
    planalto_url: https://www.planalto.gov.br/ccivil_03/decreto-lei/del5452.htm
"""


def preparar_dados(destino: Path) -> Path:
    (destino / "normas.yaml").write_text(MANIFESTO, encoding="utf-8")
    shutil.copytree(FIXTURES, destino / "brutos")
    return destino


def ingerir_sem_rede(dados: Path) -> str:
    resultado = CliRunner().invoke(app, ["ingerir", "--sem-rede", "--dados", str(dados)])
    assert resultado.exit_code == 0, resultado.output
    return resultado.output
