"""CLI do ArtigoCerto: `python -m artigocerto --help`."""

import asyncio
import hashlib
import sys
from collections.abc import Coroutine
from datetime import date, datetime
from pathlib import Path
from typing import Annotated, Any

import httpx2
import psycopg
import typer
from pgvector.psycopg import register_vector_async

from artigocerto.avaliacao.coleta import AvaliacaoImpossivel, Coleta, coletar
from artigocerto.avaliacao.conjunto import ConjuntoInvalido, PerguntaDeAvaliacao, ler_conjunto
from artigocerto.avaliacao.metricas import calcular_metricas
from artigocerto.avaliacao.relatorio import (
    ROTULO,
    Execucao,
    ResultadoJaExiste,
    caminho_do_conjunto,
    gravar_resultados,
)
from artigocerto.busca.cache_embeddings import VetorizadorComCache
from artigocerto.busca.embedding import (
    Embedder,
    GrafoInesperado,
    ModeloAusente,
    ModeloCorrompido,
    Vetorizador,
    baixar_modelo,
)
from artigocerto.busca.indexacao import TrechoInvalido, indexar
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
from artigocerto.resposta.llm import SaidaInvalidaDoLLM, criar_llm

app = typer.Typer(no_args_is_help=True, add_completion=False)

OpcaoDados = Annotated[
    Path | None, typer.Option("--dados", help="Diretório de dados (padrão: dados/ na raiz)")
]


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
def baixar_modelo_de_embedding() -> None:
    """Baixa o EmbeddingGemma ONNX int8 na revisão fixada e confere os hashes."""
    destino = Configuracao().diretorio_modelo
    try:
        baixados = baixar_modelo(destino)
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
) -> None:
    """Gera os Trechos do Acervo, calcula os embeddings e ativa a nova Indexação."""
    configuracao = Configuracao()
    cache = None
    try:
        vetorizador: Vetorizador = Embedder(configuracao.diretorio_modelo)
        if cache_embeddings is not None:
            vetorizador = cache = VetorizadorComCache(vetorizador, cache_embeddings)
        with psycopg.connect(configuracao.database_url, autocommit=True) as conexao:
            relatorio = indexar(
                conexao,
                vetorizador,
                limite_artigo=configuracao.limite_artigo_tokens,
                tamanho_janela=configuracao.tamanho_janela_tokens,
            )
    except (ModeloAusente, ModeloCorrompido, NotImplementedError) as erro:
        typer.echo(f"erro: {erro}", err=True)
        raise typer.Exit(1) from erro
    except TrechoInvalido as erro:
        typer.echo(f"erro: o chunking devolveu um Trecho inválido: {erro}", err=True)
        raise typer.Exit(1) from erro
    typer.echo(
        f"Indexação {relatorio.indexacao_id} ativa: "
        f"{relatorio.trechos} Trechos de {relatorio.artigos} artigos"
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
) -> None:
    """Roda o Conjunto de avaliação pela Indexação ativa e grava JSON e tabela Markdown."""
    if rotulo is not None and not ROTULO.fullmatch(rotulo):
        raise typer.BadParameter(
            "use minúsculas, números e hífens (ex.: prompt-44)", param_hint="--rotulo"
        )
    configuracao = Configuracao()
    caminho = conjunto or configuracao.diretorio_dados / "avaliacao" / "fumaca.yaml"
    try:
        perguntas = ler_conjunto(caminho)
    except ConjuntoInvalido as erro:
        typer.echo(f"erro no Conjunto de avaliação: {erro}", err=True)
        raise typer.Exit(1) from erro
    # Antes da coleta, que no modo completo leva minutos: o hash descreve o Conjunto avaliado,
    # mesmo que alguém edite o arquivo enquanto o LLM responde.
    hash_conjunto = hashlib.sha256(caminho.read_bytes()).hexdigest()
    try:
        embedder = Embedder(configuracao.diretorio_modelo)
        coleta = _rodar(_coletar(configuracao, perguntas, embedder, so_recuperacao))
    except (
        ModeloAusente,
        ModeloCorrompido,
        AvaliacaoImpossivel,
        SaidaInvalidaDoLLM,
        NotImplementedError,
    ) as erro:
        typer.echo(f"erro: {erro}", err=True)
        raise typer.Exit(1) from erro
    except httpx2.HTTPError as erro:
        typer.echo(f"erro: o LLM não respondeu ({erro}); o Ollama está rodando?", err=True)
        raise typer.Exit(1) from erro
    execucao = Execucao(
        quando=datetime.now().astimezone(),
        conjunto=caminho_do_conjunto(caminho.resolve(), RAIZ_REPOSITORIO),
        hash_conjunto=hash_conjunto,
        modelo_llm=None if so_recuperacao else configuracao.modelo_llm,
        coleta=coleta,
        metricas=calcular_metricas(coleta.resultados),
        rotulo=rotulo,
    )
    try:
        destino = gravar_resultados(
            resultados or configuracao.diretorio_dados / "avaliacao" / "resultados", execucao
        )
    except ResultadoJaExiste as erro:
        typer.echo(
            f"erro: já existe um resultado em {erro}; nada foi gravado. Rode de novo com"
            " --rotulo (ex.: --rotulo prompt-44) para gravar ao lado.",
            err=True,
        )
        raise typer.Exit(1) from erro
    typer.echo(f"{len(coleta.resultados)} Perguntas avaliadas; resultados em {destino}")


async def _coletar(
    configuracao: Configuracao,
    perguntas: list[PerguntaDeAvaliacao],
    embedder: Embedder,
    so_recuperacao: bool,
) -> Coleta:
    llm = None if so_recuperacao else criar_llm(configuracao)
    try:
        async with await psycopg.AsyncConnection.connect(
            configuracao.database_url, autocommit=True
        ) as conexao:
            await register_vector_async(conexao)
            return await coletar(
                conexao, perguntas, embedder, llm, corte_distancia=configuracao.corte_distancia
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
