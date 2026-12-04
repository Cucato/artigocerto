"""CLI do ArtigoCerto: `python -m artigocerto --help`."""

from datetime import date
from pathlib import Path
from typing import Annotated

import psycopg
import typer

from artigocerto.busca.embedding import Embedder, ModeloAusente, ModeloCorrompido, baixar_modelo
from artigocerto.busca.indexacao import TrechoInvalido, indexar
from artigocerto.config import Configuracao
from artigocerto.normas.carga import carregar_acervo
from artigocerto.normas.cliente import ClienteNormasLegBr, UrnInexistente
from artigocerto.normas.ingestao import (
    RespostaBrutaAusente,
    baixar_respostas_brutas,
    ingerir_norma,
)
from artigocerto.normas.manifesto import ManifestoInvalido, ler_manifesto
from artigocerto.normas.metadados import MetadadosInvalidos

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
        NotImplementedError,
    ) as erro:
        typer.echo(f"erro: {erro}", err=True)
        raise typer.Exit(1) from erro
    finally:
        if cliente is not None:
            cliente.fechar()


@app.command()
def carregar(dados: OpcaoDados = None) -> None:
    """Monta o Acervo no banco a partir do snapshot, sem rede."""
    configuracao = Configuracao()
    diretorio = dados or configuracao.diretorio_dados
    with psycopg.connect(configuracao.database_url, autocommit=True) as conexao:
        relatorios = carregar_acervo(conexao, diretorio / "snapshot")
    if not relatorios:
        typer.echo("Acervo carregado: nenhuma Norma no snapshot")
    for r in relatorios:
        typer.echo(
            f"{r.apelido}: {r.dispositivos} Dispositivos "
            f"({r.alterados} alterados, {r.removidos} removidos)"
        )
        if r.indexacoes_desatualizadas:
            typer.echo(f"  aviso: a Indexação ficou desatualizada para {r.apelido}; rode `indexar`")


@app.command("baixar-modelo")
def baixar_modelo_de_embedding() -> None:
    """Baixa o EmbeddingGemma ONNX int8 na revisão fixada e confere os hashes."""
    destino = Configuracao().diretorio_modelo
    try:
        baixados = baixar_modelo(destino)
    except ModeloCorrompido as erro:
        typer.echo(f"erro: {erro}", err=True)
        raise typer.Exit(1) from erro
    typer.echo(f"Modelo em {destino}: {', '.join(baixados) or 'já estava completo'}")


@app.command("indexar")
def indexar_acervo() -> None:
    """Gera os Trechos do Acervo, calcula os embeddings e ativa a nova Indexação."""
    configuracao = Configuracao()
    try:
        embedder = Embedder(configuracao.diretorio_modelo)
        with psycopg.connect(configuracao.database_url, autocommit=True) as conexao:
            relatorio = indexar(
                conexao,
                embedder,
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


if __name__ == "__main__":
    app()
