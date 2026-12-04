"""Costura A: limites contra abuso em `POST /perguntas`, sem guardar IPs (Q18 e Q22)."""

import json
from collections.abc import Iterator
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import httpx2
import psycopg
import pytest
from fastapi.testclient import TestClient

from artigocerto.config import Configuracao
from artigocerto.web.app import criar_app
from tests.apoio import VetorizadorFalso

FUSO = ZoneInfo("America/Sao_Paulo")
PERGUNTA = {"pergunta": "comprei pela internet e me arrependi, o que faço?"}


class Relogio:
    def __init__(self) -> None:
        self.agora = datetime(2026, 12, 3, 10, 0, 30, tzinfo=FUSO)

    def __call__(self) -> datetime:
        return self.agora

    def avancar(self, **intervalo: float) -> None:
        self.agora += timedelta(**intervalo)


@pytest.fixture
def relogio() -> Relogio:
    return Relogio()


def criar_cliente(
    url_banco: str,
    relogio: Relogio,
    transporte: httpx2.BaseTransport | None = None,
    **config: object,
) -> TestClient:
    configuracao = Configuracao(
        database_url=url_banco,
        segredo_limites="segredo-de-teste",
        limite_por_minuto=2,
        limite_por_dia=4,
        teto_diario_global=6,
        **config,  # type: ignore[arg-type]
    )
    app = criar_app(
        configuracao,
        carregar_vetorizador=VetorizadorFalso,
        relogio=relogio,
        transporte_turnstile=transporte,
    )
    return TestClient(app)


@pytest.fixture
def cliente_limitado(url_banco: str, relogio: Relogio) -> Iterator[TestClient]:
    with psycopg.connect(url_banco, autocommit=True) as conexao:
        conexao.execute("DELETE FROM contador")
    with criar_cliente(url_banco, relogio) as cliente:
        yield cliente


def perguntar(cliente: TestClient, ip: str = "203.0.113.7") -> httpx2.Response:
    return cliente.post("/perguntas", json=PERGUNTA, headers={"X-Real-IP": ip})


def test_limite_por_minuto_responde_429_com_mensagem_humana(cliente_limitado: TestClient) -> None:
    assert perguntar(cliente_limitado).status_code == 200
    assert perguntar(cliente_limitado).status_code == 200

    retorno = perguntar(cliente_limitado)

    assert retorno.status_code == 429
    assert retorno.json() == {
        "motivo": "limite_ip",
        "mensagem": "Você fez muitas perguntas em pouco tempo. Tente de novo em um minuto.",
    }
    assert retorno.headers["Retry-After"] == "30"


def test_limite_por_minuto_libera_no_minuto_seguinte(
    cliente_limitado: TestClient, relogio: Relogio
) -> None:
    perguntar(cliente_limitado)
    perguntar(cliente_limitado)
    relogio.avancar(minutes=1)

    assert perguntar(cliente_limitado).status_code == 200


def test_limite_por_dia_por_ip(cliente_limitado: TestClient, relogio: Relogio) -> None:
    for _ in range(4):
        assert perguntar(cliente_limitado).status_code == 200
        relogio.avancar(minutes=1)

    retorno = perguntar(cliente_limitado)

    assert retorno.status_code == 429
    assert retorno.json()["motivo"] == "limite_ip"
    assert retorno.json()["mensagem"] == (
        "Você atingiu o limite de perguntas de hoje. Volte amanhã."
    )
    assert perguntar(cliente_limitado, ip="198.51.100.20").status_code == 200


def test_teto_diario_global_vale_para_todos_os_ips(
    cliente_limitado: TestClient, relogio: Relogio
) -> None:
    for numero in range(6):
        assert perguntar(cliente_limitado, ip=f"192.0.2.{numero}").status_code == 200

    retorno = perguntar(cliente_limitado, ip="192.0.2.99")

    assert retorno.status_code == 429
    assert retorno.json() == {
        "motivo": "teto_global",
        "mensagem": "O ArtigoCerto atingiu o limite de perguntas de hoje. Volte amanhã.",
    }


def test_dia_seguinte_zera_os_limites_e_limpa_as_janelas_vencidas(
    cliente_limitado: TestClient, relogio: Relogio, url_banco: str
) -> None:
    for _ in range(4):
        perguntar(cliente_limitado)
        relogio.avancar(minutes=1)
    relogio.avancar(days=2)

    assert perguntar(cliente_limitado).status_code == 200
    with psycopg.connect(url_banco) as conexao:
        janelas = conexao.execute("SELECT min(janela) FROM contador").fetchone()
    assert janelas is not None and janelas[0] >= relogio.agora - timedelta(days=1)


def test_ip_cru_nunca_e_gravado(cliente_limitado: TestClient, url_banco: str) -> None:
    perguntar(cliente_limitado, ip="203.0.113.7")

    with psycopg.connect(url_banco) as conexao:
        linhas = conexao.execute("SELECT escopo, chave FROM contador").fetchall()
    assert linhas
    assert all("203.0.113.7" not in chave for _, chave in linhas)
    assert all(len(chave) == 64 for escopo, chave in linhas if escopo.startswith("ip_"))


def test_mesmo_ip_em_dias_diferentes_tem_chaves_diferentes(
    cliente_limitado: TestClient, relogio: Relogio, url_banco: str
) -> None:
    def chave_do_dia() -> str:
        with psycopg.connect(url_banco) as conexao:
            linha = conexao.execute(
                "SELECT chave FROM contador WHERE escopo = 'ip_dia' ORDER BY janela DESC LIMIT 1"
            ).fetchone()
        assert linha is not None
        return str(linha[0])

    perguntar(cliente_limitado)
    primeiro_dia = chave_do_dia()
    relogio.avancar(days=1)
    perguntar(cliente_limitado)

    assert chave_do_dia() != primeiro_dia


@pytest.mark.parametrize(("tamanho", "status"), [(500, 200), (501, 422)])
def test_tamanho_maximo_da_pergunta(
    cliente_limitado: TestClient, tamanho: int, status: int
) -> None:
    retorno = cliente_limitado.post(
        "/perguntas", json={"pergunta": "a" * tamanho}, headers={"X-Real-IP": "203.0.113.50"}
    )

    assert retorno.status_code == status


def test_turnstile_ativo_exige_token_valido(url_banco: str, relogio: Relogio) -> None:
    verificados: list[dict[str, str]] = []

    def cloudflare(pedido: httpx2.Request) -> httpx2.Response:
        dados = dict(httpx2.QueryParams(pedido.content.decode()))
        verificados.append(dados)
        return httpx2.Response(200, json={"success": dados.get("response") == "token-bom"})

    with criar_cliente(
        url_banco,
        relogio,
        transporte=httpx2.MockTransport(cloudflare),
        turnstile_ativo=True,
        turnstile_segredo="segredo-turnstile",
    ) as cliente:
        sem_token = cliente.post("/perguntas", json=PERGUNTA)
        token_ruim = cliente.post("/perguntas", json={**PERGUNTA, "token_turnstile": "ruim"})
        token_bom = cliente.post("/perguntas", json={**PERGUNTA, "token_turnstile": "token-bom"})

    assert sem_token.status_code == 403
    assert json.loads(sem_token.content)["motivo"] == "verificacao"
    assert token_ruim.status_code == 403
    assert token_bom.status_code == 200
    assert verificados[-1] == {"secret": "segredo-turnstile", "response": "token-bom"}
