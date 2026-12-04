import psycopg
from fastapi.testclient import TestClient


def test_pergunta_recebe_recusa_com_link_para_o_acervo(cliente: TestClient) -> None:
    retorno = cliente.post(
        "/perguntas", json={"pergunta": "comprei pela internet e me arrependi, o que faço?"}
    )

    assert retorno.status_code == 200
    corpo = retorno.json()
    assert corpo["tipo"] == "recusa"
    assert corpo["mensagem"].startswith("Não encontrei base nas normas que o ArtigoCerto conhece")
    assert "estaduais ou municipais" in corpo["mensagem"]
    assert corpo["link_acervo"] == "/acervo"


def test_pergunta_vazia_e_rejeitada(cliente: TestClient) -> None:
    retorno = cliente.post("/perguntas", json={"pergunta": "   "})

    assert retorno.status_code == 422


def test_saude_responde(cliente: TestClient) -> None:
    retorno = cliente.get("/saude")

    assert retorno.status_code == 200
    assert retorno.json() == {"status": "ok"}


def test_migracoes_habilitam_pgvector(url_banco: str) -> None:
    with psycopg.connect(url_banco) as conexao:
        linha = conexao.execute(
            "SELECT extversion FROM pg_extension WHERE extname = 'vector'"
        ).fetchone()

    assert linha is not None
    versao = tuple(int(parte) for parte in linha[0].split(".")[:2])
    assert versao >= (0, 8)
