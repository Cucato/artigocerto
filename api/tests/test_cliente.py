"""Cliente do normas.leg.br com transporte simulado; os testes de contrato reais são semanais."""

import json
import time
from datetime import date
from pathlib import Path

import httpx2
import pytest

from artigocerto.normas.cliente import ClienteNormasLegBr, UrnInexistente
from artigocerto.normas.ingestao import baixar_respostas_brutas
from artigocerto.normas.manifesto import EntradaManifesto
from artigocerto.normas.metadados import ler_metadados, url_do_texto
from tests.apoio import FIXTURES

URN_CDC = "urn:lex:br:federal:lei:1990-09-11;8078"


def cliente_com(responder: object, pausa: float = 0.0) -> ClienteNormasLegBr:
    return ClienteNormasLegBr(pausa, transporte=httpx2.MockTransport(responder))  # type: ignore[arg-type]


def test_baixa_a_norma_pelo_endpoint_maior_detalhe() -> None:
    pedidos: list[httpx2.Request] = []
    corpo = (FIXTURES / "cdc" / "norma.json").read_bytes()

    def responder(pedido: httpx2.Request) -> httpx2.Response:
        pedidos.append(pedido)
        return httpx2.Response(200, content=corpo)

    bruto = cliente_com(responder).baixar_norma(URN_CDC)

    assert bruto == corpo
    assert pedidos[0].url.path == "/api/public/normas"
    assert pedidos[0].url.params["urn"] == URN_CDC
    assert pedidos[0].url.params["tipo_documento"] == "maior-detalhe"


def test_urn_inexistente_falha_com_mensagem_clara() -> None:
    urn = "urn:lex:br:federal:lei:1990-09-11;99999"

    def responder(pedido: httpx2.Request) -> httpx2.Response:
        # Comportamento real verificado em 03/12/2026: 200 só com a URN de volta.
        return httpx2.Response(200, json={"urn": urn})

    with pytest.raises(UrnInexistente, match=r"não conhece a URN .*99999; confira o manifesto"):
        cliente_com(responder).baixar_norma(urn)


def test_pausa_entre_requisicoes() -> None:
    cliente = cliente_com(lambda pedido: httpx2.Response(200, content=b"ok"), pausa=0.2)

    inicio = time.monotonic()
    cliente.baixar("/a")
    cliente.baixar("/b")

    assert time.monotonic() - inicio >= 0.2


def test_texto_vigente_usa_a_versao_current_em_portugues_no_caminho_publico() -> None:
    dados = json.loads((FIXTURES / "cdc" / "norma.json").read_bytes())

    url = url_do_texto(dados)

    assert url.startswith("https://normas.leg.br/api/public/binario/")
    assert url.endswith("/texto")


def test_norma_marcada_como_texto_original_baixa_a_versao_original(tmp_path: Path) -> None:
    corpo = (FIXTURES / "comercio-eletronico" / "norma.json").read_bytes()
    original = next(
        v["contentUrl"] for v in json.loads(corpo)["encoding"] if v["version"] == "Original"
    )
    pedidos: list[str] = []

    def responder(pedido: httpx2.Request) -> httpx2.Response:
        pedidos.append(str(pedido.url))
        if pedido.url.path == "/api/public/normas":
            return httpx2.Response(200, content=corpo)
        return httpx2.Response(200, content=b"<html></html>")

    entrada = EntradaManifesto(
        slug="comercio-eletronico",
        urn="urn:lex:br:federal:decreto:2013-03-15;7962",
        apelido="Decreto do Comércio Eletrônico",
        fase=1,
        planalto_url="https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2013/decreto/d7962.htm",
        texto="original",
    )

    baixar_respostas_brutas(entrada, tmp_path, cliente_com(responder), date(2026, 12, 3))

    assert pedidos[1] == original.replace("/api/binario/", "/api/public/binario/")
    assert (tmp_path / "comercio-eletronico" / "texto-vigente.html").exists()


def test_tipo_de_norma_vem_da_urn_quando_legislation_type_e_texto() -> None:
    dados = json.loads((FIXTURES / "comercio-eletronico" / "norma.json").read_bytes())

    assert dados["legislationType"] == "Decreto Numerado"
    assert ler_metadados(dados).tipo == "decreto"
