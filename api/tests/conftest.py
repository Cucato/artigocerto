import asyncio
import os
import sys
from collections.abc import Iterator
from pathlib import Path
from urllib.parse import urlsplit

import psycopg
import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from psycopg import sql

from artigocerto.busca.embedding import Embedder, ModeloAusente
from artigocerto.busca.indexacao import indexar
from artigocerto.config import Configuracao
from artigocerto.resposta.llm import LLMRoteirizado
from artigocerto.web.app import criar_app
from tests.apoio import (
    VetorizadorFalso,
    ativar_indexacao_vazia,
    carregar,
    ingerir_sem_rede,
    preparar_dados,
)

if sys.platform == "win32":
    # psycopg assíncrono não funciona com o ProactorEventLoop padrão do Windows.
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# Mesmo servidor da configuração, num banco separado que os testes recriam a cada sessão.
URL_TESTE = os.environ.get(
    "TEST_DATABASE_URL",
    urlsplit(Configuracao().database_url)._replace(path="/artigocerto_teste").geturl(),
)
RAIZ_API = Path(__file__).resolve().parents[1]


def _recriar_banco(url: str) -> None:
    info = psycopg.conninfo.conninfo_to_dict(url)
    nome = str(info["dbname"])
    with psycopg.connect(
        psycopg.conninfo.make_conninfo(url, dbname="postgres"), autocommit=True
    ) as conexao:
        conexao.execute(
            sql.SQL("DROP DATABASE IF EXISTS {} WITH (FORCE)").format(sql.Identifier(nome))
        )
        conexao.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(nome)))


@pytest.fixture(autouse=True)
def sem_chaves_de_api(monkeypatch: pytest.MonkeyPatch) -> None:
    """Os testes nunca leem as chaves reais do `.env` da raiz (#114): o ambiente vale por cima."""
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setenv("OPENROUTER_API_KEY", "")


@pytest.fixture(scope="session")
def url_banco() -> str:
    _recriar_banco(URL_TESTE)
    alembic = Config(str(RAIZ_API / "alembic.ini"))
    alembic.set_main_option("script_location", str(RAIZ_API / "migrations"))
    alembic.attributes["database_url"] = URL_TESTE
    command.upgrade(alembic, "head")
    return URL_TESTE


@pytest.fixture
def cliente(url_banco: str) -> Iterator[TestClient]:
    # Contadores zerados: os limites contra abuso não podem vazar de um teste para outro.
    with psycopg.connect(url_banco, autocommit=True) as conexao:
        conexao.execute("DELETE FROM contador")
    ativar_indexacao_vazia(url_banco)
    app = criar_app(
        Configuracao(database_url=url_banco),
        carregar_vetorizador=VetorizadorFalso,
        llm=LLMRoteirizado([]),
    )
    with TestClient(app) as cliente:
        assert app.state.carregamento.aguardar(5)
        yield cliente


@pytest.fixture
def banco_com_acervo(url_banco: str, tmp_path: Path) -> str:
    dados = preparar_dados(tmp_path)
    ingerir_sem_rede(dados)
    with psycopg.connect(url_banco) as conexao:
        carregar(conexao, dados)
    return url_banco


@pytest.fixture(scope="module")
def indexacao_real(
    url_banco: str, embedder: Embedder, tmp_path_factory: pytest.TempPathFactory
) -> int:
    """Acervo das fixtures indexado com o EmbeddingGemma real; por módulo, porque
    `banco_com_acervo` recarrega o Acervo no mesmo banco."""
    dados = preparar_dados(tmp_path_factory.mktemp("dados"))
    ingerir_sem_rede(dados)
    with psycopg.connect(url_banco, autocommit=True) as conexao:
        carregar(conexao, dados)
        return indexar(conexao, embedder).indexacao_id


@pytest.fixture(scope="session")
def embedder() -> Embedder:
    """O EmbeddingGemma real. Sem o modelo baixado, pula; com EXIGIR_MODELO=1 (CI), falha."""
    try:
        return Embedder(Configuracao().diretorio_modelo)
    except ModeloAusente:
        if os.environ.get("EXIGIR_MODELO") == "1":
            raise
        pytest.skip("modelo de embedding não baixado")
