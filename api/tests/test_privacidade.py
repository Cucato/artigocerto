"""Costura A: nenhum texto de Pergunta nem IP chega aos logs ou ao Sentry (LGPD, #13).

A sentinela é uma string que não existe em nenhum outro lugar: se ela aparecer na saída dos
logs ou num envelope enviado ao Sentry, a Pergunta vazou.
"""

import json
import logging
import logging.config
from collections.abc import Callable, Iterator
from datetime import datetime
from typing import Any

import psycopg
import pytest
import sentry_sdk
from fastapi.testclient import TestClient
from sentry_sdk.envelope import Envelope
from sentry_sdk.transport import Transport
from uvicorn.config import LOGGING_CONFIG

from artigocerto.config import Configuracao
from artigocerto.resposta.llm import LLMRoteirizado
from artigocerto.web.app import criar_app
from artigocerto.web.limites import relogio_padrao
from artigocerto.web.privacidade import registrar_pergunta
from tests.apoio import VetorizadorFalso, ativar_indexacao_vazia

SENTINELA = "sentinela-lgpd-5f2a9c"
IP = "203.0.113.77"
PERGUNTA = {"pergunta": f"comprei pela internet ({SENTINELA}) e me arrependi, o que faço?"}


class SentryCapturado(Transport):
    """Guarda os envelopes em vez de mandá-los ao Sentry."""

    def __init__(self) -> None:
        super().__init__()
        self.envelopes: list[Envelope] = []

    def capture_envelope(self, envelope: Envelope) -> None:
        self.envelopes.append(envelope)

    @property
    def bruto(self) -> str:
        return "".join(e.serialize().decode() for e in self.envelopes)

    @property
    def eventos(self) -> list[dict[str, Any]]:
        return [evento for e in self.envelopes if (evento := e.get_event()) is not None]


@pytest.fixture
def sentry() -> Iterator[SentryCapturado]:
    capturado = SentryCapturado()
    yield capturado
    sentry_sdk.get_global_scope().set_client(None)


def criar_cliente(
    url_banco: str, sentry: SentryCapturado, relogio: Callable[[], datetime] = relogio_padrao
) -> TestClient:
    with psycopg.connect(url_banco, autocommit=True) as conexao:
        conexao.execute("DELETE FROM contador")
    # Indexação vazia: a Pergunta passa por todo o fluxo e termina em Recusa, sem LLM de verdade.
    ativar_indexacao_vazia(url_banco)
    configuracao = Configuracao(
        database_url=url_banco,
        segredo_limites="segredo-de-teste",
        sentry_dsn="https://chave-publica@sentry.exemplo/1",
    )
    app = criar_app(
        configuracao,
        carregar_vetorizador=VetorizadorFalso,
        relogio=relogio,
        transporte_sentry=sentry,
        llm=LLMRoteirizado([]),
    )
    app.state.carregamento.iniciar()
    assert app.state.carregamento.aguardar(5)
    return TestClient(app)


def linhas_de_log(saida: str) -> list[dict[str, Any]]:
    """Cada linha da saída é um objeto JSON (log estruturado)."""
    return [json.loads(linha) for linha in saida.splitlines() if linha.strip()]


def test_pergunta_nao_deixa_texto_nem_ip_nos_logs(
    url_banco: str, sentry: SentryCapturado, capsys: pytest.CaptureFixture[str]
) -> None:
    with criar_cliente(url_banco, sentry) as cliente:
        retorno = cliente.post("/perguntas", json=PERGUNTA, headers={"X-Real-IP": IP})
    sentry_sdk.flush()

    assert retorno.status_code == 200
    saida = capsys.readouterr().err
    assert SENTINELA not in saida
    assert IP not in saida
    assert SENTINELA not in sentry.bruto
    assert IP not in sentry.bruto
    acesso = [linha for linha in linhas_de_log(saida) if linha.get("rota") == "/perguntas"]
    assert len(acesso) == 1
    assert acesso[0]["metodo"] == "POST"
    assert acesso[0]["status"] == 200
    assert len(acesso[0]["requisicao"]) == 32
    [pergunta] = [linha for linha in linhas_de_log(saida) if linha["mensagem"] == "pergunta"]
    assert pergunta["recusa"] is True
    assert pergunta["requisicao"] == acesso[0]["requisicao"]


def test_pergunta_que_falha_nao_deixa_texto_nem_ip_nos_logs_nem_no_sentry(
    url_banco: str, sentry: SentryCapturado, capsys: pytest.CaptureFixture[str]
) -> None:
    def relogio_quebrado() -> datetime:
        # Simula uma exceção cuja mensagem carrega a Pergunta, como a SaidaInvalidaDoLLM, que
        # guarda o começo do que o LLM devolveu (e o LLM pode repetir a Pergunta).
        raise RuntimeError(f"falhou ao processar: {PERGUNTA['pergunta']}")

    with criar_cliente(url_banco, sentry, relogio_quebrado) as cliente:
        retorno = cliente.post("/perguntas", json=PERGUNTA, headers={"X-Real-IP": IP})
    sentry_sdk.flush()

    assert retorno.status_code == 500
    saida = capsys.readouterr().err
    assert SENTINELA not in saida
    assert IP not in saida
    assert SENTINELA not in sentry.bruto
    assert IP not in sentry.bruto
    # O erro foi registrado nos dois lugares (sem isso, o teste passaria sem provar nada).
    erros = [
        linha
        for linha in linhas_de_log(saida)
        if linha.get("requisicao") and linha["nivel"] == "error"
    ]
    assert len(erros) == 1
    assert erros[0]["excecao"][0]["tipo"] == "RuntimeError"
    assert erros[0]["excecao"][0]["pilha"]
    assert len(sentry.eventos) == 1
    evento = sentry.eventos[0]
    assert evento["exception"]["values"][-1]["type"] == "RuntimeError"
    assert evento["tags"]["requisicao"] == erros[0]["requisicao"]


def test_access_log_do_uvicorn_fica_desligado(
    url_banco: str, sentry: SentryCapturado, capsys: pytest.CaptureFixture[str]
) -> None:
    # Como o uvicorn faz antes de chamar a factory: access log ligado, em INFO.
    logging.config.dictConfig(LOGGING_CONFIG)
    criar_cliente(url_banco, sentry)

    # O formato do access log do uvicorn: o primeiro argumento é o endereço do cliente.
    logging.getLogger("uvicorn.access").info(
        '%s - "%s %s HTTP/%s" %d', f"{IP}:51000", "POST", "/perguntas", "1.1", 200
    )

    saida = capsys.readouterr()
    assert IP not in saida.out + saida.err


def test_log_da_pergunta_tem_so_os_campos_do_log_estruturado(
    url_banco: str, sentry: SentryCapturado, capsys: pytest.CaptureFixture[str]
) -> None:
    criar_cliente(url_banco, sentry)

    registrar_pergunta(
        latencia_busca_ms=12.5,
        latencia_llm_ms=830.0,
        trechos=20,
        recusa=False,
        citacoes=["art49_cpt", "art49_par1u"],
        citacoes_invalidas=1,
        indexacao=3,
    )
    logging.getLogger("artigocerto").info(
        "campo fora da lista", extra={"pergunta": SENTINELA, "trechos": 5}
    )

    linhas = {linha["mensagem"]: linha for linha in linhas_de_log(capsys.readouterr().err)}
    pergunta, fora_da_lista = linhas["pergunta"], linhas["campo fora da lista"]
    assert {k: v for k, v in pergunta.items() if k not in {"momento", "origem"}} == {
        "nivel": "info",
        "mensagem": "pergunta",
        "latencia_busca_ms": 12.5,
        "latencia_llm_ms": 830.0,
        "trechos": 20,
        "recusa": False,
        "citacoes": ["art49_cpt", "art49_par1u"],
        "citacoes_invalidas": 1,
        "indexacao": 3,
    }
    assert "pergunta" not in fora_da_lista
    assert fora_da_lista["trechos"] == 5
