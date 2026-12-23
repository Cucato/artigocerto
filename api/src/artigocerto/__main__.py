"""CLI do ArtigoCerto: `python -m artigocerto --help`."""

import asyncio
import dataclasses
import functools
import hashlib
import os
import platform
import sys
from collections.abc import AsyncIterator, Callable, Coroutine, Sequence
from contextlib import asynccontextmanager
from datetime import date, datetime
from pathlib import Path
from typing import Annotated, Any, NoReturn

import httpx2
import psycopg
import typer
from pgvector.psycopg import register_vector_async

from artigocerto.avaliacao.calibracao import CalibracaoImpossivel, relatorio_de_calibracao
from artigocerto.avaliacao.coleta import (
    AvaliacaoImpossivel,
    Coleta,
    ResultadoColetado,
    coletar,
    completar_distancias,
)
from artigocerto.avaliacao.comparacao import comparar as comparar_execucoes
from artigocerto.avaliacao.conjunto import ConjuntoInvalido, PerguntaDeAvaliacao, ler_conjunto
from artigocerto.avaliacao.consultas import (
    DescricaoDaIndexacao,
    descrever_indexacao,
    descrever_indexacao_ativa,
)
from artigocerto.avaliacao.hnsw import (
    EF_CONSTRUCTION,
    M,
    MedicaoDoHnsw,
    MedidaDoBanco,
    gravar_medicao,
    medir_hnsw,
    validar_medicao,
)
from artigocerto.avaliacao.metricas import calcular_metricas, distancia_do_1o
from artigocerto.avaliacao.relatorio import (
    ARQUIVO_JSON,
    ARQUIVO_MD,
    ROTULO,
    Execucao,
    RegravacaoAlteraria,
    ResultadoIlegivel,
    ResultadoJaExiste,
    caminho_do_conjunto,
    destino_livre,
    falhas_da_reescrita,
    gravar_resultados,
    ler_execucao,
    nome_do_diretorio,
    regravar_resultados,
)
from artigocerto.busca.cache_embeddings import VetorizadorComCache
from artigocerto.busca.chunking import (
    ESTRATEGIAS,
    Chunking,
    ChunkingIngenuo,
    ChunkingPorArtigo,
)
from artigocerto.busca.embedding import (
    CATALOGO,
    MODELO_PADRAO,
    Embedder,
    GrafoInesperado,
    ModeloAusente,
    ModeloCorrompido,
    ModeloDeEmbedding,
    TokenizerSemEnchimento,
    Vetores,
    Vetorizador,
    baixar_modelo,
    modelo_por_hash,
)
from artigocerto.busca.indexacao import TrechoInvalido, indexar
from artigocerto.busca.modelos import Busca
from artigocerto.busca.reranking import (
    CATALOGO_RERANKING,
    ModeloDeReranking,
    Reranker,
    RerankerAusente,
    Reranking,
    baixar_reranker,
)
from artigocerto.config import RAIZ_REPOSITORIO, Configuracao
from artigocerto.normas.carga import carregar_acervo
from artigocerto.normas.cliente import ClienteNormasLegBr, UrnInexistente
from artigocerto.normas.correcoes import CorrecaoInvalida, ler_correcoes
from artigocerto.normas.ingestao import (
    RespostaBrutaAusente,
    baixar_respostas_brutas,
    ingerir_norma,
)
from artigocerto.normas.manifesto import ManifestoInvalido, ler_manifesto
from artigocerto.normas.metadados import MetadadosInvalidos
from artigocerto.normas.parser_html import AnexoAusente
from artigocerto.normas.planalto import ClientePlanalto
from artigocerto.normas.relatorio_divergencias import escrever_relatorio
from artigocerto.normas.snapshot import ler_snapshot
from artigocerto.normas.verificador import TipoDivergencia, verificar_norma
from artigocerto.resposta.fluxo import LIMITE_TRECHOS
from artigocerto.resposta.llm import InterrupcaoDoLLM, OllamaLLM, criar_llm
from artigocerto.resposta.llm_por_api import (
    CATALOGO_LLM,
    LLMPorAPI,
    ModeloDeLLM,
    criar_llm_por_api,
)
from artigocerto.resposta.prompt import PROMPT_PADRAO, VARIANTES_DO_PROMPT, montar_prompt
from artigocerto.resposta.reescrita import Reescrita

app = typer.Typer(no_args_is_help=True, add_completion=False)

OpcaoDados = Annotated[
    Path | None, typer.Option("--dados", help="Diretório de dados (padrão: dados/ na raiz)")
]
OpcaoModelo = Annotated[
    str | None,
    typer.Option(
        "--modelo",
        help=f"Modelo de embedding do catálogo, pelo apelido (padrão: {MODELO_PADRAO.apelido},"
        " o de produção): " + ", ".join(CATALOGO),
    ),
]


def _modelo(apelido: str | None) -> ModeloDeEmbedding:
    if apelido is None:
        return MODELO_PADRAO
    if apelido not in CATALOGO:
        raise typer.BadParameter(
            f"{apelido!r} não está no catálogo: {', '.join(CATALOGO)}", param_hint="--modelo"
        )
    return CATALOGO[apelido]


def _modelo_de_reranking(apelido: str, opcao: str) -> ModeloDeReranking:
    if apelido not in CATALOGO_RERANKING:
        raise typer.BadParameter(
            f"{apelido!r} não está no catálogo de rerankers: {', '.join(CATALOGO_RERANKING)}",
            param_hint=opcao,
        )
    return CATALOGO_RERANKING[apelido]


def _diretorio_do_reranker(configuracao: Configuracao, modelo: ModeloDeReranking) -> Path:
    """Ao lado dos modelos de embedding, com o apelido (`dados/modelos/<apelido>`)."""
    return configuracao.diretorio_modelo.parent / modelo.apelido


def _chunking(estrategia: str, configuracao: Configuracao) -> Chunking:
    """A estratégia pelo nome; o v1 e o v1 sem cabeçalho com os limites da configuração."""
    if estrategia not in ESTRATEGIAS:
        raise typer.BadParameter(
            f"{estrategia!r} não é uma estratégia: {', '.join(ESTRATEGIAS)}",
            param_hint="--chunking",
        )
    chunking = ESTRATEGIAS[estrategia]
    if isinstance(chunking, ChunkingPorArtigo):
        return dataclasses.replace(
            chunking,
            limite_artigo=configuracao.limite_artigo_tokens,
            tamanho_janela=configuracao.tamanho_janela_tokens,
        )
    return chunking


def _diretorio_do_modelo(configuracao: Configuracao, modelo: ModeloDeEmbedding) -> Path:
    """O de produção fica em DIRETORIO_MODELO; os outros, ao lado dele, com o apelido."""
    if modelo is MODELO_PADRAO:
        return configuracao.diretorio_modelo
    return configuracao.diretorio_modelo.parent / modelo.apelido


@app.command()
def ingerir(
    dados: OpcaoDados = None,
    sem_rede: Annotated[
        bool, typer.Option("--sem-rede", help="Reprocessa as respostas brutas já baixadas")
    ] = False,
    apelido: Annotated[
        str | None, typer.Option(help="Só a Norma com este apelido (ex.: CDC)")
    ] = None,
) -> None:
    """Baixa as Normas do manifesto, guarda as respostas brutas e gera o snapshot."""
    configuracao = Configuracao()
    diretorio = dados or configuracao.diretorio_dados
    try:
        manifesto = ler_manifesto(diretorio / "normas.yaml")
    except ManifestoInvalido as erro:
        typer.echo(f"erro no manifesto: {erro}", err=True)
        raise typer.Exit(1) from erro
    entradas = [e for e in manifesto if apelido is None or e.apelido == apelido]
    if not entradas:
        raise typer.BadParameter(f"nenhuma Norma com apelido {apelido!r} no manifesto")
    cliente = None if sem_rede else ClienteNormasLegBr(configuracao.pausa_normas_leg_br)
    try:
        for entrada in entradas:
            if cliente is not None:
                baixar_respostas_brutas(entrada, diretorio / "brutos", cliente, date.today())
            relatorio = ingerir_norma(entrada, diretorio / "brutos", diretorio / "snapshot")
            typer.echo(f"{entrada.apelido}: {relatorio.total_dispositivos} Dispositivos")
            for aviso in relatorio.avisos:
                typer.echo(f"  aviso: {aviso}")
    except (
        UrnInexistente,
        RespostaBrutaAusente,
        MetadadosInvalidos,
        AnexoAusente,
        NotImplementedError,
    ) as erro:
        typer.echo(f"erro: {erro}", err=True)
        raise typer.Exit(1) from erro
    finally:
        if cliente is not None:
            cliente.fechar()


@app.command()
def carregar(dados: OpcaoDados = None) -> None:
    """Monta o Acervo no banco a partir do snapshot e das Correções de fonte, sem rede."""
    configuracao = Configuracao()
    diretorio = dados or configuracao.diretorio_dados
    try:
        correcoes = ler_correcoes(diretorio / "correcoes.yaml")
        with psycopg.connect(configuracao.database_url, autocommit=True) as conexao:
            relatorios = carregar_acervo(conexao, diretorio / "snapshot", correcoes)
    except CorrecaoInvalida as erro:
        typer.echo(f"erro nas Correções de fonte: {erro}", err=True)
        raise typer.Exit(1) from erro
    if not relatorios:
        typer.echo("Acervo carregado: nenhuma Norma no snapshot")
    for r in relatorios:
        corrigidos = ""
        if r.correcoes:
            corrigidos = f", {r.correcoes} Correç{'ão' if r.correcoes == 1 else 'ões'} de fonte"
        typer.echo(
            f"{r.apelido}: {r.dispositivos} Dispositivos "
            f"({r.alterados} alterados, {r.removidos} removidos{corrigidos})"
        )
        for aviso in r.avisos:
            typer.echo(f"  aviso: {aviso}")
        if r.indexacoes_desatualizadas:
            typer.echo(f"  aviso: a Indexação ficou desatualizada para {r.apelido}; rode `indexar`")


@app.command()
def verificar(
    dados: OpcaoDados = None,
    sem_rede: Annotated[
        bool,
        typer.Option("--sem-rede", help="Usa as páginas do Planalto já baixadas em dados/brutos"),
    ] = False,
    saida: Annotated[
        Path | None,
        typer.Option(help="Onde gravar o relatório (padrão: dados/divergencias.md)"),
    ] = None,
) -> None:
    """Compara o Acervo com as páginas do Planalto e grava o relatório de Divergências.

    Não corrige nada e não toca no banco: lê o snapshot e as Correções de fonte.
    """
    configuracao = Configuracao()
    diretorio = dados or configuracao.diretorio_dados
    try:
        manifesto = ler_manifesto(diretorio / "normas.yaml")
        correcoes = ler_correcoes(diretorio / "correcoes.yaml")
    except (ManifestoInvalido, CorrecaoInvalida) as erro:
        typer.echo(f"erro: {erro}", err=True)
        raise typer.Exit(1) from erro
    por_slug = {
        norma.slug: dispositivos for norma, dispositivos in ler_snapshot(diretorio / "snapshot")
    }
    cliente = None if sem_rede else ClientePlanalto(configuracao.pausa_planalto)
    verificacoes = []
    try:
        for entrada in manifesto:
            if entrada.slug not in por_slug:
                typer.echo(f"{entrada.apelido}: fora do snapshot; rode `ingerir`", err=True)
                continue
            verificacao = verificar_norma(
                entrada, por_slug[entrada.slug], correcoes, diretorio / "brutos", cliente
            )
            verificacoes.append(verificacao)
            if verificacao.erro is not None:
                typer.echo(f"{entrada.apelido}: não verificada: {verificacao.erro}", err=True)
                continue
            forma = verificacao.contar(TipoDivergencia.FORMA)
            outras = len(verificacao.divergencias) - forma
            typer.echo(
                f"{entrada.apelido}: {verificacao.comparados} Dispositivos comparados, "
                f"{outras} Divergência{'' if outras == 1 else 's'} e {forma} só de forma"
            )
    finally:
        if cliente is not None:
            cliente.fechar()
    destino = saida or diretorio / "divergencias.md"
    destino.write_text(
        escrever_relatorio(verificacoes, date.today()), encoding="utf-8", newline="\n"
    )
    typer.echo(f"Relatório em {destino}")
    if any(v.erro is not None for v in verificacoes):
        raise typer.Exit(1)


@app.command("baixar-modelo")
def baixar_modelo_onnx(
    modelo: OpcaoModelo = None,
    reranker: Annotated[
        str | None,
        typer.Option(
            help="Baixa este reranker do catálogo, pelo apelido, em vez de um modelo de"
            " embedding (#109): " + ", ".join(CATALOGO_RERANKING)
        ),
    ] = None,
) -> None:
    """Baixa um modelo ONNX na revisão fixada e confere os hashes.

    Sem opção, o modelo de embedding de produção; com `--modelo`, outro do catálogo; com
    `--reranker`, um reranker, que a API não usa (docs/conceitos/reranking.md).
    """
    configuracao = Configuracao()
    try:
        if reranker is not None:
            if modelo is not None:
                raise typer.BadParameter(
                    "baixe um modelo por vez: --modelo ou --reranker", param_hint="--reranker"
                )
            do_reranker = _modelo_de_reranking(reranker, "--reranker")
            destino = _diretorio_do_reranker(configuracao, do_reranker)
            baixados = baixar_reranker(destino, do_reranker)
        else:
            escolhido = _modelo(modelo)
            destino = _diretorio_do_modelo(configuracao, escolhido)
            baixados = baixar_modelo(destino, escolhido)
    except (ModeloCorrompido, GrafoInesperado) as erro:
        typer.echo(f"erro: {erro}", err=True)
        raise typer.Exit(1) from erro
    typer.echo(f"Modelo em {destino}: {', '.join(baixados) or 'já estava completo'}")


@app.command("indexar")
def indexar_acervo(
    cache_embeddings: Annotated[
        Path | None,
        typer.Option(
            "--cache-embeddings",
            help="Diretório do cache de embeddings: só Trechos novos passam pelo modelo",
        ),
    ] = None,
    modelo: OpcaoModelo = None,
    sem_ativar: Annotated[
        bool,
        typer.Option(
            "--sem-ativar",
            help="Grava a Indexação ao lado da ativa, sem trocá-la (para experimentos)",
        ),
    ] = False,
    estrategia: Annotated[
        str,
        typer.Option(
            "--chunking",
            help="Estratégia de chunking: " + ", ".join(ESTRATEGIAS) + " (padrão: v1, a de"
            " produção). As outras são da comparação da #70",
        ),
    ] = "v1",
) -> None:
    """Gera os Trechos do Acervo, calcula os embeddings e ativa a nova Indexação."""
    configuracao = Configuracao()
    escolhido = _modelo(modelo)
    chunking = _chunking(estrategia, configuracao)
    if isinstance(chunking, ChunkingIngenuo) and not sem_ativar:
        # O cartão de Citação e o prompt supõem um artigo por Trecho; uma janela do ingênuo
        # junta vários. Ele é a linha de base da #70, não um candidato a responder.
        raise typer.BadParameter(
            "o chunking ingênuo é só para comparação; use --sem-ativar", param_hint="--chunking"
        )
    if escolhido is not MODELO_PADRAO and not sem_ativar:
        # A API vetoriza a Pergunta com o modelo de produção: ativada, a Indexação de outro
        # modelo deixaria toda Pergunta sem resposta (503) até uma nova `indexar`.
        raise typer.BadParameter(
            f"{escolhido.apelido} não é o modelo de produção ({MODELO_PADRAO.apelido});"
            " use --sem-ativar",
            param_hint="--modelo",
        )
    cache = None
    try:
        vetorizador: Vetorizador = Embedder(
            _diretorio_do_modelo(configuracao, escolhido), escolhido
        )
        if cache_embeddings is not None:
            vetorizador = cache = VetorizadorComCache(vetorizador, cache_embeddings)
        with psycopg.connect(configuracao.database_url, autocommit=True) as conexao:
            relatorio = indexar(
                conexao,
                vetorizador,
                ativar=not sem_ativar,
                chunking=chunking,
            )
    except (ModeloAusente, ModeloCorrompido, TokenizerSemEnchimento, NotImplementedError) as erro:
        typer.echo(f"erro: {erro}", err=True)
        raise typer.Exit(1) from erro
    except TrechoInvalido as erro:
        typer.echo(f"erro: o chunking devolveu um Trecho inválido: {erro}", err=True)
        raise typer.Exit(1) from erro
    situacao = "criada, sem ativar" if sem_ativar else "ativa"
    typer.echo(
        f"Indexação {relatorio.indexacao_id} {situacao}: {relatorio.trechos} Trechos de"
        f" {relatorio.artigos} artigos, com {escolhido.apelido} e o chunking"
        f" {chunking.estrategia}"
    )
    if cache is not None:
        for aviso in cache.avisos:
            typer.echo(f"aviso: {aviso}")
        typer.echo(
            f"Cache de embeddings: {cache.reaproveitados} reaproveitados, "
            f"{cache.calculados} calculados ({cache.arquivo})"
        )


@app.command()
def avaliar(
    conjunto: Annotated[
        Path | None,
        typer.Option(help="Conjunto de avaliação (padrão: dados/avaliacao/fumaca.yaml)"),
    ] = None,
    so_recuperacao: Annotated[
        bool, typer.Option("--so-recuperacao", help="Só embedding e busca, sem o LLM")
    ] = False,
    resultados: Annotated[
        Path | None,
        typer.Option(help="Onde gravar (padrão: dados/avaliacao/resultados)"),
    ] = None,
    rotulo: Annotated[
        str | None,
        typer.Option(
            help="Sufixo do diretório de resultados (ex.: prompt-44), para gravar ao lado de"
            " outra execução do mesmo dia"
        ),
    ] = None,
    indexacao_id: Annotated[
        int | None,
        typer.Option(
            "--indexacao",
            help="Mede esta Indexação, ativa ou não (padrão: a ativa). O modelo de embedding"
            " sai dela",
        ),
    ] = None,
    prompt: Annotated[
        str | None,
        typer.Option(
            help="Variante do prompt de sistema, para um experimento (padrão: a da API,"
            f" {PROMPT_PADRAO}). Opções: {', '.join(VARIANTES_DO_PROMPT)}"
        ),
    ] = None,
    busca: Annotated[
        Busca,
        typer.Option(
            help="Como achar os Trechos, para um experimento (#107): a vetorial é a da API; a"
            " léxica procura as palavras da Pergunta; a híbrida funde as duas pelo RRF"
        ),
    ] = Busca.VETORIAL,
    reescrita: Annotated[
        Reescrita | None,
        typer.Option(
            help="Reescreve a Pergunta com o LLM antes da busca, para um experimento (#108): so"
            " busca só com a reescrita; fusao funde a busca da Pergunta e a da reescrita pelo"
            " RRF. A Resposta continua com a Pergunta original. Roda também com"
            " --so-recuperacao, e aí o LLM só reescreve"
        ),
    ] = None,
    rerank: Annotated[
        str | None,
        typer.Option(
            help="Reordena os Trechos que passaram do corte com este reranker, para um"
            " experimento (#109; a API não usa reranker): " + ", ".join(CATALOGO_RERANKING)
        ),
    ] = None,
    uma_janela_por_artigo: Annotated[
        bool,
        typer.Option(
            "--uma-janela-por-artigo",
            help="Com --rerank: a melhor janela de cada artigo fica no lugar, e as outras vão"
            " para o fim",
        ),
    ] = False,
    llm: Annotated[
        str | None,
        typer.Option(
            help="Responde com este LLM por API, para um experimento (#114; a API usa o"
            " Ollama): " + ", ".join(CATALOGO_LLM) + ". A chave sai do .env"
        ),
    ] = None,
    retomar: Annotated[
        Path | None,
        typer.Option(
            help="Continua uma execução que parou no meio (cota do dia, provedor fora), com as"
            " opções que ela gravou; não se combina com as outras opções"
        ),
    ] = None,
) -> None:
    """Roda o Conjunto de avaliação por uma Indexação e grava JSON e tabela Markdown.

    A Pergunta é vetorizada com o modelo que a Indexação registrou, procurado pelo hash no
    catálogo de modelos de embedding. Com o LLM, as Perguntas com decisivos ganham uma lista de
    revisão ao lado do resultado (docs/conceitos/avaliacao.md, seção 12). Com `--busca`, a
    recuperação é a léxica ou a híbrida (docs/conceitos/busca-lexica-e-rrf.md); o nome do
    diretório ganha `busca-lexica` ou `busca-hibrida`. Com `--reescrita`, o LLM reescreve a
    Pergunta antes da busca (docs/conceitos/reescrita-da-pergunta.md), e o nome ganha
    `reescrita-so` ou `reescrita-fusao`. Com `--rerank`, um cross-encoder reordena os Trechos
    (docs/conceitos/reranking.md); o nome do diretório ganha `rerank-<apelido>`.

    Com `--llm`, a Resposta vem de um LLM por API (docs/conceitos/llm-por-api.md), e o nome
    ganha `llm-<apelido>`. Com o LLM, o resultado é gravado depois de cada Pergunta. Se a coleta
    parar no meio, ele fica incompleto, e `--retomar <diretório>` roda só as que faltam.
    """
    configuracao = Configuracao()
    if retomar is not None:
        opcoes = {
            "--conjunto": conjunto is not None,
            "--so-recuperacao": so_recuperacao,
            "--resultados": resultados is not None,
            "--rotulo": rotulo is not None,
            "--indexacao": indexacao_id is not None,
            "--prompt": prompt is not None,
            "--busca": busca is not Busca.VETORIAL,
            "--reescrita": reescrita is not None,
            "--rerank": rerank is not None,
            "--uma-janela-por-artigo": uma_janela_por_artigo,
            "--llm": llm is not None,
        }
        if usadas := [nome for nome, usada in opcoes.items() if usada]:
            raise typer.BadParameter(
                f"a retomada usa as opções gravadas; tire {', '.join(usadas)}",
                param_hint="--retomar",
            )
        plano = _plano_da_retomada(configuracao, retomar)
    else:
        plano = _plano_novo(
            configuracao,
            conjunto,
            so_recuperacao,
            resultados,
            rotulo,
            indexacao_id,
            prompt,
            busca,
            reescrita,
            rerank,
            uma_janela_por_artigo,
            llm,
        )
    _avaliar(configuracao, plano)


@dataclasses.dataclass(frozen=True)
class _Plano:
    """O que uma execução do `avaliar` vai medir: das opções, ou do resultado retomado."""

    perguntas: list[PerguntaDeAvaliacao]
    hash_conjunto: str
    conjunto_gravado: str
    quando: datetime
    diretorio_resultados: Path
    so_recuperacao: bool
    rotulo: str | None
    indexacao_id: int | None
    variante: str
    busca: Busca
    reescrita: Reescrita | None
    rerank: str | None
    uma_janela_por_artigo: bool
    llm_por_api: ModeloDeLLM | None
    corte_distancia: float
    ja_coletados: tuple[ResultadoColetado, ...] = ()
    indexacao_gravada: DescricaoDaIndexacao | None = None
    """Na retomada, a Indexação que a execução registrou: a do banco tem de ser a mesma."""


def _plano_novo(
    configuracao: Configuracao,
    conjunto: Path | None,
    so_recuperacao: bool,
    resultados: Path | None,
    rotulo: str | None,
    indexacao_id: int | None,
    prompt: str | None,
    busca: Busca,
    reescrita: Reescrita | None,
    rerank: str | None,
    uma_janela_por_artigo: bool,
    llm: str | None,
) -> _Plano:
    if rotulo is not None and not ROTULO.fullmatch(rotulo):
        raise typer.BadParameter(
            "use minúsculas, números e hífens (ex.: prompt-44)", param_hint="--rotulo"
        )
    if prompt is not None and prompt not in VARIANTES_DO_PROMPT:
        raise typer.BadParameter(
            f"use uma de: {', '.join(VARIANTES_DO_PROMPT)}", param_hint="--prompt"
        )
    if prompt is not None and so_recuperacao:
        raise typer.BadParameter("sem o LLM, não há prompt para trocar", param_hint="--prompt")
    if uma_janela_por_artigo and rerank is None:
        raise typer.BadParameter(
            "a variante é do reranker: use junto com --rerank", param_hint="--uma-janela-por-artigo"
        )
    if rerank is not None:
        _modelo_de_reranking(rerank, "--rerank")
    llm_por_api = None
    if llm is not None:
        if llm not in CATALOGO_LLM:
            raise typer.BadParameter(f"use um de: {', '.join(CATALOGO_LLM)}", param_hint="--llm")
        if so_recuperacao and reescrita is None:
            raise typer.BadParameter("sem o LLM, não há LLM para trocar", param_hint="--llm")
        llm_por_api = CATALOGO_LLM[llm]
    caminho = conjunto or configuracao.diretorio_dados / "avaliacao" / "fumaca.yaml"
    perguntas = _ler_perguntas(caminho)
    return _Plano(
        perguntas=perguntas,
        # Antes da coleta, que no modo completo leva minutos: o hash descreve o Conjunto
        # avaliado, mesmo que alguém edite o arquivo enquanto o LLM responde.
        hash_conjunto=hashlib.sha256(caminho.read_bytes()).hexdigest(),
        conjunto_gravado=caminho_do_conjunto(caminho.resolve(), RAIZ_REPOSITORIO),
        quando=datetime.now().astimezone(),
        diretorio_resultados=resultados
        or configuracao.diretorio_dados / "avaliacao" / "resultados",
        so_recuperacao=so_recuperacao,
        rotulo=rotulo,
        indexacao_id=indexacao_id,
        variante=prompt or PROMPT_PADRAO,
        busca=busca,
        reescrita=reescrita,
        rerank=rerank,
        uma_janela_por_artigo=uma_janela_por_artigo,
        llm_por_api=llm_por_api,
        corte_distancia=configuracao.corte_distancia,
    )


def _plano_da_retomada(configuracao: Configuracao, diretorio: Path) -> _Plano:
    """As opções que a execução interrompida gravou; para se algo mudou desde então."""

    def parar(mensagem: str) -> NoReturn:
        typer.echo(f"erro: {mensagem}; nada foi gravado", err=True)
        raise typer.Exit(1)

    try:
        execucao = ler_execucao(diretorio, aceitar_incompleta=True)
    except ResultadoIlegivel as erro:
        parar(str(erro))
    if execucao.completa:
        parar(f"a execução em {diretorio} já está completa")
    caminho = RAIZ_REPOSITORIO / execucao.conjunto
    if not caminho.is_file():
        parar(
            f"o Conjunto {execucao.conjunto} não está em {caminho}; a retomada só acha Conjuntos"
            " de dentro do repositório"
        )
    if hashlib.sha256(caminho.read_bytes()).hexdigest() != execucao.hash_conjunto:
        parar(f"o Conjunto {execucao.conjunto} mudou desde o início da execução")
    llm_do_ollama = execucao.llm_por_api is None and (
        not execucao.so_recuperacao or execucao.reescrita is not None
    )
    if llm_do_ollama:
        # O LLM do Ollama sai da configuração: ela tem de ser a mesma do início.
        gravado = execucao.modelo_llm or execucao.modelo_da_reescrita
        if gravado != configuracao.modelo_llm:
            parar(f"a execução usou o LLM {gravado}, e a configuração tem outro")
        if execucao.pensar_llm is not None and execucao.pensar_llm != configuracao.pensar_llm:
            parar("a execução usou outro PENSAR_LLM")
    corte = execucao.coleta.corte_distancia
    if corte is None:
        parar("a execução não gravou o corte de similaridade")
    return _Plano(
        perguntas=_ler_perguntas(caminho),
        hash_conjunto=execucao.hash_conjunto,
        conjunto_gravado=execucao.conjunto,
        quando=execucao.quando,
        diretorio_resultados=diretorio.parent,
        so_recuperacao=execucao.so_recuperacao,
        rotulo=execucao.rotulo,
        indexacao_id=execucao.coleta.indexacao.id,
        variante=execucao.prompt or PROMPT_PADRAO,
        busca=execucao.busca,
        reescrita=execucao.reescrita,
        rerank=execucao.reranker,
        uma_janela_por_artigo=execucao.uma_janela_por_artigo,
        # O candidato como estava no início: o preço e os parâmetros da rodada não mudam.
        llm_por_api=execucao.llm_por_api,
        corte_distancia=corte,
        ja_coletados=tuple(execucao.coleta.resultados),
        indexacao_gravada=execucao.coleta.indexacao,
    )


def _ler_perguntas(caminho: Path) -> list[PerguntaDeAvaliacao]:
    try:
        return ler_conjunto(caminho)
    except ConjuntoInvalido as erro:
        typer.echo(f"erro no Conjunto de avaliação: {erro}", err=True)
        raise typer.Exit(1) from erro


def _avaliar(configuracao: Configuracao, plano: _Plano) -> None:
    # Também antes da coleta: uma execução repetida não pode perder os minutos do LLM para só
    # então descobrir que o diretório já existe. A gravação confere de novo, de forma atômica.
    try:
        indexacao = _rodar(_descrever_indexacao(configuracao, plano.indexacao_id))
    except psycopg.OperationalError as erro:
        _banco_fora(erro)
    if indexacao is None and plano.indexacao_id is not None:
        typer.echo(f"erro: a Indexação {plano.indexacao_id} não existe neste banco", err=True)
        raise typer.Exit(1)
    gravada = plano.indexacao_gravada
    if (
        gravada is not None
        and indexacao is not None
        and (gravada.hash_modelo, gravada.estrategia_chunking, gravada.parametros)
        != (indexacao.hash_modelo, indexacao.estrategia_chunking, indexacao.parametros)
    ):
        typer.echo(
            f"erro: a Indexação {indexacao.id} deste banco não é a da execução; nada foi gravado",
            err=True,
        )
        raise typer.Exit(1)
    # Sem Indexação ativa, a coleta explica o erro. O nome da gravação sai da coleta, que pode
    # ter visto outra Indexação se alguém rodou `indexar` no meio: a gravação confere de novo.
    if indexacao is not None and gravada is None:
        try:
            destino_livre(plano.diretorio_resultados, _nome(plano, indexacao))
        except ResultadoJaExiste as erro:
            _resultado_ja_existe(erro)

    usa_llm = not plano.so_recuperacao or plano.reescrita is not None

    def execucao_de(coleta: Coleta) -> Execucao:
        completa = len(coleta.resultados) >= len(plano.perguntas)
        modelo = configuracao.modelo_llm if plano.llm_por_api is None else plano.llm_por_api.modelo
        return Execucao(
            quando=plano.quando,
            conjunto=plano.conjunto_gravado,
            hash_conjunto=plano.hash_conjunto,
            modelo_llm=None if plano.so_recuperacao else modelo,
            coleta=coleta,
            metricas=calcular_metricas(coleta.resultados) if completa else None,
            rotulo=plano.rotulo,
            prompt=None if plano.so_recuperacao else plano.variante,
            # O raciocínio de um LLM por API está nos parâmetros dele (llm-por-api.md, seção 5);
            # o do Ollama vale também para a reescrita, no modo só de recuperação.
            pensar_llm=configuracao.pensar_llm if usa_llm and plano.llm_por_api is None else None,
            busca=plano.busca,
            reescrita=plano.reescrita,
            modelo_da_reescrita=None if plano.reescrita is None else modelo,
            reranker=plano.rerank,
            uma_janela_por_artigo=plano.uma_janela_por_artigo,
            llm_por_api=plano.llm_por_api,
            perguntas_no_conjunto=len(plano.perguntas),
        )

    # Só esta rodada continua o diretório que ela mesma criou, ou o que veio retomar: duas
    # rodadas iguais em dois terminais esbarram no mkdir da primeira gravação.
    criado = gravada is not None

    def gravar(coleta: Coleta) -> Path:
        nonlocal criado
        try:
            destino = gravar_resultados(
                plano.diretorio_resultados, execucao_de(coleta), continuar_incompleta=criado
            )
        except ResultadoJaExiste as erro:
            _resultado_ja_existe(erro)
        criado = True
        return destino

    def gravar_se_incompleta(coleta: Coleta) -> None:
        # A última Pergunta fica para a gravação do fim, que a grava completa uma vez só.
        if len(coleta.resultados) < len(plano.perguntas):
            gravar(coleta)

    try:
        embedder = _embedder_da_indexacao(configuracao, indexacao)
        reranking = None
        if plano.rerank is not None:
            modelo_de_reranking = _modelo_de_reranking(plano.rerank, "--rerank")
            reranker = Reranker(
                _diretorio_do_reranker(configuracao, modelo_de_reranking), modelo_de_reranking
            )
            reranking = Reranking(reranker, plano.uma_janela_por_artigo)
        coleta = _rodar(
            _coletar(
                configuracao,
                plano.perguntas,
                embedder,
                plano.so_recuperacao,
                plano.indexacao_id,
                plano.variante,
                plano.busca,
                plano.reescrita,
                reranking,
                llm_por_api=plano.llm_por_api,
                corte_distancia=plano.corte_distancia,
                ja_coletados=plano.ja_coletados,
                # Cada Pergunta gravada antes da próxima chamada (llm-por-api.md, seção 7).
                ao_coletar=gravar_se_incompleta if usa_llm else None,
            )
        )
    except (
        ModeloAusente,
        RerankerAusente,
        ModeloCorrompido,
        TokenizerSemEnchimento,
        AvaliacaoImpossivel,
        InterrupcaoDoLLM,
        NotImplementedError,
    ) as erro:
        typer.echo(f"erro: {erro}", err=True)
        raise typer.Exit(1) from erro
    except httpx2.HTTPError as erro:
        typer.echo(f"erro: o LLM não respondeu ({erro}); o Ollama está rodando?", err=True)
        raise typer.Exit(1) from erro
    if coleta.interrupcao is not None and len(coleta.resultados) == len(plano.ja_coletados):
        typer.echo(f"erro: {coleta.interrupcao}; nenhuma Pergunta nova foi respondida", err=True)
        raise typer.Exit(1)
    execucao = execucao_de(coleta)
    destino = gravar(coleta)
    if coleta.interrupcao is not None:
        typer.echo(
            f"a coleta parou em {len(coleta.resultados)} de {len(plano.perguntas)} Perguntas:"
            f" {coleta.interrupcao}",
            err=True,
        )
        typer.echo(f"Para continuar: avaliar --retomar {destino}", err=True)
        raise typer.Exit(1)
    typer.echo(f"{len(coleta.resultados)} Perguntas avaliadas; resultados em {destino}")
    if execucao.metricas is not None and execucao.metricas.falhas_do_llm:
        typer.echo(
            f"aviso: a saída do LLM não passou na validação em {execucao.metricas.falhas_do_llm}"
            " Perguntas (o motivo está no resultado)",
            err=True,
        )
    if plano.reescrita is not None and (falhas := falhas_da_reescrita(execucao)):
        # Essas Perguntas buscaram como sem reescrita: com o Ollama fora do ar, seriam todas.
        typer.echo(
            f"aviso: a reescrita falhou em {falhas} Perguntas, que buscaram com a Pergunta"
            " original (o motivo está no resultado)",
            err=True,
        )


def _nome(plano: _Plano, indexacao: DescricaoDaIndexacao) -> str:
    return nome_do_diretorio(
        quando=plano.quando,
        conjunto=plano.conjunto_gravado,
        indexacao=indexacao,
        corte_distancia=plano.corte_distancia,
        so_recuperacao=plano.so_recuperacao,
        rotulo=plano.rotulo,
        busca=plano.busca,
        reescrita=plano.reescrita,
        reranker=plano.rerank,
        uma_janela_por_artigo=plano.uma_janela_por_artigo,
        llm_por_api=None if plano.llm_por_api is None else plano.llm_por_api.apelido,
    )


def _embedder_da_indexacao(
    configuracao: Configuracao, indexacao: DescricaoDaIndexacao | None
) -> Embedder:
    """O Embedder do modelo que a Indexação registrou; sem Indexação, o de produção.

    Vetorizar a Pergunta com outro modelo pioraria a busca em silêncio (ADR 0005): um hash fora
    do catálogo é erro.
    """
    if indexacao is None:
        modelo = MODELO_PADRAO
    else:
        encontrado = modelo_por_hash(indexacao.hash_modelo)
        if encontrado is None:
            raise AvaliacaoImpossivel(
                f"a Indexação {indexacao.id} foi feita com um modelo de embedding fora do"
                f" catálogo ({indexacao.modelo}, sha256 {indexacao.hash_modelo[:8]})"
            )
        modelo = encontrado
    return Embedder(_diretorio_do_modelo(configuracao, modelo), modelo)


def _banco_fora(erro: psycopg.OperationalError) -> NoReturn:
    typer.echo(f"erro: o banco não respondeu ({erro}); o PostgreSQL está rodando?", err=True)
    raise typer.Exit(1) from erro


def _resultado_ja_existe(erro: ResultadoJaExiste) -> NoReturn:
    typer.echo(
        f"erro: já existe um resultado em {erro}; nada foi gravado. Rode de novo com"
        " --rotulo (ex.: --rotulo prompt-44) para gravar ao lado ou, se aquela execução parou"
        " no meio, continue-a com --retomar.",
        err=True,
    )
    raise typer.Exit(1) from erro


@app.command("comparar")
def comparar_resultados(
    diretorios: Annotated[
        list[Path], typer.Argument(help="Diretórios de resultados do `avaliar`, um por coluna")
    ],
    saida: Annotated[
        Path | None, typer.Option(help="Grava a tabela neste arquivo, em vez de mostrá-la")
    ] = None,
) -> None:
    """Junta várias execuções do `avaliar` numa tabela Markdown, uma coluna por execução.

    Lê os resultados antigos também: o que uma execução não mediu aparece como "—".
    """
    try:
        execucoes = [(d.resolve().name, ler_execucao(d, com_vereditos=True)) for d in diretorios]
    except ResultadoIlegivel as erro:
        typer.echo(f"erro: {erro}", err=True)
        raise typer.Exit(1) from erro
    tabela = comparar_execucoes(execucoes)
    if saida is None:
        typer.echo(tabela, nl=False)
        return
    try:
        saida.write_text(tabela, encoding="utf-8", newline="\n")
    except OSError as erro:
        typer.echo(f"erro: não consegui gravar {saida} ({erro})", err=True)
        raise typer.Exit(1) from erro
    typer.echo(f"Tabela de {len(execucoes)} execuções em {saida}")


@app.command("calibrar-corte")
def calibrar_corte(
    diretorios: Annotated[
        list[Path],
        typer.Argument(
            help="Diretórios de resultados do `avaliar` de uma mesma Indexação, sem corte"
            " (CORTE_DISTANCIA=2)"
        ),
    ],
    saida: Annotated[
        Path | None, typer.Option(help="Grava o relatório neste arquivo, em vez de mostrá-lo")
    ] = None,
) -> None:
    """Simula cortes de similaridade sobre as distâncias gravadas, sem o banco e sem o LLM.

    Junta as Perguntas das execuções (cada uma uma vez) e mostra a distribuição por Tipo de
    pergunta e o que cada regra barraria. Conceito em docs/conceitos/corte-de-similaridade.md.
    """
    try:
        execucoes = [(d.resolve().name, ler_execucao(d)) for d in diretorios]
        relatorio = relatorio_de_calibracao(execucoes)
    except (ResultadoIlegivel, CalibracaoImpossivel) as erro:
        typer.echo(f"erro: {erro}", err=True)
        raise typer.Exit(1) from erro
    if saida is None:
        typer.echo(relatorio, nl=False)
        return
    try:
        saida.write_text(relatorio, encoding="utf-8", newline="\n")
    except OSError as erro:
        typer.echo(f"erro: não consegui gravar {saida} ({erro})", err=True)
        raise typer.Exit(1) from erro
    typer.echo(f"Calibração de {len(execucoes)} execuções em {saida}")


@app.command("completar-distancias")
def completar_distancias_de_resultado(
    diretorio: Annotated[Path, typer.Argument(help="Diretório de um resultado do `avaliar`")],
    corte: Annotated[
        float,
        typer.Option(
            "--corte",
            help="O CORTE_DISTANCIA que a execução usou (os resultados antigos não o gravavam)",
        ),
    ],
) -> None:
    """Grava as distâncias num resultado antigo, refazendo só a busca (sem o LLM).

    O corte não estava no JSON: quem completa o informa, e o comando confere que ele é
    compatível (a busca de hoje, com esse corte, devolve exatamente os Trechos gravados). Só
    acrescenta campos: nenhum valor já gravado muda.
    """
    configuracao = Configuracao()
    try:
        execucao = ler_execucao(diretorio)
    except ResultadoIlegivel as erro:
        typer.echo(f"erro: {erro}", err=True)
        raise typer.Exit(1) from erro
    if all(r.distancias for r in execucao.coleta.resultados):
        typer.echo(f"{diretorio} já tem as distâncias; nada foi alterado")
        return
    try:
        embedder = _embedder_da_indexacao(configuracao, execucao.coleta.indexacao)
        coleta = _rodar(_completar(configuracao, execucao.coleta, embedder, corte))
        regravar_resultados(diretorio, dataclasses.replace(execucao, coleta=coleta))
    except (
        ModeloAusente,
        ModeloCorrompido,
        TokenizerSemEnchimento,
        AvaliacaoImpossivel,
        RegravacaoAlteraria,
        ResultadoIlegivel,
    ) as erro:
        typer.echo(f"erro: {erro}", err=True)
        raise typer.Exit(1) from erro
    except psycopg.OperationalError as erro:
        _banco_fora(erro)
    typer.echo(
        f"{len(coleta.resultados)} Perguntas com distâncias em {diretorio}: {ARQUIVO_JSON}"
        f" ganhou campos, sem mudar nenhum valor, e {ARQUIVO_MD} foi gerado de novo"
    )
    for r in coleta.resultados:
        if not r.trechos and (distancia := distancia_do_1o(r)) is not None:
            typer.echo(f"  {r.pergunta.id}: barrada pelo corte, 1º Trecho a {distancia:.3f}")


EFS_SEARCH_MEDIDOS = [20, 40, 100, 200, 400, 1000]


@app.command("medir-hnsw")
def medir_indice_hnsw(
    conjunto: Annotated[
        Path | None,
        typer.Option(
            help="Perguntas usadas como consultas (padrão: dados/avaliacao/conjunto-fase-2.yaml)"
        ),
    ] = None,
    indexacao_id: Annotated[
        int | None, typer.Option("--indexacao", help="Indexação medida (padrão: a ativa)")
    ] = None,
    ef_search: Annotated[
        list[int] | None,
        typer.Option(
            "--ef-search",
            help="Um valor por opção; padrão: " + ", ".join(map(str, EFS_SEARCH_MEDIDOS)),
        ),
    ] = None,
    m: Annotated[
        int, typer.Option("--m", min=2, help="Vizinhos por nó do grafo (padrão do pgvector)")
    ] = M,
    ef_construction: Annotated[
        int,
        typer.Option(
            "--ef-construction", min=4, help="Candidatos na construção (padrão do pgvector)"
        ),
    ] = EF_CONSTRUCTION,
    repeticoes: Annotated[int, typer.Option(min=1, help="Rodadas de latência por variante")] = 20,
    resultados: Annotated[
        Path | None,
        typer.Option(help="Onde gravar (padrão: dados/avaliacao/resultados)"),
    ] = None,
) -> None:
    """Mede o índice HNSW contra a busca exata: recall@20 e latência por `ef_search`.

    Não muda o banco: o índice é construído numa transação desfeita no fim (enquanto isso,
    escritas em `trecho` esperam). Ver docs/conceitos/hnsw.md e o ADR 0007.
    """
    configuracao = Configuracao()
    caminho = conjunto or configuracao.diretorio_dados / "avaliacao" / "conjunto-fase-2.yaml"
    efs = sorted(set(ef_search or EFS_SEARCH_MEDIDOS))
    try:
        perguntas = ler_conjunto(caminho)
    except ConjuntoInvalido as erro:
        typer.echo(f"erro no Conjunto de avaliação: {erro}", err=True)
        raise typer.Exit(1) from erro
    if not perguntas:
        typer.echo("erro: o Conjunto não tem Perguntas", err=True)
        raise typer.Exit(1)
    quando = datetime.now().astimezone()
    try:
        indexacao = _rodar(_descrever_indexacao(configuracao, indexacao_id))
    except psycopg.OperationalError as erro:
        _banco_fora(erro)
    if indexacao is None:
        alvo = "ativa" if indexacao_id is None else str(indexacao_id)
        typer.echo(f"erro: não há Indexação {alvo}", err=True)
        raise typer.Exit(1)
    destino = (resultados or configuracao.diretorio_dados / "avaliacao" / "resultados") / (
        nome_do_diretorio(
            quando=quando,
            conjunto=caminho_do_conjunto(caminho.resolve(), RAIZ_REPOSITORIO),
            indexacao=indexacao,
            corte_distancia=None,
            so_recuperacao=False,
            rotulo=f"hnsw-m{m}-efc{ef_construction}",
        )
    )
    try:
        destino_livre(destino.parent, destino.name)
    except ResultadoJaExiste as erro:
        _resultado_ja_existe(erro)
    try:
        validar_medicao(efs, repeticoes, LIMITE_TRECHOS, m, ef_construction, indexacao.dimensao)
    except ValueError as erro:
        typer.echo(f"erro: {erro}", err=True)
        raise typer.Exit(1) from erro
    try:
        embedder = _embedder_da_indexacao(configuracao, indexacao)
    except (ModeloAusente, ModeloCorrompido, TokenizerSemEnchimento, AvaliacaoImpossivel) as erro:
        typer.echo(f"erro: {erro}", err=True)
        raise typer.Exit(1) from erro
    vetores = embedder.vetorizar_perguntas([p.pergunta for p in perguntas])
    try:
        medida, condicoes = _rodar(
            _medir(configuracao, indexacao, vetores, efs, repeticoes, m, ef_construction)
        )
    except ValueError as erro:
        typer.echo(f"erro: {erro}", err=True)
        raise typer.Exit(1) from erro
    except psycopg.OperationalError as erro:
        _banco_fora(erro)
    medicao = MedicaoDoHnsw(
        quando=quando,
        conjunto=caminho_do_conjunto(caminho.resolve(), RAIZ_REPOSITORIO),
        hash_conjunto=hashlib.sha256(caminho.read_bytes()).hexdigest(),
        perguntas=[p.id for p in perguntas],
        indexacao=indexacao,
        limite=LIMITE_TRECHOS,
        repeticoes=repeticoes,
        condicoes=condicoes,
        medida=medida,
    )
    try:
        gravar_medicao(destino, medicao)
    except ResultadoJaExiste as erro:
        _resultado_ja_existe(erro)
    for linha in medida.linhas:
        nome = linha.plano.value
        if linha.ef_search is not None:
            nome += f", ef_search {linha.ef_search}"
        recall = "" if linha.recall_medio is None else f", recall@20 {linha.recall_medio:.3f}"
        typer.echo(
            f"{nome}{recall}, p50 {linha.latencia_p50_ms:.1f} ms,"
            f" p95 {linha.latencia_p95_ms:.1f} ms"
        )
    typer.echo(f"Resultados em {destino}")


async def _medir(
    configuracao: Configuracao,
    indexacao: DescricaoDaIndexacao,
    vetores: Vetores,
    efs: list[int],
    repeticoes: int,
    m: int,
    ef_construction: int,
) -> tuple[MedidaDoBanco, dict[str, str]]:
    async with _conectar(configuracao) as conexao:
        cursor = await conexao.execute(
            "SELECT current_setting('server_version'),"
            " (SELECT extversion FROM pg_extension WHERE extname = 'vector')"
        )
        versao_pg, versao_pgvector = await cursor.fetchone() or ("?", "?")
        medida = await medir_hnsw(
            conexao, indexacao.ativa, vetores, efs, repeticoes, LIMITE_TRECHOS, m, ef_construction
        )
    condicoes = {
        "CPUs do cliente": str(os.cpu_count()),
        "sistema do cliente": platform.platform(),
        "PostgreSQL": str(versao_pg),
        "pgvector": str(versao_pgvector),
    }
    return medida, condicoes


@asynccontextmanager
async def _conectar(configuracao: Configuracao) -> AsyncIterator[psycopg.AsyncConnection]:
    """Conexão do banco da CLI, com o adaptador do pgvector registrado."""
    async with await psycopg.AsyncConnection.connect(
        configuracao.database_url, autocommit=True
    ) as conexao:
        await register_vector_async(conexao)
        yield conexao


async def _descrever_indexacao(
    configuracao: Configuracao, indexacao_id: int | None
) -> DescricaoDaIndexacao | None:
    """A Indexação `indexacao_id` ou, sem ele, a ativa."""
    async with _conectar(configuracao) as conexao:
        if indexacao_id is None:
            return await descrever_indexacao_ativa(conexao)
        return await descrever_indexacao(conexao, indexacao_id)


async def _completar(
    configuracao: Configuracao, coleta: Coleta, embedder: Embedder, corte: float
) -> Coleta:
    async with _conectar(configuracao) as conexao:
        return await completar_distancias(conexao, coleta, embedder, corte_distancia=corte)


async def _coletar(
    configuracao: Configuracao,
    perguntas: list[PerguntaDeAvaliacao],
    embedder: Embedder,
    so_recuperacao: bool,
    indexacao_id: int | None,
    prompt: str = PROMPT_PADRAO,
    busca: Busca = Busca.VETORIAL,
    reescrita: Reescrita | None = None,
    reranking: Reranking | None = None,
    *,
    llm_por_api: ModeloDeLLM | None = None,
    corte_distancia: float | None = None,
    ja_coletados: Sequence[ResultadoColetado] = (),
    ao_coletar: Callable[[Coleta], object] | None = None,
) -> Coleta:
    # Um LLM só, para a reescrita e para a Resposta: as mesmas opções, sem recarregar o modelo.
    llm: OllamaLLM | LLMPorAPI | None = None
    if not so_recuperacao or reescrita is not None:
        llm = (
            criar_llm(configuracao)
            if llm_por_api is None
            else criar_llm_por_api(configuracao, llm_por_api)
        )
    try:
        async with _conectar(configuracao) as conexao:
            return await coletar(
                conexao,
                perguntas,
                embedder,
                None if so_recuperacao else llm,
                montar=functools.partial(montar_prompt, prompt=prompt),
                corte_distancia=configuracao.corte_distancia
                if corte_distancia is None
                else corte_distancia,
                indexacao_id=indexacao_id,
                busca=busca,
                reescrita=reescrita,
                llm_da_reescrita=llm,
                reranking=reranking,
                ja_coletados=ja_coletados,
                ao_coletar=ao_coletar,
            )
    finally:
        if llm is not None:
            await llm.fechar()


def _rodar[T](corrotina: Coroutine[Any, Any, T]) -> T:
    # psycopg assíncrono não funciona com o ProactorEventLoop padrão do Windows.
    if sys.platform == "win32":
        return asyncio.run(corrotina, loop_factory=asyncio.SelectorEventLoop)
    return asyncio.run(corrotina)


if __name__ == "__main__":
    app()
