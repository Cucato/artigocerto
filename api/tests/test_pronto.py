"""`/pronto` só responde 200 depois que o modelo de embedding carrega; `/saude` não espera."""

import threading
from collections.abc import Callable

import numpy as np
from fastapi.testclient import TestClient

from artigocerto.busca.embedding import Vetorizador
from artigocerto.config import Configuracao
from artigocerto.web.app import criar_app
from tests.apoio import VetorizadorFalso


def carga_controlada() -> tuple[Callable[[], Vetorizador], threading.Event]:
    liberar = threading.Event()

    def carregar() -> Vetorizador:
        liberar.wait(5)
        return VetorizadorFalso()

    return carregar, liberar


def test_pronto_espera_o_modelo_e_saude_nao(url_banco: str) -> None:
    carregar, liberar = carga_controlada()
    app = criar_app(Configuracao(database_url=url_banco), carregar_vetorizador=carregar)

    with TestClient(app) as cliente:
        assert cliente.get("/saude").status_code == 200
        antes = cliente.get("/pronto")
        liberar.set()
        assert app.state.carregamento.aguardar(5)
        depois = cliente.get("/pronto")

    assert (antes.status_code, antes.json()) == (503, {"status": "carregando"})
    assert (depois.status_code, depois.json()) == (200, {"status": "pronto"})


def test_pronto_mostra_o_erro_quando_o_modelo_nao_carrega(url_banco: str) -> None:
    def falhar() -> Vetorizador:
        raise RuntimeError("modelo de embedding não encontrado")

    app = criar_app(Configuracao(database_url=url_banco), carregar_vetorizador=falhar)

    with TestClient(app) as cliente:
        assert app.state.carregamento.aguardar(5)
        retorno = cliente.get("/pronto")

    assert retorno.status_code == 503
    assert retorno.json() == {"status": "erro"}


def test_conexoes_do_pool_aceitam_vetores_numpy(cliente: TestClient) -> None:
    async def dimensoes() -> int:
        pool = cliente.app.state.pool  # type: ignore[attr-defined]
        async with pool.connection() as conexao:
            cursor = await conexao.execute(
                "SELECT vector_dims(%s)", (np.array([0.1, 0.2, 0.3], dtype=np.float32),)
            )
            linha = await cursor.fetchone()
            return int(linha[0])

    assert cliente.portal.call(dimensoes) == 3  # type: ignore[union-attr]
