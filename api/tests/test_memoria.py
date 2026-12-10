"""Teto de memória da API: abaixo de 512 MB durante uma Pergunta (história 69 da spec, #19).

A demo grátis da fase 5 roda num container de 512 MB. A API sobe num processo próprio, como no
Compose: o pico de memória do processo do pytest misturaria o que os outros testes carregaram.
O LLM é o roteiro do teste de ponta a ponta (o Ollama roda em outro processo, fora da conta);
embedding, busca e montagem do prompt são os de verdade.
"""

import os
import socket
import subprocess
import sys
import time
from collections.abc import Iterator
from pathlib import Path

import httpx2
import psycopg
import pytest

from artigocerto.busca.embedding import Embedder
from artigocerto.busca.indexacao import indexar
from artigocerto.config import RAIZ_REPOSITORIO
from artigocerto.normas.carga import carregar_acervo
from tests.apoio import ingerir_sem_rede, preparar_dados

TETO_MB = 512
ROTEIRO = RAIZ_REPOSITORIO / "web" / "e2e" / "roteiro-llm.json"


class AcimaDoTeto(Exception):
    """Só esta falha é a esperada da #50; a API não subir ou não responder continua quebrando."""


pytestmark = pytest.mark.skipif(
    sys.platform != "linux", reason="o pico de memória vem de /proc/<pid>/status (VmHWM)"
)


@pytest.fixture(scope="module")
def indexacao_id(
    url_banco: str, embedder: Embedder, tmp_path_factory: pytest.TempPathFactory
) -> int:
    dados = preparar_dados(tmp_path_factory.mktemp("dados"))
    ingerir_sem_rede(dados)
    with psycopg.connect(url_banco, autocommit=True) as conexao:
        carregar_acervo(conexao, dados / "snapshot")
        return indexar(conexao, embedder).indexacao_id


def porta_livre() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


@pytest.fixture
def api(url_banco: str, indexacao_id: int, tmp_path: Path) -> Iterator[tuple[int, str]]:
    """A API num processo uvicorn próprio; devolve o pid e a URL base."""
    # Outros módulos de teste ativam as próprias Indexações no mesmo banco.
    with psycopg.connect(url_banco, autocommit=True) as conexao:
        conexao.execute("UPDATE indexacao SET ativa = false WHERE ativa")
        conexao.execute("UPDATE indexacao SET ativa = true WHERE id = %s", (indexacao_id,))
        conexao.execute("DELETE FROM contador")
    porta = porta_livre()
    ambiente = {
        **os.environ,
        "DATABASE_URL": url_banco,
        "LLM_ROTEIRO": str(ROTEIRO),
        "SEGREDO_LIMITES": "memoria",
    }
    comando = [sys.executable, "-m", "uvicorn", "--factory", "artigocerto.web.app:criar_app"]
    log = (tmp_path / "api.log").open("w")
    processo = subprocess.Popen(
        [*comando, "--host", "127.0.0.1", "--port", str(porta)],
        env=ambiente,
        stdout=log,
        stderr=subprocess.STDOUT,
    )
    url = f"http://127.0.0.1:{porta}"
    try:
        esperar_pronto(url, processo, tmp_path / "api.log")
        yield processo.pid, url
    finally:
        processo.terminate()
        processo.wait(10)
        log.close()


def esperar_pronto(url: str, processo: subprocess.Popen[bytes], log: Path) -> None:
    limite = time.monotonic() + 120
    while time.monotonic() < limite:
        if processo.poll() is not None:
            pytest.fail(f"a API saiu antes de ficar pronta:\n{log.read_text()}")
        try:
            if httpx2.get(f"{url}/pronto", timeout=2).status_code == 200:
                return
        except httpx2.TransportError:
            pass
        time.sleep(0.5)
    pytest.fail(f"a API não ficou pronta em 120 s:\n{log.read_text()}")


def pico_de_memoria_mb(pid: int) -> float:
    """VmHWM: o maior RSS que o processo já teve, carga do modelo incluída."""
    for linha in Path(f"/proc/{pid}/status").read_text().splitlines():
        if linha.startswith("VmHWM:"):
            return int(linha.split()[1]) / 1024
    raise AssertionError("VmHWM ausente em /proc/<pid>/status")


@pytest.mark.xfail(
    raises=AcimaDoTeto,
    strict=True,
    reason=(
        "#50: a tabela de embeddings vira float32 inteira a cada Pergunta (1.591 MB em "
        "2026-12-10). Estrito: quando ficar abaixo do teto, o teste falha e a marcação sai."
    ),
)
def test_api_fica_abaixo_de_512_mb_durante_uma_pergunta(api: tuple[int, str]) -> None:
    pid, url = api

    retorno = httpx2.post(
        f"{url}/perguntas",
        json={"pergunta": "Comprei pela internet e me arrependi, posso devolver?"},
        timeout=60,
    )

    assert retorno.status_code == 200, retorno.text
    assert retorno.json()["tipo"] == "resposta"
    pico = pico_de_memoria_mb(pid)
    print(f"pico de memória da API: {pico:.0f} MB")
    if pico >= TETO_MB:
        raise AcimaDoTeto(f"a API chegou a {pico:.0f} MB, acima do teto de {TETO_MB} MB")
