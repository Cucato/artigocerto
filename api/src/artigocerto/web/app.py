from typing import Annotated

from fastapi import FastAPI
from pydantic import BaseModel, StringConstraints

from artigocerto.config import Configuracao
from artigocerto.resposta.recusa import Recusa


class PedidoPergunta(BaseModel):
    pergunta: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


def criar_app(configuracao: Configuracao | None = None) -> FastAPI:
    configuracao = configuracao or Configuracao()
    app = FastAPI(title="ArtigoCerto")

    @app.get("/saude")
    async def saude() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/perguntas")
    async def perguntar(pedido: PedidoPergunta) -> Recusa:
        return Recusa()

    return app
