"""Testes de contrato contra a API real do normas.leg.br (não documentada).

Rodam só no job semanal (`pytest -m contrato`): se falharem, o formato da fonte mudou e a
ingestão precisa de ajuste. Os outros testes usam recortes gravados e nunca tocam a rede.
"""

import json
from pathlib import Path
from typing import Any

import pytest
from typer.testing import CliRunner

from artigocerto.__main__ import app
from artigocerto.normas.cliente import ClienteNormasLegBr
from artigocerto.normas.metadados import url_do_texto

pytestmark = pytest.mark.contrato

# Uma Norma de cada tipo: o CDC vem só em HTML; a LGPD é estruturada (árvore no JSON).
MANIFESTO = """
normas:
  - slug: cdc
    urn: urn:lex:br:federal:lei:1990-09-11;8078
    apelido: CDC
    fase: 1
    planalto_url: https://www.planalto.gov.br/ccivil_03/leis/l8078.htm
  - slug: lgpd
    urn: urn:lex:br:federal:lei:2018-08-14;13709
    apelido: LGPD
    fase: 1
    planalto_url: https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm
"""


def ler(dados: Path, slug: str) -> tuple[dict[str, Any], dict[str, dict[str, Any]]]:
    norma = json.loads((dados / "snapshot" / f"{slug}.norma.json").read_text("utf-8"))
    linhas = (dados / "snapshot" / f"{slug}.dispositivos.jsonl").read_text("utf-8").splitlines()
    dispositivos = {d["id_local"]: d for d in map(json.loads, linhas)}
    return norma, dispositivos


@pytest.fixture(scope="module")
def dados(tmp_path_factory: pytest.TempPathFactory) -> Path:
    dados = tmp_path_factory.mktemp("dados")
    (dados / "normas.yaml").write_text(MANIFESTO, encoding="utf-8")
    resultado = CliRunner().invoke(app, ["ingerir", "--dados", str(dados)])
    assert resultado.exit_code == 0, resultado.output
    return dados


def test_norma_html_vira_dispositivos(dados: Path) -> None:
    norma, d = ler(dados, "cdc")

    assert norma["estruturada"] is False
    assert norma["nome_oficial"] == "Lei nº 8.078, de 11 de setembro de 1990"
    assert d["art49"]["rotulo"] == "Art. 49."
    assert d["art49_cpt"]["texto_vigente"].startswith("O consumidor pode desistir do contrato")
    assert d["art49_par1u"]["pai"] == "art49"
    assert d["art4_cpt_inc9"]["notas_alteracao"] == [
        "Inciso acrescido pela Lei nº 14.181, de 1º/7/2021"
    ]


def test_norma_estruturada_vira_dispositivos(dados: Path) -> None:
    norma, d = ler(dados, "lgpd")

    assert norma["estruturada"] is True
    assert d["art1"]["rotulo"] == "Art. 1º"
    assert d["art1_cpt"]["texto_vigente"].startswith("Esta Lei dispõe sobre o tratamento")
    assert d["art1_par1u"]["id_original"] == "art1_par1u,lei-13853-2019-07-08"
    assert d["art55-1"]["rotulo"] == "Art. 55-A."
    assert not any("<" in x["texto_vigente"] for x in d.values())


def test_texto_vem_do_caminho_publico_do_binario() -> None:
    cliente = ClienteNormasLegBr()
    try:
        url = url_do_texto(
            json.loads(cliente.baixar_norma("urn:lex:br:federal:lei:1990-09-11;8078"))
        )
        html = cliente.baixar(url).decode("utf-8-sig")
    finally:
        cliente.fechar()

    # O `contentUrl` do JSON aponta para /api/binario/ (404); a ingestão depende do prefixo
    # público, que o portal usa. Se este teste falhar, o portal mudou o caminho.
    assert "/api/public/binario/" in url
    assert "Art. 49" in html
