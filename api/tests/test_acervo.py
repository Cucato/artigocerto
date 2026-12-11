"""Costura A: o Acervo carregado do snapshot aparece em `GET /normas`."""

from pathlib import Path

import psycopg
from fastapi.testclient import TestClient
from typer.testing import CliRunner

from artigocerto.__main__ import app
from artigocerto.config import RAIZ_REPOSITORIO
from artigocerto.normas.carga import carregar_acervo
from artigocerto.normas.manifesto import ler_manifesto
from artigocerto.normas.snapshot import ler_snapshot
from tests.apoio import ingerir_sem_rede, preparar_dados


def carregar_fixtures(url_banco: str, tmp_path: Path) -> Path:
    dados = preparar_dados(tmp_path)
    ingerir_sem_rede(dados)
    with psycopg.connect(url_banco) as conexao:
        carregar_acervo(conexao, dados / "snapshot")
    return dados


def test_acervo_lista_as_normas_carregadas(
    cliente: TestClient, url_banco: str, tmp_path: Path
) -> None:
    carregar_fixtures(url_banco, tmp_path)

    retorno = cliente.get("/normas")

    assert retorno.status_code == 200
    acervo = retorno.json()
    assert [n["apelido"] for n in acervo] == [
        "CDC",
        "CLT",
        "Código Civil",
        "Decreto do Comércio Eletrônico",
        "Decreto do SAC",
        "Lei do Bem de Família",
        "Lei do Inquilinato",
        "Lei Maria da Penha",
        "LGPD",
    ]
    assert acervo[0] == {
        "urn": "urn:lex:br:federal:lei:1990-09-11;8078",
        "tipo": "lei",
        "nome_oficial": "Lei nº 8.078, de 11 de setembro de 1990",
        "apelido": "CDC",
        "assunto": "consumo",
        "consultada_em": "2026-12-03",
        "link": "https://normas.leg.br/?urn=urn:lex:br:federal:lei:1990-09-11;8078",
    }
    assert [n["tipo"] for n in acervo] == [
        "lei",
        "decreto-lei",
        "lei",
        "decreto",
        "decreto",
        "lei",
        "lei",
        "lei",
        "lei",
    ]
    assert [n["assunto"] for n in acervo] == [
        "consumo",
        "trabalho-e-previdencia",
        "moradia-e-familia",
        "consumo",
        "consumo",
        "moradia-e-familia",
        "moradia-e-familia",
        "internet-e-dados",
    ]


def test_snapshot_versionado_tem_o_assunto_do_manifesto() -> None:
    # O snapshot só muda pelo `ingerir`: um assunto trocado no manifesto sem ingerir de novo não
    # chegaria ao banco.
    dados = RAIZ_REPOSITORIO / "dados"
    manifesto = {e.slug: e.assunto for e in ler_manifesto(dados / "normas.yaml")}
    snapshot = {norma.slug: norma.assunto for norma, _ in ler_snapshot(dados / "snapshot")}

    assert snapshot == manifesto


def test_carregar_de_novo_substitui_os_dispositivos(url_banco: str, tmp_path: Path) -> None:
    dados = carregar_fixtures(url_banco, tmp_path)
    with psycopg.connect(url_banco) as conexao:
        antes = conexao.execute("SELECT count(*) FROM dispositivo").fetchone()

    resultado = CliRunner().invoke(
        app, ["carregar", "--dados", str(dados)], env={"DATABASE_URL": url_banco}
    )

    assert resultado.exit_code == 0, resultado.output
    assert "CDC" in resultado.output
    with psycopg.connect(url_banco) as conexao:
        depois = conexao.execute("SELECT count(*) FROM dispositivo").fetchone()
        normas = conexao.execute("SELECT count(*) FROM norma").fetchone()
    assert depois == antes
    assert normas == (9,)
