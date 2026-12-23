"""LLM por API (#114): o pedido, o espaçamento, as novas tentativas e a leitura da resposta.

O HTTP é simulado: os testes não usam rede nem chave. Conceito em docs/conceitos/llm-por-api.md.
"""

import dataclasses
import json
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

import httpx2
import pytest

from artigocerto import config
from artigocerto.config import Configuracao
from artigocerto.resposta.llm import (
    ESQUEMA_SAIDA_LLM,
    ChaveRecusada,
    CotaEsgotada,
    Mensagem,
    PedidoRecusado,
    ProvedorIndisponivel,
    SaidaInvalidaDoLLM,
)
from artigocerto.resposta.llm_por_api import (
    CATALOGO_LLM,
    LLMPorAPI,
    ModeloDeLLM,
    Provedor,
    criar_llm_por_api,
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
FLASH_LITE = CATALOGO_LLM["gemini-3.5-flash-lite"]
NEMOTRON = CATALOGO_LLM["nemotron-3-ultra"]
CHAVE = "chave-secreta-de-teste"


def resposta_ok(
    conteudo: str | None = None, finish_reason: str = "stop", **extra: Any
) -> httpx2.Response:
    corpo = {
        "model": "gemini-3.5-flash-lite-001",
        "choices": [
            {
                "message": {"role": "assistant", "content": json.dumps(SAIDA)}
                if conteudo is None
                else {"role": "assistant", "content": conteudo},
                "finish_reason": finish_reason,
            }
        ],
        "usage": {
            "prompt_tokens": 4000,
            "completion_tokens": 300,
            "completion_tokens_details": {"reasoning_tokens": 20},
        },
        **extra,
    }
    return httpx2.Response(200, json=corpo)


class ProvedorFalso:
    """Devolve as respostas em ordem e guarda cada pedido; depois da última, repete a última."""

    def __init__(self, *respostas: httpx2.Response | Exception) -> None:
        self.respostas = list(respostas)
        self.pedidos: list[httpx2.Request] = []

    def __call__(self, pedido: httpx2.Request) -> httpx2.Response:
        self.pedidos.append(pedido)
        resposta = self.respostas[min(len(self.pedidos), len(self.respostas)) - 1]
        if isinstance(resposta, Exception):
            raise resposta
        return resposta

    @property
    def corpos(self) -> list[dict[str, Any]]:
        return [json.loads(p.content) for p in self.pedidos]


class Relogio:
    """Relógio falso: o tempo só anda quando o cliente dorme."""

    def __init__(self) -> None:
        self.agora = 1000.0
        self.esperas: list[float] = []

    def __call__(self) -> float:
        return self.agora

    async def dormir(self, segundos: float) -> None:
        self.esperas.append(segundos)
        self.agora += segundos


def cliente(
    provedor: Callable[[httpx2.Request], httpx2.Response],
    modelo: ModeloDeLLM = FLASH_LITE,
    relogio: Relogio | None = None,
) -> LLMPorAPI:
    relogio = relogio or Relogio()
    return LLMPorAPI(
        modelo,
        CHAVE,
        tempo_limite=30,
        transporte=httpx2.MockTransport(provedor),
        dormir=relogio.dormir,
        relogio=relogio,
    )


async def test_pedido_leva_o_esquema_a_temperatura_e_o_raciocinio_do_catalogo() -> None:
    provedor = ProvedorFalso(resposta_ok())

    saida = await cliente(provedor).gerar_json(MENSAGENS, ESQUEMA_SAIDA_LLM)

    assert saida == SAIDA
    (pedido,) = provedor.pedidos
    assert str(pedido.url) == (
        "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
    )
    assert pedido.headers["authorization"] == f"Bearer {CHAVE}"
    (corpo,) = provedor.corpos
    assert corpo["model"] == "gemini-3.5-flash-lite"
    assert corpo["temperature"] == 0
    assert corpo["reasoning_effort"] == "minimal"
    assert corpo["response_format"] == {
        "type": "json_schema",
        "json_schema": {"name": "saida", "strict": True, "schema": ESQUEMA_SAIDA_LLM},
    }
    # Com o esquema no pedido, o prompt vai como veio.
    assert corpo["messages"] == [
        {"role": "system", "content": "Responda só com base no contexto."},
        {"role": "user", "content": "<pergunta>comprei pela internet e me arrependi</pergunta>"},
    ]


async def test_uso_grava_tokens_custo_de_tabela_modelo_e_tentativas() -> None:
    llm = cliente(ProvedorFalso(resposta_ok()))

    await llm.gerar_json(MENSAGENS, ESQUEMA_SAIDA_LLM)

    uso = llm.ultimo_uso
    assert uso is not None
    assert (uso.tokens_entrada, uso.tokens_saida, uso.tokens_raciocinio) == (4000, 300, 20)
    assert uso.modelo == "gemini-3.5-flash-lite-001"
    assert uso.tentativas == 1
    # 4000 tokens a 0,30 mais 300 a 2,50, por milhão de tokens.
    assert uso.custo_de_tabela_usd == pytest.approx(0.00195)
    assert uso.quando is not None
    assert uso.segundos is not None


async def test_sem_esquema_no_pedido_o_esquema_vai_no_fim_do_prompt_de_sistema() -> None:
    cercado = "```json\n" + json.dumps(SAIDA) + "\n```"
    provedor = ProvedorFalso(resposta_ok(cercado))

    saida = await cliente(provedor, NEMOTRON).gerar_json(MENSAGENS, ESQUEMA_SAIDA_LLM)

    # O bloco de código em volta do JSON sai antes de ler (seção 4).
    assert saida == SAIDA
    (corpo,) = provedor.corpos
    assert "response_format" not in corpo
    assert corpo["reasoning"] == {"enabled": False}
    sistema, usuario = corpo["messages"]
    assert sistema["content"].startswith("Responda só com base no contexto.\n\nResponda só com")
    assert json.dumps(ESQUEMA_SAIDA_LLM, ensure_ascii=False) in sistema["content"]
    assert usuario == {
        "role": "user",
        "content": "<pergunta>comprei pela internet e me arrependi</pergunta>",
    }


async def test_chamadas_seguidas_esperam_o_limite_por_minuto() -> None:
    relogio = Relogio()
    llm = cliente(ProvedorFalso(resposta_ok()), relogio=relogio)

    await llm.gerar_json(MENSAGENS, ESQUEMA_SAIDA_LLM)
    await llm.gerar_json(MENSAGENS, ESQUEMA_SAIDA_LLM)
    relogio.agora += 10
    await llm.gerar_json(MENSAGENS, ESQUEMA_SAIDA_LLM)

    # 15 por minuto: 4 s entre o início de uma e o da seguinte; depois de 10 s, nenhuma espera.
    assert relogio.esperas == [pytest.approx(4.0)]


async def test_sobrecarga_espera_o_retry_after_e_tenta_de_novo() -> None:
    sobrecarga = httpx2.Response(
        429,
        headers={"Retry-After": "5"},
        json={"error": {"message": "z-ai/glm-5.3:free is temporarily rate-limited upstream"}},
    )
    provedor = ProvedorFalso(sobrecarga, resposta_ok())
    relogio = Relogio()
    llm = cliente(provedor, relogio=relogio)

    assert await llm.gerar_json(MENSAGENS, ESQUEMA_SAIDA_LLM) == SAIDA

    assert len(provedor.pedidos) == 2
    assert relogio.esperas == [5.0]
    assert llm.ultimo_uso is not None
    assert llm.ultimo_uso.tentativas == 2


async def test_sobrecarga_que_nao_passa_interrompe_depois_de_cinco_novas_tentativas() -> None:
    provedor = ProvedorFalso(httpx2.Response(503, text="Service Unavailable"))
    relogio = Relogio()

    with pytest.raises(ProvedorIndisponivel, match="6 tentativas"):
        await cliente(provedor, relogio=relogio).gerar_json(MENSAGENS, ESQUEMA_SAIDA_LLM)

    assert len(provedor.pedidos) == 6
    # Sem Retry-After, 2, 4, 8, 16 e 32 s. Depois da primeira espera, de 2 s, ainda faltam 2 s
    # dos 4 s entre chamadas do Flash-Lite; nas seguintes, o espaçamento já passou.
    assert relogio.esperas == [2.0, 2.0, 4.0, 8.0, 16.0, 32.0]


async def test_erro_de_rede_tambem_e_sobrecarga() -> None:
    provedor = ProvedorFalso(httpx2.ReadTimeout("demorou"), resposta_ok())

    assert await cliente(provedor).gerar_json(MENSAGENS, ESQUEMA_SAIDA_LLM) == SAIDA
    assert len(provedor.pedidos) == 2


@pytest.mark.parametrize(
    "erro",
    [
        # O OpenRouter às vezes devolve 200 com o erro do provedor no corpo.
        {"error": {"code": 502, "message": "upstream error"}},
        # No estilo da OpenAI, o código vem em texto.
        {"error": {"code": "server_error", "message": "upstream error"}},
        # O provedor caiu no meio da geração: infraestrutura, e não falha do modelo.
        {"choices": [{"message": {"content": ""}, "finish_reason": "error"}]},
    ],
    ids=["codigo-numero", "codigo-texto", "finish-reason-error"],
)
async def test_erro_do_provedor_dentro_de_um_200_tambem_tenta_de_novo(
    erro: dict[str, Any],
) -> None:
    provedor = ProvedorFalso(httpx2.Response(200, json=erro), resposta_ok())

    assert await cliente(provedor, NEMOTRON).gerar_json(MENSAGENS, ESQUEMA_SAIDA_LLM) == SAIDA
    assert len(provedor.pedidos) == 2


@pytest.mark.parametrize(
    "corpo",
    [
        # O Gemini, como respondeu em 22/12/2026: a mensagem longa vem antes, e o quotaId que diz
        # que o limite é o do dia só aparece depois dos 300 caracteres que vão para a mensagem.
        [
            {
                "error": {
                    "code": 429,
                    "message": "You exceeded your current quota, please check your plan and"
                    " billing details. For more information on this error, head to:"
                    " https://aistudio.google.com/docs/rate-limits. To monitor your current"
                    " usage, head to: https://aistudio.google.com/rate-limit.",
                    "status": "RESOURCE_EXHAUSTED",
                    "details": [
                        {
                            "quotaMetric": "generativelanguage.googleapis.com/"
                            "generate_content_free_tier_requests",
                            "quotaId": "GenerateRequestsPerDayPerProjectPerModel-FreeTier",
                        },
                        {"retryDelay": "45816s"},
                    ],
                }
            }
        ],
        # O OpenRouter: as 50 chamadas gratuitas do dia.
        {"error": {"code": 429, "message": "Rate limit exceeded: free-models-per-day."}},
    ],
)
async def test_cota_do_dia_interrompe_sem_tentar_de_novo(corpo: object) -> None:
    provedor = ProvedorFalso(httpx2.Response(429, json=corpo))

    with pytest.raises(CotaEsgotada):
        await cliente(provedor).gerar_json(MENSAGENS, ESQUEMA_SAIDA_LLM)

    assert len(provedor.pedidos) == 1


async def test_limite_por_minuto_do_gemini_nao_e_a_cota_do_dia() -> None:
    por_minuto = httpx2.Response(
        429, json=[{"error": {"details": [{"quotaId": "GenerateRequestsPerMinutePerProject"}]}}]
    )
    provedor = ProvedorFalso(por_minuto, resposta_ok())

    assert await cliente(provedor).gerar_json(MENSAGENS, ESQUEMA_SAIDA_LLM) == SAIDA


@pytest.mark.parametrize("status", [401, 403])
async def test_chave_recusada_interrompe_e_nao_mostra_a_chave(status: int) -> None:
    provedor = ProvedorFalso(
        httpx2.Response(status, json={"error": {"message": "API key invalid"}})
    )

    with pytest.raises(ChaveRecusada) as erro:
        await cliente(provedor).gerar_json(MENSAGENS, ESQUEMA_SAIDA_LLM)

    assert "GEMINI_API_KEY" in str(erro.value)
    assert CHAVE not in str(erro.value)
    assert len(provedor.pedidos) == 1


async def test_pedido_recusado_interrompe_sem_tentar_de_novo() -> None:
    # Como o GLM recusando o raciocínio desligado: se repetiria em toda Pergunta.
    recusa = httpx2.Response(
        400, json={"error": {"message": "Reasoning is mandatory for this endpoint"}}
    )
    provedor = ProvedorFalso(recusa)

    with pytest.raises(PedidoRecusado, match="Reasoning is mandatory"):
        await cliente(provedor, NEMOTRON).gerar_json(MENSAGENS, ESQUEMA_SAIDA_LLM)

    assert len(provedor.pedidos) == 1


@pytest.mark.parametrize(
    ("resposta", "motivo"),
    [
        (resposta_ok(finish_reason="length"), "cortada pelo limite de tokens"),
        (resposta_ok(finish_reason="content_filter"), "política de conteúdo"),
        (resposta_ok("   "), "saída vazia"),
        (resposta_ok("Claro! Segundo o CDC..."), "não é JSON"),
        (resposta_ok("[1, 2]"), "não é um objeto JSON"),
        (httpx2.Response(200, json={"model": "x", "choices": []}), "sem choices"),
    ],
)
async def test_saida_que_nao_serve_e_falha_do_llm(resposta: httpx2.Response, motivo: str) -> None:
    llm = cliente(ProvedorFalso(resposta))

    with pytest.raises(SaidaInvalidaDoLLM, match=motivo):
        await llm.gerar_json(MENSAGENS, ESQUEMA_SAIDA_LLM)


async def test_saida_cortada_tambem_grava_os_tokens_gastos() -> None:
    llm = cliente(ProvedorFalso(resposta_ok(finish_reason="length")))

    with pytest.raises(SaidaInvalidaDoLLM):
        await llm.gerar_json(MENSAGENS, ESQUEMA_SAIDA_LLM)

    assert llm.ultimo_uso is not None
    assert llm.ultimo_uso.tokens_saida == 300


def test_sem_a_chave_do_provedor_para_antes_de_qualquer_chamada() -> None:
    # O conftest zera as duas variáveis no ambiente.
    with pytest.raises(ChaveRecusada, match="OPENROUTER_API_KEY"):
        criar_llm_por_api(Configuracao(), NEMOTRON)


def test_chaves_saem_do_env_da_raiz_e_nada_mais_sai_dele(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / ".env").write_text(
        "OLLAMA_URL=http://host.docker.internal:11434\n"
        'GEMINI_API_KEY="AQ.chave-do-arquivo"  # a do projeto sem faturamento\n'
        "OPENROUTER_API_KEY=sk-or-chave-do-arquivo\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(config, "RAIZ_REPOSITORIO", tmp_path)
    monkeypatch.delenv("GEMINI_API_KEY")
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-do-ambiente")
    monkeypatch.delenv("OLLAMA_URL", raising=False)

    configuracao = Configuracao()

    assert configuracao.gemini_api_key.get_secret_value() == "AQ.chave-do-arquivo"
    # O ambiente vale por cima do arquivo.
    assert configuracao.openrouter_api_key.get_secret_value() == "sk-or-do-ambiente"
    # O resto do `.env` não é lido: o OLLAMA_URL do Compose quebraria a CLI no Windows.
    assert configuracao.ollama_url == "http://127.0.0.1:11434"
    assert "AQ.chave-do-arquivo" not in repr(configuracao)


def test_catalogo_tem_apelidos_que_servem_de_nome_e_limites_por_minuto() -> None:
    for apelido, modelo in CATALOGO_LLM.items():
        assert apelido == modelo.apelido
        # Vira parte do nome de um diretório, como o rótulo, mas com o ponto da versão.
        assert re.fullmatch(r"[a-z0-9.]+(-[a-z0-9.]+)*", apelido)
        assert modelo.chamadas_por_minuto > 0
        assert modelo.provedor in Provedor
        # Preço sem data não diz a quem lê de quando ele é (seção 8).
        assert (modelo.preco_entrada_usd is None) == (modelo.preco_conferido_em is None)
        assert dataclasses.asdict(modelo)  # o resultado grava o candidato inteiro
