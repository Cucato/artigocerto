import asyncio
import logging
from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager
from datetime import date, datetime
from typing import Annotated

import httpx2
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pgvector.psycopg import register_vector_async
from psycopg_pool import AsyncConnectionPool
from pydantic import BaseModel, StringConstraints
from sentry_sdk.transport import Transport

from artigocerto.avaliacao.consultas import descrever_indexacao_ativa
from artigocerto.busca.embedding import Embedder, Vetorizador
from artigocerto.config import Configuracao
from artigocerto.normas.consultas import listar_acervo
from artigocerto.normas.modelos import Assunto
from artigocerto.resposta.cartoes import Resposta, montar_resposta
from artigocerto.resposta.fluxo import TAMANHO_MAXIMO_PERGUNTA, gerar, recuperar
from artigocerto.resposta.llm import LLM, OllamaLLM, SaidaInvalidaDoLLM, criar_llm, ler_roteiro
from artigocerto.resposta.recusa import Recusa
from artigocerto.web.carregamento import CarregamentoDoModelo
from artigocerto.web.limites import (
    BLOQUEIO_VERIFICACAO,
    Bloqueio,
    Limitador,
    Limites,
    Motivo,
    relogio_padrao,
)
from artigocerto.web.privacidade import (
    RegistroDeRequisicoes,
    configurar_logs,
    iniciar_sentry,
    registrar_pergunta,
)
from artigocerto.web.turnstile import VerificadorTurnstile

# Janelas vencidas somem em até 10 minutos (a Política de privacidade promete "em seguida").
INTERVALO_LIMPEZA_SEGUNDOS = 600
MENSAGEM_ACORDANDO = "O servidor está acordando. Tente de novo em alguns segundos."
MENSAGEM_ERRO = "Algo deu errado do nosso lado. Tente de novo em alguns instantes."
registro = logging.getLogger(__name__)


class PedidoPergunta(BaseModel):
    pergunta: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=TAMANHO_MAXIMO_PERGUNTA),
    ]
    token_turnstile: str | None = None


class BloqueioSaida(BaseModel):
    motivo: Motivo
    mensagem: str


class ErroSaida(BaseModel):
    mensagem: str


class NormaDoAcervoSaida(BaseModel):
    urn: str
    tipo: str
    nome_oficial: str
    apelido: str
    assunto: Assunto
    consultada_em: date
    link: str


def criar_app(
    configuracao: Configuracao | None = None,
    carregar_vetorizador: Callable[[], Vetorizador] | None = None,
    relogio: Callable[[], datetime] = relogio_padrao,
    transporte_turnstile: httpx2.AsyncBaseTransport | None = None,
    transporte_sentry: Transport | None = None,
    llm: LLM | None = None,
) -> FastAPI:
    configuracao = configuracao or Configuracao()
    configurar_logs()
    iniciar_sentry(configuracao.sentry_dsn, transporte_sentry)
    ollama: OllamaLLM | None = None
    if llm is None and configuracao.llm_roteiro is not None:
        registro.warning("LLM_ROTEIRO ligado: as Respostas vêm de um roteiro, não do Ollama")
        llm = ler_roteiro(configuracao.llm_roteiro)
    if llm is None:
        llm = ollama = criar_llm(configuracao)
    diretorio_modelo = configuracao.diretorio_modelo
    carregamento = CarregamentoDoModelo(
        carregar_vetorizador or (lambda: Embedder(diretorio_modelo))
    )
    limitador = Limitador(
        configuracao.segredo_limites,
        Limites(
            configuracao.limite_por_minuto,
            configuracao.limite_por_dia,
            configuracao.teto_diario_global,
        ),
        relogio,
    )
    turnstile = (
        VerificadorTurnstile(configuracao.turnstile_segredo, transporte_turnstile)
        if configuracao.turnstile_ativo
        else None
    )

    def ip_do_cliente(request: Request) -> str:
        # O nginx sobrescreve este cabeçalho com o endereço que se conectou a ele: o cliente
        # não consegue forjá-lo para fugir do limite.
        ip = request.headers.get(configuracao.cabecalho_ip_cliente)
        return ip or (request.client.host if request.client else "desconhecido")

    async def limpar_contadores_periodicamente(pool: AsyncConnectionPool) -> None:
        while True:
            try:
                async with pool.connection() as conexao:
                    await limitador.limpar_vencidos(conexao)
            except Exception:
                registro.exception("falha ao limpar contadores vencidos")
            await asyncio.sleep(INTERVALO_LIMPEZA_SEGUNDOS)

    @asynccontextmanager
    async def ciclo_de_vida(app: FastAPI) -> AsyncIterator[None]:
        carregamento.iniciar()
        # Cada conexão do pool já sai com o adaptador do pgvector: vetores numpy viram `vector`.
        async with AsyncConnectionPool(
            configuracao.database_url, open=False, configure=register_vector_async
        ) as pool:
            app.state.pool = pool
            limpeza = asyncio.create_task(limpar_contadores_periodicamente(pool))
            try:
                yield
            finally:
                limpeza.cancel()
                if turnstile is not None:
                    await turnstile.fechar()
                if ollama is not None:
                    await ollama.fechar()

    app = FastAPI(title="ArtigoCerto", lifespan=ciclo_de_vida)
    app.add_middleware(RegistroDeRequisicoes)
    app.state.carregamento = carregamento
    app.state.limitador = limitador

    def resposta_de_bloqueio(bloqueio: Bloqueio) -> JSONResponse:
        cabecalhos = {}
        if bloqueio.tentar_de_novo_em_segundos is not None:
            cabecalhos["Retry-After"] = str(bloqueio.tentar_de_novo_em_segundos)
        return JSONResponse(
            {"motivo": bloqueio.motivo.value, "mensagem": bloqueio.mensagem},
            status_code=403 if bloqueio.motivo is Motivo.VERIFICACAO else 429,
            headers=cabecalhos,
        )

    @app.get("/saude")
    async def saude() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/pronto")
    async def pronto() -> JSONResponse:
        if carregamento.pronto:
            return JSONResponse({"status": "pronto"})
        if carregamento.erro:
            # O motivo (com caminhos internos) fica no log, não na resposta pública.
            return JSONResponse({"status": "erro"}, status_code=503)
        return JSONResponse({"status": "carregando"}, status_code=503)

    def resposta_de_erro(status: int, mensagem: str = MENSAGEM_ERRO) -> JSONResponse:
        return JSONResponse({"mensagem": mensagem}, status_code=status)

    @app.post(
        "/perguntas",
        response_model=Resposta | Recusa,
        responses={
            403: {"model": BloqueioSaida, "description": "Verificação anti-robô recusada"},
            429: {"model": BloqueioSaida, "description": "Limite por IP ou teto global"},
            502: {"model": ErroSaida, "description": "O LLM falhou ou fugiu do esquema"},
            503: {"model": ErroSaida, "description": "Modelo carregando ou sem Indexação ativa"},
        },
    )
    async def perguntar(
        pedido: PedidoPergunta, request: Request
    ) -> Resposta | Recusa | JSONResponse:
        # Antes do limite: com o modelo carregando, a Pergunta não é processada e não deve contar
        # (a página reenvia sozinha quando o servidor acorda).
        vetorizador = carregamento.vetorizador
        if vetorizador is None:
            # Com erro na carga, esperar não adianta: o motivo está no log e em /pronto.
            return resposta_de_erro(503, MENSAGEM_ERRO if carregamento.erro else MENSAGEM_ACORDANDO)
        # O limite vem antes do Turnstile: é local e barato, e poupa chamadas à Cloudflare.
        pool: AsyncConnectionPool = request.app.state.pool
        async with pool.connection() as conexao:
            bloqueio = await limitador.registrar(conexao, ip_do_cliente(request))
        if bloqueio is not None:
            return resposta_de_bloqueio(bloqueio)
        if turnstile is not None and not await turnstile.verificar(pedido.token_turnstile):
            return resposta_de_bloqueio(BLOQUEIO_VERIFICACAO)

        async with pool.connection() as conexao:
            indexacao = await descrever_indexacao_ativa(conexao)
            if indexacao is None:
                registro.error("não há Indexação ativa; rode `indexar`")
                return resposta_de_erro(503)
            if indexacao.hash_modelo != vetorizador.identidade.hash:
                # Comparar vetores de modelos diferentes daria uma busca errada em silêncio.
                registro.error(
                    "a Indexação ativa (%d) é de outro modelo de embedding", indexacao.id
                )
                return resposta_de_erro(503)
            recuperacao = await recuperar(
                conexao,
                vetorizador,
                indexacao.ativa,
                pedido.pergunta,
                corte_distancia=configuracao.corte_distancia,
            )
        # A conexão volta ao pool antes do LLM, que pode levar dezenas de segundos.
        try:
            geracao = await gerar(llm, pedido.pergunta, recuperacao.trechos)
        except (SaidaInvalidaDoLLM, httpx2.HTTPError, ValueError, KeyError) as erro:
            # Inclui um 200 do Ollama com corpo inesperado (JSON inválido, sem "message").
            # Só o tipo do erro: a mensagem pode trazer a saída do LLM, que repete a Pergunta.
            registro.error("o LLM falhou: %s", type(erro).__name__)
            return resposta_de_erro(502)
        async with pool.connection() as conexao:
            resultado = await montar_resposta(conexao, geracao, recuperacao.trechos)
        registrar_pergunta(
            latencia_busca_ms=round(recuperacao.segundos * 1000, 1),
            # None quando, sem Trecho depois do corte, o LLM nem foi chamado.
            latencia_llm_ms=None if geracao.segundos is None else round(geracao.segundos * 1000, 1),
            trechos=len(recuperacao.trechos),
            recusa=isinstance(resultado, Recusa),
            citacoes=[i for c in geracao.citacoes for i in c.dispositivos],
            citacoes_invalidas=len(geracao.citacoes_invalidas),
            indexacao=indexacao.id,
        )
        return resultado

    @app.get("/normas")
    async def normas(request: Request) -> list[NormaDoAcervoSaida]:
        pool: AsyncConnectionPool = request.app.state.pool
        async with pool.connection() as conexao:
            acervo = await listar_acervo(conexao)
        return [
            NormaDoAcervoSaida(
                urn=n.urn,
                tipo=n.tipo,
                nome_oficial=n.nome_oficial,
                apelido=n.apelido,
                assunto=n.assunto,
                consultada_em=n.consultada_em,
                link=n.link,
            )
            for n in acervo
        ]

    return app
