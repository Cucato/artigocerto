from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import date
from typing import Annotated

from fastapi import FastAPI, Request
from psycopg_pool import AsyncConnectionPool
from pydantic import BaseModel, StringConstraints

from artigocerto.config import Configuracao
from artigocerto.normas.consultas import listar_acervo
from artigocerto.resposta.recusa import Recusa


class PedidoPergunta(BaseModel):
    pergunta: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class NormaDoAcervoSaida(BaseModel):
    urn: str
    tipo: str
    nome_oficial: str
    apelido: str
    consultada_em: date
    link: str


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
