"""A conversa com o LLM, atrás de uma interface trocável (Ollama hoje, APIs na fase 3)."""

import copy
import json
from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Literal, Protocol, runtime_checkable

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


class InterrupcaoDoLLM(Exception):
    """O provedor não deixou o LLM responder: o problema é da infraestrutura, não do modelo.

    O `avaliar` para e grava o que já coletou, para retomar depois (llm-por-api.md, seção 7).
    A mensagem nunca traz a chave.
    """


class CotaEsgotada(InterrupcaoDoLLM):
    """A cota gratuita do dia acabou: não adianta tentar de novo antes de ela zerar."""


class ProvedorIndisponivel(InterrupcaoDoLLM):
    """Sobrecarga, limite por minuto ou erro do provedor, que não passou com as tentativas."""


class ChaveRecusada(InterrupcaoDoLLM):
    """O provedor recusou a chave (401 ou 403), ou ela não está configurada."""


class PedidoRecusado(InterrupcaoDoLLM):
    """O provedor recusou o pedido (outro 4xx): erro de configuração, igual em toda Pergunta."""


@dataclass(frozen=True)
class UsoDoLLM:
    """O que uma chamada ao LLM gastou, quando o provedor informa (#114)."""

    tokens_entrada: int | None
    tokens_saida: int | None
    """Os de saída incluem os de raciocínio, como os provedores cobram."""
    tokens_raciocinio: int | None = None
    """None quando o provedor não separa os tokens de raciocínio."""
    modelo: str | None = None
    """O modelo que o provedor diz ter usado; pode ser mais específico que o pedido."""
    tentativas: int = 1
    """Quantos pedidos foram feitos até a resposta que valeu (llm-por-api.md, seção 7)."""
    custo_de_tabela_usd: float | None = None
    """Os tokens vezes o preço pago do modelo (seção 8); None sem preço no catálogo."""
    quando: str | None = None
    """Data e hora da resposta, em ISO 8601: uma rodada pode passar por vários dias."""
    segundos: float | None = None
    """Só o pedido que valeu, sem a espera entre chamadas nem as tentativas que falharam (seção
    9); None quando o tempo do `gerar` já é esse, como no Ollama."""


class LLM(Protocol):
    async def gerar_json(
        self, mensagens: Sequence[Mensagem], esquema: dict[str, Any]
    ) -> dict[str, Any]: ...


@runtime_checkable
class LLMComUso(LLM, Protocol):
    """Um LLM que diz o que a última chamada gastou; os LLMs falsos dos testes não dizem."""

    @property
    def ultimo_uso(self) -> UsoDoLLM | None: ...


class OllamaLLM:
    def __init__(
        self,
        url: str,
        modelo: str,
        num_ctx: int,
        temperatura: float,
        pensar: bool,
        tempo_limite: float,
        transporte: httpx2.AsyncBaseTransport | None = None,
    ) -> None:
        self._modelo = modelo
        self._num_ctx = num_ctx
        self._temperatura = temperatura
        self._pensar = pensar
        self._http = httpx2.AsyncClient(base_url=url, timeout=tempo_limite, transport=transporte)
        self.ultimo_uso: UsoDoLLM | None = None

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
        self.ultimo_uso = None
        retorno = await self._http.post("/api/chat", json=pedido)
        retorno.raise_for_status()
        corpo = retorno.json()
        conteudo = corpo["message"]["content"]
        self.ultimo_uso = UsoDoLLM(
            tokens_entrada=corpo.get("prompt_eval_count"),
            tokens_saida=corpo.get("eval_count"),
            modelo=corpo.get("model"),
            quando=datetime.now().astimezone().isoformat(timespec="seconds"),
        )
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

    Depois da última resposta do roteiro, repete a última.
    """

    roteiro: list[dict[str, Any]]
    pedidos: list[PedidoAoLLM] = field(default_factory=list)

    async def gerar_json(
        self, mensagens: Sequence[Mensagem], esquema: dict[str, Any]
    ) -> dict[str, Any]:
        self.pedidos.append(PedidoAoLLM(list(mensagens), esquema))
        indice = min(len(self.pedidos), len(self.roteiro)) - 1
        return copy.deepcopy(self.roteiro[indice])


@dataclass(frozen=True)
class RegraDoRoteiro:
    pergunta_contem: str
    """Trecho procurado na Pergunta, sem diferenciar maiúsculas; vazio vale para qualquer uma."""
    saida: dict[str, Any]


@dataclass
class LLMRoteirizadoPorPergunta:
    """LLM falso que escolhe a saída pela Pergunta: a primeira regra cujo trecho aparece nela.

    Fica no código de produção porque a stack do Compose do teste de ponta a ponta (web/e2e)
    o liga com LLM_ROTEIRO. A ordem dos testes não importa, ao contrário do `LLMRoteirizado`.
    """

    regras: list[RegraDoRoteiro]

    async def gerar_json(
        self, mensagens: Sequence[Mensagem], esquema: dict[str, Any]
    ) -> dict[str, Any]:
        # Só o que fica entre <pergunta> e </pergunta>: o contexto pode conter a mesma palavra.
        depois_da_abertura = mensagens[-1].conteudo.rpartition("<pergunta>")[2]
        pergunta = depois_da_abertura.partition("</pergunta>")[0].casefold()
        for regra in self.regras:
            if regra.pergunta_contem.casefold() in pergunta:
                return copy.deepcopy(regra.saida)
        raise SaidaInvalidaDoLLM("nenhuma regra do roteiro vale para a Pergunta")


def ler_roteiro(caminho: Path) -> LLMRoteirizadoPorPergunta:
    """Lê um roteiro JSON: lista de {"pergunta_contem": str, "saida": objeto}."""
    regras = json.loads(caminho.read_text(encoding="utf-8"))
    return LLMRoteirizadoPorPergunta(
        [RegraDoRoteiro(r["pergunta_contem"], r["saida"]) for r in regras]
    )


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
        tempo_limite=configuracao.tempo_limite_llm,
    )
