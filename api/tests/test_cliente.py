"""Cliente do normas.leg.br com transporte simulado; os testes de contrato reais são semanais."""

import json
import time
from datetime import date
from pathlib import Path

import httpx2
import pytest

from artigocerto.normas import ingestao
from artigocerto.normas.cliente import ClienteNormasLegBr, UrnInexistente
from artigocerto.normas.ingestao import baixar_respostas_brutas
from artigocerto.normas.manifesto import EntradaManifesto, ManifestoInvalido
from artigocerto.normas.metadados import MetadadosInvalidos, ler_metadados, url_do_texto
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
        assunto="consumo",
        fase=1,
        planalto_url="https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2013/decreto/d7962.htm",
        texto="original",
        observacao="Nunca alterado (conferido no Planalto).",
    )

    baixar_respostas_brutas(entrada, tmp_path, cliente_com(responder), date(2026, 12, 3))

    assert pedidos[1] == original.replace("/api/binario/", "/api/public/binario/")
    assert (tmp_path / "comercio-eletronico" / "texto-vigente.html").exists()


def test_tipo_de_norma_vem_da_urn_quando_legislation_type_e_texto() -> None:
    dados = json.loads((FIXTURES / "comercio-eletronico" / "norma.json").read_bytes())

    assert dados["legislationType"] == "Decreto Numerado"
    assert ler_metadados(dados).tipo == "decreto"


def test_texto_original_com_compilacao_na_fonte_e_recusado(tmp_path: Path) -> None:
    # A Lei do Inquilinato tem compilação: marcá-la `texto: original` citaria a redação de 1991.
    corpo = (FIXTURES / "inquilinato" / "norma.json").read_bytes()
    entrada = EntradaManifesto(
        slug="inquilinato",
        urn="urn:lex:br:federal:lei:1991-10-18;8245",
        apelido="Lei do Inquilinato",
        assunto="moradia-e-familia",
        fase=1,
        planalto_url="https://www.planalto.gov.br/ccivil_03/leis/l8245.htm",
        texto="original",
        observacao="marcada por engano",
    )
    cliente = cliente_com(lambda pedido: httpx2.Response(200, content=corpo))

    with pytest.raises(MetadadosInvalidos, match="tem compilação vigente"):
        baixar_respostas_brutas(entrada, tmp_path, cliente, date(2026, 12, 3))


def test_resposta_de_outra_urn_e_recusada(tmp_path: Path) -> None:
    corpo = (FIXTURES / "inquilinato" / "norma.json").read_bytes()
    entrada = EntradaManifesto(
        slug="cdc",
        urn="urn:lex:br:federal:lei:1990-09-11;8078",
        apelido="CDC",
        assunto="consumo",
        fase=1,
        planalto_url="https://www.planalto.gov.br/ccivil_03/leis/l8078.htm",
    )
    # O cliente confere a URN; aqui a conferência da ingestão é testada direto com o JSON.
    with pytest.raises(MetadadosInvalidos, match="outra URN"):
        ingestao._conferir_entrada(entrada, json.loads(corpo))


@pytest.mark.parametrize(
    ("urn", "tipo"),
    [
        ("urn:lex:br:federal:constituicao:1988-10-05;1988", "constituicao"),
        ("urn:lex:br:federal:emenda.constitucional:2019-11-12;103", "emenda-constitucional"),
        ("urn:lex:br:federal:lei.complementar:2015-06-01;150", "lei-complementar"),
        ("urn:lex:br:federal:decreto.lei:1943-05-01;5452", "decreto-lei"),
        ("urn:lex:br:federal:medida.provisoria:2026-09-25;1393", "medida-provisoria"),
    ],
)
def test_tipo_de_norma_pela_urn(urn: str, tipo: str) -> None:
    dados = {"legislationIdentifier": urn, "headline": "x", "legislationDate": "2000-01-01"}

    assert ler_metadados(dados).tipo == tipo


@pytest.mark.parametrize(
    "urn", ["urn:lex:br:federal:portaria:2020-01-01;1", "urn:lex:br:federal:lei", "lei 8078"]
)
def test_urn_desconhecida_ou_malformada_falha(urn: str) -> None:
    dados = {"legislationIdentifier": urn, "headline": "x", "legislationDate": "2000-01-01"}

    with pytest.raises(MetadadosInvalidos):
        ler_metadados(dados)


def test_versao_marcada_pt_tem_prioridade_sobre_sem_idioma() -> None:
    dados = {
        "legislationIdentifier": "urn:lex:br:federal:lei:2000-01-01;1",
        "encoding": [
            {"version": "Current", "contentUrl": "https://normas.leg.br/api/binario/sem/texto"},
            {
                "version": "Current",
                "inLanguage": "pt",
                "contentUrl": "https://normas.leg.br/api/binario/pt/texto",
            },
            {
                "version": "Current",
                "inLanguage": "en",
                "contentUrl": "https://normas.leg.br/api/binario/en/texto",
            },
        ],
    }

    assert url_do_texto(dados) == "https://normas.leg.br/api/public/binario/pt/texto"


def test_manifesto_rejeita_valor_de_texto_desconhecido() -> None:
    with pytest.raises(ManifestoInvalido, match="'vigente' ou 'original'"):
        EntradaManifesto(
            slug="x",
            urn="u",
            apelido="X",
            assunto="consumo",
            fase=1,
            planalto_url="p",
            texto="orignal",  # type: ignore[arg-type]
        )


def test_manifesto_rejeita_valor_de_articulado_desconhecido() -> None:
    with pytest.raises(ManifestoInvalido, match="'norma' ou 'anexo'"):
        EntradaManifesto(
            slug="x",
            urn="u",
            apelido="X",
            assunto="consumo",
            fase=1,
            planalto_url="p",
            articulado="anexos",  # type: ignore[arg-type]
        )


def test_manifesto_rejeita_assunto_desconhecido() -> None:
    with pytest.raises(ManifestoInvalido, match="assunto deve ser um de consumo, "):
        EntradaManifesto(
            slug="x",
            urn="u",
            apelido="X",
            assunto="previdencia",  # type: ignore[arg-type]
            fase=1,
            planalto_url="p",
        )
