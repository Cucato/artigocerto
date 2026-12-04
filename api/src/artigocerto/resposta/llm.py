"""A conversa com o LLM, atrás de uma interface trocável (Ollama hoje, APIs na fase 3)."""

import copy
import json
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any, Literal, Protocol

import httpx2

from artigocerto.config import Configuracao

Papel = Literal["system", "user"]

ESQUEMA_SAIDA_LLM: dict[str, Any] = {
    "type": "object",
    "properties": {
        # Primeiro a decisão: o modelo se compromete com "há base?" antes de escrever o texto.
        "encontrou": {"type": "boolean"},
        "resposta": {"type": "string"},
        "citacoes": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "marcador": {"type": "integer", "minimum": 1},
                    "dispositivos": {
                        "type": "array",
                        "items": {"type": "string"},
                        "minItems": 1,
                    },
                },
                "required": ["marcador", "dispositivos"],
            },
        },
    },
    "required": ["encontrou", "resposta", "citacoes"],
}
"""O que o LLM devolve: se encontrou base, o texto com marcadores [n] e, para cada marcador,
os ids citáveis dos Dispositivos que o apoiam."""


@dataclass(frozen=True)
class Mensagem:
    papel: Papel
    conteudo: str


class SaidaInvalidaDoLLM(Exception):
    """O LLM devolveu algo que não é um objeto JSON."""


class LLM(Protocol):
    async def gerar_json(
        self, mensagens: Sequence[Mensagem], esquema: dict[str, Any]
    ) -> dict[str, Any]: ...


class OllamaLLM:
    def __init__(
        self,
        url: str,
        modelo: str,
        num_ctx: int,
        temperatura: float,
        pensar: bool,
        transporte: httpx2.AsyncBaseTransport | None = None,
    ) -> None:
        self._modelo = modelo
        self._num_ctx = num_ctx
        self._temperatura = temperatura
        self._pensar = pensar
        self._http = httpx2.AsyncClient(base_url=url, timeout=180.0, transport=transporte)

    async def gerar_json(
        self, mensagens: Sequence[Mensagem], esquema: dict[str, Any]
    ) -> dict[str, Any]:
        pedido = {
            "model": self._modelo,
            "messages": [{"role": m.papel, "content": m.conteudo} for m in mensagens],
            # Structured outputs: o Ollama restringe a geração ao esquema.
            "format": esquema,
            "stream": False,
            # Modo de raciocínio do Qwen3 (desligado por padrão: multiplica a latência).
            "think": self._pensar,
            "options": {
                # Sem num_ctx explícito o Ollama usa uma janela pequena e corta o prompt
                # em silêncio, levando junto os Trechos.
                "num_ctx": self._num_ctx,
                "temperature": self._temperatura,
            },
        }
        retorno = await self._http.post("/api/chat", json=pedido)
        retorno.raise_for_status()
        conteudo = retorno.json()["message"]["content"]
        try:
            dados = json.loads(conteudo)
        except json.JSONDecodeError as erro:
            raise SaidaInvalidaDoLLM(conteudo[:200]) from erro
        if not isinstance(dados, dict):
            raise SaidaInvalidaDoLLM(conteudo[:200])
        return dados

    async def fechar(self) -> None:
        await self._http.aclose()


@dataclass
class PedidoAoLLM:
    mensagens: list[Mensagem]
    esquema: dict[str, Any]


@dataclass
class LLMRoteirizado:
    """LLM falso: devolve as respostas do roteiro, em ordem, e registra os pedidos.

    Fica no código de produção porque o teste de ponta a ponta com a stack do Compose (#15)
    também o usa. Depois da última resposta do roteiro, repete a última.
    """

    roteiro: list[dict[str, Any]]
    pedidos: list[PedidoAoLLM] = field(default_factory=list)

    async def gerar_json(
        self, mensagens: Sequence[Mensagem], esquema: dict[str, Any]
    ) -> dict[str, Any]:
        self.pedidos.append(PedidoAoLLM(list(mensagens), esquema))
        indice = min(len(self.pedidos), len(self.roteiro)) - 1
        return copy.deepcopy(self.roteiro[indice])


def criar_llm(
    configuracao: Configuracao, transporte: httpx2.AsyncBaseTransport | None = None
) -> OllamaLLM:
    return OllamaLLM(
        url=configuracao.ollama_url,
        modelo=configuracao.modelo_llm,
        num_ctx=configuracao.num_ctx_llm,
        temperatura=configuracao.temperatura_llm,
        pensar=configuracao.pensar_llm,
        transporte=transporte,
    )
