"""Testes de contrato contra a API real do normas.leg.br (não documentada).

Rodam só no job semanal (`pytest -m contrato`): se falharem, o formato da fonte mudou e a
ingestão precisa de ajuste. Os outros testes usam recortes gravados e nunca tocam a rede.

As asserções olham estrutura (ids, rótulos, tipo de Norma), não redação: uma lei alterada
muda o texto sem mudar o formato, e isso não deve abrir issue.
"""

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from artigocerto.__main__ import app
from tests.apoio import MANIFESTO, ler

pytestmark = pytest.mark.contrato


@pytest.fixture(scope="module")
def dados(tmp_path_factory: pytest.TempPathFactory) -> Path:
    dados = tmp_path_factory.mktemp("dados")
    (dados / "normas.yaml").write_text(MANIFESTO, encoding="utf-8")
    # Uma Norma de cada tipo: o CDC vem só em HTML; a LGPD é estruturada (árvore no JSON); o
    # Decreto do SAC só tem o original, com `encoding` objeto; a Lei do Bem de Família não informa
    # o idioma.
    for apelido in ("CDC", "LGPD", "Decreto do SAC", "Lei do Bem de Família"):
        # Sem capturar exceções: erro de rede ou de parser chega ao log com o traceback.
        resultado = CliRunner().invoke(
            app, ["ingerir", "--dados", str(dados), "--apelido", apelido], catch_exceptions=False
        )
        assert resultado.exit_code == 0, resultado.output
        # Hoje a ingestão das duas não gera aviso; um aviso novo é o parser estranhando a fonte.
        assert "aviso:" not in resultado.output, resultado.output
    return dados


def test_norma_html_vira_dispositivos(dados: Path) -> None:
    norma, d = ler(dados, "cdc")

    assert norma["estruturada"] is False
    assert d["art49"]["tipo"] == "artigo"
    assert d["art49"]["rotulo"] == "Art. 49."
    assert d["art49_cpt"]["pai"] == "art49"
    assert d["art49_par1u"]["rotulo"] == "Parágrafo único."
    assert d["art49_par1u"]["artigo"] == "art49"
    assert d["art4_cpt_inc9"]["rotulo"] == "IX -"
    assert d["art4_cpt_inc9"]["notas_alteracao"]
    assert "acrescido" not in d["art4_cpt_inc9"]["texto_vigente"]


def test_norma_estruturada_vira_dispositivos(dados: Path) -> None:
    norma, d = ler(dados, "lgpd")

    assert norma["estruturada"] is True
    assert d["art1"]["rotulo"] == "Art. 1º"
    assert d["art1_cpt"]["pai"] == "art1"
    assert d["art1_par1u"]["id_original"] == "art1_par1u,lei-13853-2019-07-08"
    assert d["art55-1"]["rotulo"] == "Art. 55-A."
    assert not any("<" in x["texto_vigente"] for x in d.values())


def test_texto_vem_do_caminho_publico_do_binario(dados: Path) -> None:
    # Lê o que a ingestão já baixou, sem pedir de novo ao servidor.
    norma = json.loads((dados / "brutos" / "cdc" / "norma.json").read_bytes())
    html = (dados / "brutos" / "cdc" / "texto-vigente.html").read_bytes().decode("utf-8-sig")
    urls = [v["contentUrl"] for v in norma["encoding"] if v.get("version") == "Current"]

    # O JSON aponta para /api/binario/, que responde 404; a ingestão troca pelo prefixo público,
    # como o portal faz. Se o JSON mudar de caminho, a troca deixa de valer.
    assert any("/api/binario/" in url for url in urls), urls
    assert "Art. 49" in html


def test_formatos_da_fase_2_continuam_lidos(dados: Path) -> None:
    _, sac = ler(dados, "sac")
    _, bem = ler(dados, "bem-de-familia")

    assert sac["art1"]["rotulo"].startswith("Art. 1")
    assert sac["art1_cpt"]["texto_vigente"]
    assert bem["art1_cpt"]["texto_vigente"]
