"""Logs estruturados e Sentry sem texto de Pergunta nem IP (LGPD por construção, spec #1).

Três barreiras, cada uma coberta pelo teste da sentinela:

- O log sai em JSON só com os campos de `CAMPOS_PERMITIDOS`; qualquer outro `extra` é
  descartado. Exceções saem com tipo e pilha, sem a mensagem.
- O access log do uvicorn (que traz o IP) fica desligado; quem registra cada requisição é o
  `RegistroDeRequisicoes`, com a rota e não o caminho cru.
- O Sentry não coleta usuário, cabeçalhos, cookies, query, corpo nem variáveis locais, e o
  `_limpar_evento` remove do evento o que ainda sobrar (corpo, variáveis, mensagem da exceção).

A mensagem da exceção fica de fora porque pode carregar a Pergunta: a `SaidaInvalidaDoLLM`,
por exemplo, guarda o começo do que o LLM devolveu, e o LLM pode repetir a Pergunta. Onde a
mensagem é útil e não pode conter Pergunta (ex.: a carga do modelo), registre-a explicitamente.
"""

import json
import logging
import sys
import time
import traceback
import uuid
from contextvars import ContextVar
from datetime import UTC, datetime
from typing import Any

import sentry_sdk
from sentry_sdk.integrations.logging import LoggingIntegration
from sentry_sdk.transport import Transport
from sentry_sdk.types import Event, Hint
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

CAMPOS_PERMITIDOS = frozenset(
    {
        # Access log: um registro por requisição.
        "metodo",
        "rota",
        "status",
        "duracao_ms",
        # Uma Pergunta processada (spec #1, "Abuso e privacidade").
        "latencia_busca_ms",
        "latencia_llm_ms",
        "trechos",
        "recusa",
        "citacoes",
        "citacoes_invalidas",
        "indexacao",
    }
)

_id_requisicao: ContextVar[str | None] = ContextVar("id_requisicao", default=None)
registro = logging.getLogger(__name__)


def registrar_pergunta(
    *,
    latencia_busca_ms: float,
    latencia_llm_ms: float | None,
    trechos: int,
    recusa: bool,
    citacoes: list[str],
    citacoes_invalidas: int,
    indexacao: int,
) -> None:
    """Registra uma Pergunta processada; `citacoes` são ids de Dispositivo.

    `latencia_llm_ms` é None quando o corte de similaridade recusou antes do LLM.
    `citacoes_invalidas` é só a contagem: o LLM pode escrever qualquer coisa no lugar de um id,
    inclusive a Pergunta.
    """
    registro.info(
        "pergunta",
        extra={
            "latencia_busca_ms": latencia_busca_ms,
            "latencia_llm_ms": latencia_llm_ms,
            "trechos": trechos,
            "recusa": recusa,
            "citacoes": citacoes,
            "citacoes_invalidas": citacoes_invalidas,
            "indexacao": indexacao,
        },
    )


class FormatoJson(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        linha: dict[str, Any] = {
            "momento": datetime.fromtimestamp(record.created, UTC).isoformat(
                timespec="milliseconds"
            ),
            "nivel": record.levelname.lower(),
            "origem": record.name,
            "mensagem": record.getMessage(),
        }
        if (id_requisicao := _id_requisicao.get()) is not None:
            linha["requisicao"] = id_requisicao
        for campo in sorted(CAMPOS_PERMITIDOS & record.__dict__.keys()):
            linha[campo] = record.__dict__[campo]
        if record.exc_info and record.exc_info[1] is not None:
            linha["excecao"] = _descrever_excecao(record.exc_info[1])
        return json.dumps(linha, ensure_ascii=False, default=str)


def _descrever_excecao(erro: BaseException) -> list[dict[str, Any]]:
    """Tipo e pilha de cada exceção da cadeia (`raise ... from`), sem a mensagem."""
    cadeia: list[dict[str, Any]] = []
    vistas: set[int] = set()
    atual: BaseException | None = erro
    while atual is not None and id(atual) not in vistas:
        vistas.add(id(atual))
        tipo = type(atual)
        nome = tipo.__qualname__
        cadeia.append(
            {
                "tipo": nome if tipo.__module__ == "builtins" else f"{tipo.__module__}.{nome}",
                "pilha": [
                    f"{quadro.filename}:{quadro.lineno} {quadro.name}"
                    for quadro in traceback.extract_tb(atual.__traceback__)
                ],
            }
        )
        atual = atual.__cause__ or (None if atual.__suppress_context__ else atual.__context__)
    return cadeia


class _SaidaPadrao(logging.Handler):
    """Escreve no `sys.stderr` do momento da escrita, e não no da criação do handler."""

    def emit(self, record: logging.LogRecord) -> None:
        try:
            sys.stderr.write(self.format(record) + "\n")
            sys.stderr.flush()
        except Exception:
            self.handleError(record)


def configurar_logs() -> None:
    """Põe todos os logs (os do uvicorn também) no formato JSON e desliga o access log."""
    raiz = logging.getLogger()
    if not any(isinstance(handler, _SaidaPadrao) for handler in raiz.handlers):
        saida = _SaidaPadrao()
        saida.setFormatter(FormatoJson())
        raiz.addHandler(saida)
    # Só os loggers do ArtigoCerto sobem para INFO; o uvicorn segue o seu `--log-level`.
    logging.getLogger("artigocerto").setLevel(logging.INFO)
    # O uvicorn configura handlers próprios, em texto e com o traceback completo; sem eles,
    # os registros sobem para a raiz e passam pelo FormatoJson.
    for nome in ("uvicorn", "uvicorn.error"):
        logger = logging.getLogger(nome)
        logger.handlers.clear()
        logger.propagate = True
    # O access log do uvicorn começa pelo IP do cliente. Desligado aqui também, e não só pelo
    # `--no-access-log` do Dockerfile: quem rodar o uvicorn à mão não o liga sem querer.
    acesso = logging.getLogger("uvicorn.access")
    acesso.handlers.clear()
    acesso.propagate = False
    acesso.disabled = True


def iniciar_sentry(dsn: str, transporte: Transport | None = None) -> None:
    """Liga o Sentry só para erros, sem dados pessoais. Sem DSN, não faz nada."""
    if not dsn:
        return
    sentry_sdk.init(
        dsn=dsn,
        transport=transporte,
        data_collection={
            "user_info": False,
            "cookies": {"mode": "off"},
            "http_headers": {"request": {"mode": "off"}},
            "http_bodies": [],
            "url_query_params": {"mode": "off"},
            "stack_frame_variables": False,
            "gen_ai": {"inputs": False, "outputs": False},
            "database_query_data": False,
        },
        before_send=_limpar_evento,
        # Ela mandaria mensagens e `extra` dos logs ao Sentry sem passar por CAMPOS_PERMITIDOS.
        # Não vem ligada por padrão no sentry-sdk 3; fica desligada aqui caso isso mude.
        disabled_integrations=[LoggingIntegration],
    )


def _limpar_evento(evento: Event, _dica: Hint) -> Event:
    """Última barreira antes do envio, caso alguma integração colete mais do que o pedido."""
    pedido = evento.get("request")
    if pedido is not None:
        evento["request"] = {k: pedido[k] for k in ("method", "url") if k in pedido}
    evento.pop("user", None)
    excecoes = evento.get("exception", {}).get("values", [])
    linhas = evento.get("threads", {}).get("values", [])
    for excecao in excecoes:
        excecao.pop("value", None)
    for item in [*excecoes, *linhas]:
        for quadro in (item.get("stacktrace") or {}).get("frames", []):
            quadro.pop("vars", None)
    return evento


class RegistroDeRequisicoes:
    """Middleware ASGI: id por requisição, access log sem IP e erros sem dados pessoais.

    Um erro não tratado vira uma resposta 500, um evento no Sentry e um registro de log,
    ligados pelo mesmo id de requisição.
    """

    def __init__(self, app: ASGIApp) -> None:
        self._app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self._app(scope, receive, send)
            return
        id_requisicao = uuid.uuid4().hex
        token = _id_requisicao.set(id_requisicao)
        try:
            # Escopo próprio: a tag não vaza para requisições simultâneas.
            with sentry_sdk.isolation_scope() as escopo:
                escopo.set_tag("requisicao", id_requisicao)
                await self._registrar(scope, receive, send)
        finally:
            _id_requisicao.reset(token)

    async def _registrar(self, scope: Scope, receive: Receive, send: Send) -> None:
        inicio = time.perf_counter()
        status = 500
        respondeu = False

        async def enviar(mensagem: Message) -> None:
            nonlocal status, respondeu
            if mensagem["type"] == "http.response.start":
                status = mensagem["status"]
                respondeu = True
            await send(mensagem)

        try:
            await self._app(scope, receive, enviar)
        except Exception as erro:
            sentry_sdk.capture_exception(erro)
            registro.exception("erro ao processar a requisição")
            if respondeu:
                raise
            await JSONResponse({"detail": "Erro interno"}, status_code=500)(scope, receive, send)
        finally:
            # A rota casada ("/perguntas"), não o caminho pedido, que pode trazer qualquer coisa.
            rota = scope.get("route")
            registro.info(
                "requisição",
                extra={
                    "metodo": scope["method"],
                    "rota": getattr(rota, "path", None),
                    "status": status,
                    "duracao_ms": round((time.perf_counter() - inicio) * 1000, 1),
                },
            )
