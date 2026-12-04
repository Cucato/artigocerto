from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager
from datetime import date, datetime
from typing import Annotated

import httpx2
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pgvector.psycopg import register_vector_async
from psycopg_pool import AsyncConnectionPool
from pydantic import BaseModel, StringConstraints

from artigocerto.busca.embedding import Embedder, Vetorizador
from artigocerto.config import Configuracao
from artigocerto.normas.consultas import listar_acervo
from artigocerto.resposta.recusa import Recusa
from artigocerto.web.carregamento import CarregamentoDoModelo
from artigocerto.web.limites import Limitador, relogio_padrao
from artigocerto.web.turnstile import VerificadorTurnstile

TAMANHO_MAXIMO_PERGUNTA = 500


class PedidoPergunta(BaseModel):
    pergunta: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=TAMANHO_MAXIMO_PERGUNTA),
    ]
    token_turnstile: str | None = None


class NormaDoAcervoSaida(BaseModel):
    urn: str
    tipo: str
    nome_oficial: str
    apelido: str
    consultada_em: date
    link: str


def criar_app(
    configuracao: Configuracao | None = None,
    carregar_vetorizador: Callable[[], Vetorizador] | None = None,
    relogio: Callable[[], datetime] = relogio_padrao,
    transporte_turnstile: httpx2.AsyncBaseTransport | None = None,
) -> FastAPI:
    configuracao = configuracao or Configuracao()
    diretorio_modelo = configuracao.diretorio_modelo
    carregamento = CarregamentoDoModelo(
        carregar_vetorizador or (lambda: Embedder(diretorio_modelo))
    )
    limitador = Limitador(
        configuracao.segredo_limites,
        configuracao.limite_por_minuto,
        configuracao.limite_por_dia,
        configuracao.teto_diario_global,
        relogio,
    )
    turnstile = (
        VerificadorTurnstile(configuracao.turnstile_segredo, transporte_turnstile)
        if configuracao.turnstile_ativo
        else None
    )

    def ip_do_cliente(request: Request) -> str:
        # O nginx sobrescreve este cabeçalho com o endereço que se conectou a ele: o cliente
        # não consegue forjá-lo para fugir do limite.
        ip = request.headers.get(configuracao.cabecalho_ip_cliente)
        return ip or (request.client.host if request.client else "desconhecido")

    @asynccontextmanager
    async def ciclo_de_vida(app: FastAPI) -> AsyncIterator[None]:
        carregamento.iniciar()
        # Cada conexão do pool já sai com o adaptador do pgvector: vetores numpy viram `vector`.
        async with AsyncConnectionPool(
            configuracao.database_url, open=False, configure=register_vector_async
        ) as pool:
            app.state.pool = pool
            yield

    app = FastAPI(title="ArtigoCerto", lifespan=ciclo_de_vida)
    app.state.carregamento = carregamento

    @app.get("/saude")
    async def saude() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/pronto")
    async def pronto() -> JSONResponse:
        if carregamento.pronto:
            return JSONResponse({"status": "pronto"})
        if carregamento.erro:
            # O motivo (com caminhos internos) fica no log, não na resposta pública.
            return JSONResponse({"status": "erro"}, status_code=503)
        return JSONResponse({"status": "carregando"}, status_code=503)

    @app.post("/perguntas", response_model=Recusa)
    async def perguntar(pedido: PedidoPergunta, request: Request) -> Recusa | JSONResponse:
        if turnstile is not None and not await turnstile.verificar(pedido.token_turnstile):
            return JSONResponse(
                {
                    "motivo": "verificacao",
                    "mensagem": "Não conseguimos confirmar que você não é um robô. "
                    "Recarregue a página e tente de novo.",
                },
                status_code=403,
            )
        pool: AsyncConnectionPool = request.app.state.pool
        async with pool.connection() as conexao:
            bloqueio = await limitador.registrar(conexao, ip_do_cliente(request))
        if bloqueio is not None:
            return JSONResponse(
                {"motivo": bloqueio.motivo.value, "mensagem": bloqueio.mensagem},
                status_code=429,
                headers={"Retry-After": str(bloqueio.tentar_de_novo_em_segundos)},
            )
        return Recusa()

    @app.get("/normas")
    async def normas(request: Request) -> list[NormaDoAcervoSaida]:
        pool: AsyncConnectionPool = request.app.state.pool
        async with pool.connection() as conexao:
            acervo = await listar_acervo(conexao)
        return [
            NormaDoAcervoSaida(
                urn=n.urn,
                tipo=n.tipo,
                nome_oficial=n.nome_oficial,
                apelido=n.apelido,
                consultada_em=n.consultada_em,
                link=n.link,
            )
            for n in acervo
        ]

    return app
