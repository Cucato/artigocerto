from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import FastAPI
from psycopg_pool import AsyncConnectionPool
from pydantic import BaseModel, StringConstraints

from artigocerto.config import Configuracao
from artigocerto.resposta.recusa import Recusa


class PedidoPergunta(BaseModel):
    pergunta: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


def criar_app(configuracao: Configuracao | None = None) -> FastAPI:
    configuracao = configuracao or Configuracao()

    @asynccontextmanager
    async def ciclo_de_vida(app: FastAPI) -> AsyncIterator[None]:
        async with AsyncConnectionPool(configuracao.database_url, open=False) as pool:
            app.state.pool = pool
            yield

    app = FastAPI(title="ArtigoCerto", lifespan=ciclo_de_vida)

    @app.get("/saude")
    async def saude() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/perguntas")
    async def perguntar(pedido: PedidoPergunta) -> Recusa:
        return Recusa()

    return app
