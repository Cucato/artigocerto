"""CLI do ArtigoCerto: `python -m artigocerto --help`."""

from datetime import date
from pathlib import Path
from typing import Annotated

import psycopg
import typer

from artigocerto.config import Configuracao
from artigocerto.normas.carga import carregar_acervo
from artigocerto.normas.cliente import ClienteNormasLegBr, UrnInexistente
from artigocerto.normas.ingestao import (
    RespostaBrutaAusente,
    baixar_respostas_brutas,
    ingerir_norma,
)
from artigocerto.normas.manifesto import ler_manifesto
from artigocerto.normas.metadados import NormaSemTextoVigente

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
    entradas = [
        e
        for e in ler_manifesto(diretorio / "normas.yaml")
        if apelido is None or e.apelido == apelido
    ]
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
        NormaSemTextoVigente,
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
    with psycopg.connect(configuracao.database_url) as conexao:
        carregadas = carregar_acervo(conexao, diretorio / "snapshot")
    typer.echo(f"Acervo carregado: {', '.join(carregadas) or 'nenhuma Norma'}")


if __name__ == "__main__":
    app()
