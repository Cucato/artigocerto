import json
from typing import Any

import httpx2
import pytest

from artigocerto.config import Configuracao
from artigocerto.resposta.llm import (
    ESQUEMA_RESPOSTA,
    LLMRoteirizado,
    Mensagem,
    OllamaLLM,
    RespostaInvalidaDoLLM,
    criar_llm,
)

pytestmark = pytest.mark.anyio


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


MENSAGENS = [
    Mensagem("system", "Responda só com base no contexto."),
    Mensagem("user", "<pergunta>comprei pela internet e me arrependi</pergunta>"),
]
SAIDA = {
    "encontrou": True,
    "resposta": "Você pode desistir em até 7 dias [1].",
    "citacoes": [{"marcador": 1, "dispositivos": ["cdc:art49_cpt"]}],
}


def ollama_falso(conteudo: str, pedidos: list[dict[str, Any]]) -> OllamaLLM:
    """Ollama configurado pelo ambiente, com o HTTP simulado."""

    def responder(pedido: httpx2.Request) -> httpx2.Response:
        pedidos.append(json.loads(pedido.content))
        return httpx2.Response(200, json={"message": {"role": "assistant", "content": conteudo}})

    return criar_llm(Configuracao(), httpx2.MockTransport(responder))


async def test_pedido_ao_ollama_leva_num_ctx_e_o_esquema() -> None:
    pedidos: list[dict[str, Any]] = []
    llm = ollama_falso(json.dumps(SAIDA), pedidos)

    saida = await llm.gerar_json(MENSAGENS, ESQUEMA_RESPOSTA)

    assert saida == SAIDA
    pedido = pedidos[0]
    assert pedido["model"] == "qwen3:8b"
    assert pedido["options"]["num_ctx"] == 8192
    assert pedido["format"] == ESQUEMA_RESPOSTA
    assert pedido["think"] is False
    assert pedido["stream"] is False
    assert pedido["messages"] == [
        {"role": "system", "content": "Responda só com base no contexto."},
        {"role": "user", "content": "<pergunta>comprei pela internet e me arrependi</pergunta>"},
    ]


async def test_saida_que_nao_e_json_vira_erro_explicito() -> None:
    llm = ollama_falso("Claro! Segundo o CDC...", [])

    with pytest.raises(RespostaInvalidaDoLLM):
        await llm.gerar_json(MENSAGENS, ESQUEMA_RESPOSTA)


async def test_modelo_e_num_ctx_vem_do_ambiente(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MODELO_LLM", "llama3.1:8b")
    monkeypatch.setenv("NUM_CTX_LLM", "16384")
    pedidos: list[dict[str, Any]] = []

    await ollama_falso(json.dumps(SAIDA), pedidos).gerar_json(MENSAGENS, ESQUEMA_RESPOSTA)

    assert pedidos[0]["model"] == "llama3.1:8b"
    assert pedidos[0]["options"]["num_ctx"] == 16384


async def test_llm_roteirizado_devolve_o_roteiro_e_registra_os_pedidos() -> None:
    llm = LLMRoteirizado(roteiro=[SAIDA, {"encontrou": False, "resposta": "", "citacoes": []}])

    primeira = await llm.gerar_json(MENSAGENS, ESQUEMA_RESPOSTA)
    segunda = await llm.gerar_json(MENSAGENS, ESQUEMA_RESPOSTA)
    terceira = await llm.gerar_json(MENSAGENS, ESQUEMA_RESPOSTA)

    assert primeira == SAIDA
    assert segunda["encontrou"] is False
    assert terceira == segunda
    assert len(llm.pedidos) == 3
    assert llm.pedidos[0].mensagens == MENSAGENS
    assert llm.pedidos[0].esquema == ESQUEMA_RESPOSTA
