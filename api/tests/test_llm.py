import json
from pathlib import Path
from typing import Any

import httpx2
import pytest

from artigocerto.config import Configuracao
from artigocerto.resposta.llm import (
    ESQUEMA_SAIDA_LLM,
    LLMRoteirizado,
    Mensagem,
    OllamaLLM,
    SaidaInvalidaDoLLM,
    criar_llm,
    ler_roteiro,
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


def ollama_falso(
    conteudo: str, pedidos: list[dict[str, Any]], esperas: list[float] | None = None
) -> OllamaLLM:
    """Ollama configurado pelo ambiente, com o HTTP simulado; `esperas` guarda o tempo limite
    de leitura de cada pedido."""

    def responder(pedido: httpx2.Request) -> httpx2.Response:
        pedidos.append(json.loads(pedido.content))
        if esperas is not None:
            esperas.append(pedido.extensions["timeout"]["read"])
        return httpx2.Response(200, json={"message": {"role": "assistant", "content": conteudo}})

    return criar_llm(Configuracao(), httpx2.MockTransport(responder))


async def test_pedido_ao_ollama_leva_num_ctx_e_o_esquema() -> None:
    pedidos: list[dict[str, Any]] = []
    llm = ollama_falso(json.dumps(SAIDA), pedidos)

    saida = await llm.gerar_json(MENSAGENS, ESQUEMA_SAIDA_LLM)

    assert saida == SAIDA
    pedido = pedidos[0]
    assert pedido["model"] == "qwen3:8b-q4_K_M"
    assert pedido["options"]["num_ctx"] == 8192
    assert pedido["format"] == ESQUEMA_SAIDA_LLM
    assert pedido["think"] is False
    assert pedido["stream"] is False
    assert pedido["messages"] == [
        {"role": "system", "content": "Responda só com base no contexto."},
        {"role": "user", "content": "<pergunta>comprei pela internet e me arrependi</pergunta>"},
    ]


async def test_saida_que_nao_e_json_vira_erro_explicito() -> None:
    llm = ollama_falso("Claro! Segundo o CDC...", [])

    with pytest.raises(SaidaInvalidaDoLLM):
        await llm.gerar_json(MENSAGENS, ESQUEMA_SAIDA_LLM)


async def test_modelo_num_ctx_e_raciocinio_vem_do_ambiente(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("MODELO_LLM", "llama3.1:8b")
    monkeypatch.setenv("NUM_CTX_LLM", "16384")
    monkeypatch.setenv("PENSAR_LLM", "true")
    pedidos: list[dict[str, Any]] = []

    await ollama_falso(json.dumps(SAIDA), pedidos).gerar_json(MENSAGENS, ESQUEMA_SAIDA_LLM)

    assert pedidos[0]["model"] == "llama3.1:8b"
    assert pedidos[0]["options"]["num_ctx"] == 16384
    assert pedidos[0]["think"] is True


@pytest.mark.parametrize(("ambiente", "espera"), [(None, 180.0), ("900", 900.0)])
async def test_tempo_limite_do_llm_vem_do_ambiente(
    monkeypatch: pytest.MonkeyPatch, ambiente: str | None, espera: float
) -> None:
    if ambiente is None:
        monkeypatch.delenv("TEMPO_LIMITE_LLM", raising=False)
    else:
        monkeypatch.setenv("TEMPO_LIMITE_LLM", ambiente)
    esperas: list[float] = []

    await ollama_falso(json.dumps(SAIDA), [], esperas).gerar_json(MENSAGENS, ESQUEMA_SAIDA_LLM)

    assert esperas == [espera]


async def test_llm_roteirizado_devolve_o_roteiro_e_registra_os_pedidos() -> None:
    llm = LLMRoteirizado(roteiro=[SAIDA, {"encontrou": False, "resposta": "", "citacoes": []}])

    primeira = await llm.gerar_json(MENSAGENS, ESQUEMA_SAIDA_LLM)
    segunda = await llm.gerar_json(MENSAGENS, ESQUEMA_SAIDA_LLM)
    terceira = await llm.gerar_json(MENSAGENS, ESQUEMA_SAIDA_LLM)

    assert primeira == SAIDA
    assert segunda["encontrou"] is False
    assert terceira == segunda
    assert len(llm.pedidos) == 3
    assert llm.pedidos[0].mensagens == MENSAGENS
    assert llm.pedidos[0].esquema == ESQUEMA_SAIDA_LLM


async def test_alterar_a_saida_nao_muda_o_roteiro() -> None:
    llm = LLMRoteirizado(roteiro=[SAIDA])

    primeira = await llm.gerar_json(MENSAGENS, ESQUEMA_SAIDA_LLM)
    primeira["citacoes"].clear()
    segunda = await llm.gerar_json(MENSAGENS, ESQUEMA_SAIDA_LLM)

    assert segunda == SAIDA


RECUSA_DO_LLM = {"encontrou": False, "resposta": "", "citacoes": []}


def mensagens_com(pergunta: str, contexto: str = "<contexto>\n</contexto>") -> list[Mensagem]:
    return [
        Mensagem("system", "Responda só com base no contexto."),
        Mensagem("user", f"{contexto}\n\n<pergunta>\n{pergunta}\n</pergunta>"),
    ]


def gravar_roteiro(destino: Path, regras: list[dict[str, Any]]) -> Path:
    caminho = destino / "roteiro.json"
    caminho.write_text(json.dumps(regras), encoding="utf-8")
    return caminho


async def test_roteiro_em_arquivo_escolhe_a_saida_pela_pergunta(tmp_path: Path) -> None:
    llm = ler_roteiro(
        gravar_roteiro(
            tmp_path,
            [
                {"pergunta_contem": "me arrependi", "saida": SAIDA},
                {"pergunta_contem": "", "saida": RECUSA_DO_LLM},
            ],
        )
    )

    arrependimento = await llm.gerar_json(
        mensagens_com("Comprei e ME ARREPENDI, posso devolver?"), ESQUEMA_SAIDA_LLM
    )
    outra = await llm.gerar_json(mensagens_com("Qual o prazo do aviso prévio?"), ESQUEMA_SAIDA_LLM)

    assert arrependimento == SAIDA
    assert outra == RECUSA_DO_LLM


async def test_roteiro_olha_so_a_pergunta_e_nao_o_contexto(tmp_path: Path) -> None:
    llm = ler_roteiro(
        gravar_roteiro(
            tmp_path,
            [
                {"pergunta_contem": "arrependimento", "saida": SAIDA},
                {"pergunta_contem": "", "saida": RECUSA_DO_LLM},
            ],
        )
    )
    contexto = '<contexto>\n<d id="cdc:art49_par1u">o direito de arrependimento</d>\n</contexto>'

    saida = await llm.gerar_json(mensagens_com("posso devolver?", contexto), ESQUEMA_SAIDA_LLM)

    assert saida == RECUSA_DO_LLM


async def test_pergunta_sem_regra_no_roteiro_e_saida_invalida(tmp_path: Path) -> None:
    llm = ler_roteiro(gravar_roteiro(tmp_path, [{"pergunta_contem": "aluguel", "saida": SAIDA}]))

    with pytest.raises(SaidaInvalidaDoLLM):
        await llm.gerar_json(mensagens_com("posso devolver?"), ESQUEMA_SAIDA_LLM)


async def test_roteiro_nao_casa_com_a_tag_que_fecha_a_pergunta(tmp_path: Path) -> None:
    llm = ler_roteiro(
        gravar_roteiro(
            tmp_path,
            [
                {"pergunta_contem": "</pergunta>", "saida": SAIDA},
                {"pergunta_contem": "", "saida": RECUSA_DO_LLM},
            ],
        )
    )

    saida = await llm.gerar_json(mensagens_com("posso devolver?"), ESQUEMA_SAIDA_LLM)

    assert saida == RECUSA_DO_LLM
