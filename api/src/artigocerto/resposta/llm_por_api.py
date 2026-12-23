"""LLM por API, no formato *chat completions* da OpenAI, que o Gemini e o OpenRouter aceitam (#114).

Conceito em docs/conceitos/llm-por-api.md. A API de produção continua com o Ollama; este
cliente é uma opção do `avaliar --llm`.
"""

import asyncio
import json
import re
import time
from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass, field
from datetime import date, datetime
from enum import StrEnum
from typing import Any

import httpx2

from artigocerto.config import Configuracao
from artigocerto.resposta.llm import (
    ChaveRecusada,
    CotaEsgotada,
    Mensagem,
    PedidoRecusado,
    ProvedorIndisponivel,
    SaidaInvalidaDoLLM,
    UsoDoLLM,
)


class Provedor(StrEnum):
    GEMINI = "gemini"
    OPENROUTER = "openrouter"


URL_DO_PROVEDOR = {
    # O endpoint do Gemini compatível com a OpenAI, ao lado da API nativa (seção 2).
    Provedor.GEMINI: "https://generativelanguage.googleapis.com/v1beta/openai",
    Provedor.OPENROUTER: "https://openrouter.ai/api/v1",
}

VARIAVEL_DA_CHAVE = {
    Provedor.GEMINI: "GEMINI_API_KEY",
    Provedor.OPENROUTER: "OPENROUTER_API_KEY",
}


@dataclass(frozen=True)
class ModeloDeLLM:
    """Um candidato da seção 3, com o que o pedido precisa e o preço de tabela."""

    apelido: str
    """Entra no nome do diretório do resultado (`llm-<apelido>`)."""
    provedor: Provedor
    modelo: str
    """O id que o provedor espera no campo `model`."""
    chamadas_por_minuto: int
    """O limite gratuito por minuto: o cliente espaça as chamadas por ele (seção 7, item 1)."""
    esquema_no_pedido: bool
    """False quando o provedor não aceita `response_format`: o esquema vai no prompt (seção 4)."""
    parametros: dict[str, Any] = field(default_factory=dict)
    """Campos a mais do pedido, como o raciocínio no mínimo (seção 5)."""
    preco_entrada_usd: float | None = None
    """Dólares por milhão de tokens na versão paga do mesmo modelo (seção 8)."""
    preco_saida_usd: float | None = None
    preco_conferido_em: date | None = None
    cota_diaria: int | None = None
    """O limite gratuito por dia lido no dia da medição; desempata entre os aptos (seção 14)."""


_CONFERIDO = date(2026, 12, 22)

CATALOGO_LLM: dict[str, ModeloDeLLM] = {
    m.apelido: m
    for m in (
        ModeloDeLLM(
            apelido="gemini-3.5-flash-lite",
            provedor=Provedor.GEMINI,
            modelo="gemini-3.5-flash-lite",
            chamadas_por_minuto=15,
            esquema_no_pedido=True,
            parametros={"reasoning_effort": "minimal"},
            preco_entrada_usd=0.30,
            preco_saida_usd=2.50,
            preco_conferido_em=_CONFERIDO,
            cota_diaria=500,
        ),
        ModeloDeLLM(
            apelido="gemini-3.8-flash",
            provedor=Provedor.GEMINI,
            modelo="gemini-3.8-flash",
            chamadas_por_minuto=5,
            esquema_no_pedido=True,
            # Não aceita "minimal"; "low" é o mínimo dele.
            parametros={"reasoning_effort": "low"},
            # Até 31/12/2026; o preço dobra em 01/01/2027.
            preco_entrada_usd=0.75,
            preco_saida_usd=3.75,
            preco_conferido_em=_CONFERIDO,
            cota_diaria=20,
        ),
        ModeloDeLLM(
            apelido="nemotron-3-ultra",
            provedor=Provedor.OPENROUTER,
            modelo="nvidia/nemotron-3-ultra-550b-a55b:free",
            chamadas_por_minuto=20,
            # A versão gratuita não aceita `response_format`.
            esquema_no_pedido=False,
            parametros={"reasoning": {"enabled": False}},
            preco_entrada_usd=0.30,
            preco_saida_usd=1.20,
            preco_conferido_em=_CONFERIDO,
            cota_diaria=50,
        ),
        ModeloDeLLM(
            apelido="glm-5.3",
            provedor=Provedor.OPENROUTER,
            modelo="z-ai/glm-5.3:free",
            chamadas_por_minuto=20,
            esquema_no_pedido=True,
            # O raciocínio dele não desliga: o OpenRouter devolve 400 com `enabled: false`.
            parametros={"reasoning": {"effort": "minimal"}},
            preco_entrada_usd=0.077,
            preco_saida_usd=1.554,
            preco_conferido_em=_CONFERIDO,
            cota_diaria=50,
        ),
    )
}

NOVAS_TENTATIVAS = 5
"""Quantas vezes o cliente tenta de novo depois de uma sobrecarga, antes de interromper."""
ESPERA_MAXIMA = 60.0
"""Segundos: um `Retry-After` maior que isto não é sobrecarga momentânea."""
_TRANSITORIOS = {429, 500, 502, 503, 504}
_COTA_DO_DIA = ("perday", "per-day", "per day")
"""Como os provedores dizem, num 429, que a cota esgotada é a do dia: o Gemini, com o
`quotaId` `...PerDayPerProjectPerModel-FreeTier`; o OpenRouter, com `free-models-per-day`."""

INSTRUCAO_DO_ESQUEMA = (
    "Responda só com um objeto JSON, sem texto antes ou depois e sem bloco de código, que siga"
    " este esquema: {esquema}"
)
"""O parágrafo que vai no fim do prompt de sistema do modelo sem esquema no pedido (seção 4)."""

_CERCA = re.compile(r"\A```(?:json)?\s*(.*?)\s*```\Z", re.DOTALL)


class LLMPorAPI:
    """Um modelo do catálogo, chamado pelo formato da OpenAI; implementa `LLMComUso`.

    O que ele garante (llm-por-api.md, seções 4 a 8):

    - Espaça as chamadas pelo limite por minuto do catálogo, contando do início da anterior.
    - Sobrecarga (429 sem ser a cota do dia, 5xx, erro de rede ou tempo esgotado): espera o
      `Retry-After`, ou 2, 4, 8, 16 e 32 s, e tenta de novo até `NOVAS_TENTATIVAS` vezes; depois,
      `ProvedorIndisponivel`.
    - Cota do dia esgotada: `CotaEsgotada`, sem tentar de novo. 401 e 403: `ChaveRecusada`.
      Outro 4xx: `PedidoRecusado`. Nenhuma mensagem traz a chave.
    - Saída que não é um objeto JSON, vazia, cortada pelo limite de tokens ou bloqueada pelo
      provedor: `SaidaInvalidaDoLLM`, que o `avaliar` grava como falha da Pergunta.
    - Sem esquema no pedido, o esquema vai no fim do prompt de sistema, e um bloco de código em
      volta do JSON é tirado antes de ler.
    """

    def __init__(
        self,
        modelo: ModeloDeLLM,
        chave: str,
        tempo_limite: float,
        transporte: httpx2.AsyncBaseTransport | None = None,
        dormir: Callable[[float], Awaitable[None]] = asyncio.sleep,
        relogio: Callable[[], float] = time.monotonic,
    ) -> None:
        self.modelo = modelo
        self._http = httpx2.AsyncClient(
            base_url=URL_DO_PROVEDOR[modelo.provedor],
            timeout=tempo_limite,
            transport=transporte,
            headers={"Authorization": f"Bearer {chave}"},
        )
        self._dormir = dormir
        self._relogio = relogio
        self._intervalo = 60.0 / modelo.chamadas_por_minuto
        self._proxima: float | None = None
        self.ultimo_uso: UsoDoLLM | None = None

    async def gerar_json(
        self, mensagens: Sequence[Mensagem], esquema: dict[str, Any]
    ) -> dict[str, Any]:
        self.ultimo_uso = None
        corpo, tentativas, segundos = await self._pedir(self._pedido(mensagens, esquema))
        # Antes de ler o conteúdo: uma saída cortada ou vazia também gastou tokens.
        self.ultimo_uso = self._uso(corpo, tentativas, segundos)
        conteudo = self._conteudo(corpo)
        sem_cerca = _CERCA.sub(r"\1", conteudo.strip())
        try:
            dados = json.loads(sem_cerca)
        except json.JSONDecodeError as erro:
            raise SaidaInvalidaDoLLM(f"a saída não é JSON: {conteudo[:200]}") from erro
        if not isinstance(dados, dict):
            raise SaidaInvalidaDoLLM(f"a saída não é um objeto JSON: {conteudo[:200]}")
        return dados

    async def fechar(self) -> None:
        await self._http.aclose()

    def _pedido(self, mensagens: Sequence[Mensagem], esquema: dict[str, Any]) -> dict[str, Any]:
        conversa = [{"role": m.papel, "content": m.conteudo} for m in mensagens]
        pedido: dict[str, Any] = {"model": self.modelo.modelo, "temperature": 0}
        if self.modelo.esquema_no_pedido:
            pedido["response_format"] = {
                "type": "json_schema",
                "json_schema": {"name": "saida", "strict": True, "schema": esquema},
            }
        else:
            instrucao = INSTRUCAO_DO_ESQUEMA.format(esquema=json.dumps(esquema, ensure_ascii=False))
            if conversa and conversa[0]["role"] == "system":
                conversa[0] = {**conversa[0], "content": f"{conversa[0]['content']}\n\n{instrucao}"}
            else:
                conversa.insert(0, {"role": "system", "content": instrucao})
        pedido["messages"] = conversa
        return {**pedido, **self.modelo.parametros}

    async def _pedir(self, pedido: dict[str, Any]) -> tuple[dict[str, Any], int, float]:
        """A resposta que valeu, quantos pedidos foram feitos até ela e quanto ela levou."""
        for tentativa in range(1, NOVAS_TENTATIVAS + 2):
            await self._esperar_a_vez()
            espera = 2.0**tentativa
            inicio = time.perf_counter()
            try:
                retorno = await self._http.post("/chat/completions", json=pedido)
            except httpx2.TransportError as erro:
                motivo = f"o provedor não respondeu ({type(erro).__name__})"
            else:
                corpo = _corpo(retorno)
                status = retorno.status_code
                if status == 200:
                    # O OpenRouter às vezes devolve 200 com o erro do provedor no corpo.
                    status = _status_do_erro_no_corpo(corpo)
                if status == 200:
                    return corpo, tentativa, time.perf_counter() - inicio
                # Só a mensagem é cortada: o `quotaId` do Gemini vem depois dos 300 caracteres.
                texto = retorno.text[:300]
                if status in (401, 403):
                    raise ChaveRecusada(
                        f"{self.modelo.provedor} recusou a chave ({status}); confira a"
                        f" {VARIAVEL_DA_CHAVE[self.modelo.provedor]} no .env"
                    )
                if status == 429 and any(m in retorno.text.casefold() for m in _COTA_DO_DIA):
                    raise CotaEsgotada(
                        f"a cota gratuita do dia de {self.modelo.apelido} acabou: {texto}"
                    )
                if status not in _TRANSITORIOS:
                    raise PedidoRecusado(
                        f"{self.modelo.provedor} recusou o pedido ({status}): {texto}"
                    )
                motivo = f"{status}: {texto}"
                espera = _retry_after(retorno) or espera
            if tentativa > NOVAS_TENTATIVAS:
                break
            await self._dormir(min(espera, ESPERA_MAXIMA))
        raise ProvedorIndisponivel(
            f"{self.modelo.apelido} não respondeu em {NOVAS_TENTATIVAS + 1} tentativas ({motivo})"
        )

    async def _esperar_a_vez(self) -> None:
        agora = self._relogio()
        if self._proxima is not None and agora < self._proxima:
            await self._dormir(self._proxima - agora)
            agora = self._proxima
        self._proxima = agora + self._intervalo

    def _conteudo(self, corpo: dict[str, Any]) -> str:
        escolhas = corpo.get("choices")
        if not isinstance(escolhas, list) or not escolhas:
            raise SaidaInvalidaDoLLM("resposta do provedor sem choices")
        escolha = escolhas[0]
        motivo = escolha.get("finish_reason")
        if motivo == "length":
            raise SaidaInvalidaDoLLM("a saída foi cortada pelo limite de tokens")
        if motivo == "content_filter":
            raise SaidaInvalidaDoLLM("o provedor bloqueou a saída por política de conteúdo")
        conteudo = (escolha.get("message") or {}).get("content")
        if not isinstance(conteudo, str) or not conteudo.strip():
            raise SaidaInvalidaDoLLM("saída vazia")
        return conteudo

    def _uso(self, corpo: dict[str, Any], tentativas: int, segundos: float) -> UsoDoLLM:
        uso = corpo.get("usage") or {}
        entrada, saida = uso.get("prompt_tokens"), uso.get("completion_tokens")
        detalhes = uso.get("completion_tokens_details") or {}
        modelo = self.modelo
        custo = None
        if (
            isinstance(entrada, int)
            and isinstance(saida, int)
            and modelo.preco_entrada_usd is not None
            and modelo.preco_saida_usd is not None
        ):
            custo = (entrada * modelo.preco_entrada_usd + saida * modelo.preco_saida_usd) / 1e6
        return UsoDoLLM(
            tokens_entrada=entrada,
            tokens_saida=saida,
            tokens_raciocinio=detalhes.get("reasoning_tokens"),
            modelo=corpo.get("model"),
            tentativas=tentativas,
            custo_de_tabela_usd=custo,
            quando=datetime.now().astimezone().isoformat(timespec="seconds"),
            segundos=segundos,
        )


def _corpo(retorno: httpx2.Response) -> dict[str, Any]:
    try:
        corpo = retorno.json()
    except ValueError:
        return {}
    # O Gemini embrulha alguns erros numa lista de um elemento.
    if isinstance(corpo, list) and corpo and isinstance(corpo[0], dict):
        corpo = corpo[0]
    return corpo if isinstance(corpo, dict) else {}


def _status_do_erro_no_corpo(corpo: dict[str, Any]) -> int:
    """200, ou o status que um erro do provedor dentro de um 200 do OpenRouter significa.

    Sem `choices`, o erro vem em `error`, com um `code` que pode ser número ou texto. Com
    `choices`, um `finish_reason` "error" é o provedor caindo no meio da geração: infraestrutura,
    e não o modelo errando o formato (llm-por-api.md, seção 6). Na dúvida, 502, que é sobrecarga.
    """
    escolhas = corpo.get("choices")
    if isinstance(escolhas, list) and escolhas:
        primeira = escolhas[0]
        if isinstance(primeira, dict) and primeira.get("finish_reason") == "error":
            return 502
        return 200
    erro = corpo.get("error")
    if not isinstance(erro, dict):
        return 200
    codigo = erro.get("code")
    return codigo if isinstance(codigo, int) and 400 <= codigo < 600 else 502


def _retry_after(retorno: httpx2.Response) -> float | None:
    try:
        return float(retorno.headers["retry-after"])
    except (KeyError, ValueError):
        return None


def chave_do_provedor(configuracao: Configuracao, provedor: Provedor) -> str:
    """A chave do provedor; `ChaveRecusada`, antes de qualquer chamada, se ela não existe."""
    segredo = {
        Provedor.GEMINI: configuracao.gemini_api_key,
        Provedor.OPENROUTER: configuracao.openrouter_api_key,
    }[provedor]
    chave = segredo.get_secret_value()
    if not chave:
        raise ChaveRecusada(
            f"falta a {VARIAVEL_DA_CHAVE[provedor]} no .env (ou no ambiente) para usar {provedor}"
        )
    return chave


def criar_llm_por_api(
    configuracao: Configuracao,
    modelo: ModeloDeLLM,
    transporte: httpx2.AsyncBaseTransport | None = None,
) -> LLMPorAPI:
    return LLMPorAPI(
        modelo,
        chave_do_provedor(configuracao, modelo.provedor),
        tempo_limite=configuracao.tempo_limite_llm,
        transporte=transporte,
    )
