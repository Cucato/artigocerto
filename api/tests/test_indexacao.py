"""Fiação do `indexar` (com chunking falso, o v1 e as estratégias da #70) e a hidratação."""

from pathlib import Path

import psycopg
import pytest
from click import unstyle
from typer.testing import CliRunner

from artigocerto.__main__ import app
from artigocerto.busca.chunking import (
    ArtigoParaChunking,
    ChunkingIngenuo,
    ChunkingPorArtigo,
    TrechoNovo,
)
from artigocerto.busca.consultas import (
    TrechoSimilar,
    hidratar_trechos,
    obter_indexacao_ativa,
)
from artigocerto.busca.indexacao import TrechoInvalido, indexar
from tests.apoio import (
    VetorizadorFalso,
    carregar,
    ingerir_sem_rede,
    preparar_dados,
    um_trecho_por_artigo,
)


def test_indexar_cria_indexacao_ativa_com_identidade_do_modelo(banco_com_acervo: str) -> None:
    with psycopg.connect(banco_com_acervo, autocommit=True) as conexao:
        relatorio = indexar(conexao, VetorizadorFalso(), um_trecho_por_artigo)
        linha = conexao.execute(
            "SELECT modelo, runtime, hash_modelo, prompt_pergunta, prompt_trecho, dimensao,"
            " estrategia_chunking, parametros, ativa FROM indexacao WHERE id = %s",
            (relatorio.indexacao_id,),
        ).fetchone()

    assert linha == (
        "falso",
        "nenhum",
        "0" * 64,
        "pergunta: ",
        "trecho: ",
        4,
        "v1",
        {"limite_artigo": 800, "tamanho_janela": 400},
        True,
    )


def test_indexar_gera_um_trecho_por_artigo_vigente_ligado_aos_dispositivos(
    banco_com_acervo: str,
) -> None:
    with psycopg.connect(banco_com_acervo, autocommit=True) as conexao:
        relatorio = indexar(conexao, VetorizadorFalso(), um_trecho_por_artigo)
        artigos_vigentes = conexao.execute(
            "SELECT count(*) FROM dispositivo WHERE tipo = 'artigo' AND situacao = 'vigente'"
        ).fetchone()
        ligacoes_do_49 = conexao.execute(
            """
            SELECT array_agg(d.id_local ORDER BY d.ordem)
            FROM trecho t
            JOIN trecho_dispositivo td ON td.trecho_id = t.id
            JOIN dispositivo d ON d.id = td.dispositivo_id
            JOIN dispositivo a ON a.id = t.artigo_id
            WHERE t.indexacao_id = %s AND a.id_local = 'art49'
            """,
            (relatorio.indexacao_id,),
        ).fetchone()
        dimensoes = conexao.execute(
            "SELECT DISTINCT vector_dims(embedding) FROM trecho WHERE indexacao_id = %s",
            (relatorio.indexacao_id,),
        ).fetchall()

    assert (relatorio.trechos,) == artigos_vigentes
    assert ligacoes_do_49 == (["art49_cpt", "art49_par1u"],)
    assert dimensoes == [(4,)]


def test_nova_indexacao_desativa_a_anterior(banco_com_acervo: str) -> None:
    with psycopg.connect(banco_com_acervo, autocommit=True) as conexao:
        primeira = indexar(conexao, VetorizadorFalso(), um_trecho_por_artigo)
        segunda = indexar(conexao, VetorizadorFalso(), um_trecho_por_artigo)
        ativas = conexao.execute("SELECT id FROM indexacao WHERE ativa").fetchall()
        trechos_da_primeira = conexao.execute(
            "SELECT count(*) FROM trecho WHERE indexacao_id = %s", (primeira.indexacao_id,)
        ).fetchone()

    assert ativas == [(segunda.indexacao_id,)]
    assert trechos_da_primeira == (primeira.trechos,)


def test_indexacao_sem_ativar_fica_ao_lado_da_ativa(banco_com_acervo: str) -> None:
    # A comparação de modelos (#69) cria Indexações sem trocar a que responde na API.
    with psycopg.connect(banco_com_acervo, autocommit=True) as conexao:
        ativa = indexar(conexao, VetorizadorFalso(), um_trecho_por_artigo)
        experimento = indexar(conexao, VetorizadorFalso(), um_trecho_por_artigo, ativar=False)
        ativas = conexao.execute("SELECT id FROM indexacao WHERE ativa").fetchall()
        trechos = conexao.execute(
            "SELECT count(*) FROM trecho WHERE indexacao_id = %s", (experimento.indexacao_id,)
        ).fetchone()

    assert ativas == [(ativa.indexacao_id,)]
    assert trechos == (experimento.trechos,)


def test_trecho_com_dispositivo_de_outro_artigo_e_rejeitado(banco_com_acervo: str) -> None:
    def invasor(artigo: ArtigoParaChunking, *_: object) -> list[TrechoNovo]:
        return [TrechoNovo("texto", ("art999_cpt",))]

    with psycopg.connect(banco_com_acervo, autocommit=True) as conexao:
        antes = conexao.execute("SELECT count(*) FROM indexacao").fetchone()
        with pytest.raises(TrechoInvalido, match="Dispositivos de fora"):
            indexar(conexao, VetorizadorFalso(), invasor)
        depois = conexao.execute("SELECT count(*) FROM indexacao").fetchone()

    assert depois == antes


@pytest.mark.anyio
async def test_hidratar_monta_trechos_com_ids_citaveis_e_ordem(banco_com_acervo: str) -> None:
    with psycopg.connect(banco_com_acervo, autocommit=True) as conexao:
        relatorio = indexar(conexao, VetorizadorFalso(), um_trecho_por_artigo)
        (trecho_id,) = conexao.execute(  # type: ignore[misc]
            "SELECT t.id FROM trecho t JOIN dispositivo a ON a.id = t.artigo_id"
            " WHERE t.indexacao_id = %s AND a.id_local = 'art49'",
            (relatorio.indexacao_id,),
        ).fetchone()

    async with await psycopg.AsyncConnection.connect(banco_com_acervo) as conexao_async:
        ativa = await obter_indexacao_ativa(conexao_async)
        (trecho,) = await hidratar_trechos(conexao_async, [TrechoSimilar(trecho_id, 0.25)])

    assert ativa is not None and ativa.id == relatorio.indexacao_id and ativa.dimensao == 4
    assert trecho.norma_nome_oficial == "Lei nº 8.078, de 11 de setembro de 1990"
    assert trecho.artigo_id_citavel == "cdc:art49"
    assert trecho.artigo_rotulo == "Art. 49."
    assert trecho.distancia == 0.25
    assert [(d.id_citavel, d.tipo, d.rotulo) for d in trecho.dispositivos] == [
        ("cdc:art49_cpt", "caput", "caput"),
        ("cdc:art49_par1u", "paragrafo", "Parágrafo único."),
    ]
    assert trecho.dispositivos[0].ordem < trecho.dispositivos[1].ordem


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


def test_indexar_exige_conexao_em_autocommit(banco_com_acervo: str) -> None:
    with (
        psycopg.connect(banco_com_acervo) as conexao,
        pytest.raises(ValueError, match="autocommit"),
    ):
        indexar(conexao, VetorizadorFalso(), um_trecho_por_artigo)


def test_artigo_nao_pode_ser_dispositivo_coberto(banco_com_acervo: str) -> None:
    def cobre_o_artigo(artigo: ArtigoParaChunking, *_: object) -> list[TrechoNovo]:
        return [TrechoNovo("texto", (artigo.artigo.id_local,))]

    with (
        psycopg.connect(banco_com_acervo, autocommit=True) as conexao,
        pytest.raises(TrechoInvalido, match="Dispositivos de fora"),
    ):
        indexar(conexao, VetorizadorFalso(), cobre_o_artigo)


def test_chunking_recebe_apelido_nome_oficial_e_dispositivos_em_ordem(
    banco_com_acervo: str,
) -> None:
    recebidos: list[ArtigoParaChunking] = []

    def espiao(artigo: ArtigoParaChunking, *args: object) -> list[TrechoNovo]:
        recebidos.append(artigo)
        return um_trecho_por_artigo(artigo, *args)  # type: ignore[arg-type]

    with psycopg.connect(banco_com_acervo, autocommit=True) as conexao:
        indexar(conexao, VetorizadorFalso(), espiao)

    art49 = next(a for a in recebidos if a.artigo.id_local == "art49")
    assert art49.norma_apelido == "CDC"
    assert art49.norma_nome_oficial == "Lei nº 8.078, de 11 de setembro de 1990"
    assert [d.id_local for d in art49.dispositivos] == ["art49_cpt", "art49_par1u"]
    assert all(d.situacao.value == "vigente" for a in recebidos for d in a.dispositivos)


def test_recarregar_o_acervo_preserva_os_trechos(banco_com_acervo: str, tmp_path: Path) -> None:
    (tmp_path / "de-novo").mkdir()
    dados = preparar_dados(tmp_path / "de-novo")
    ingerir_sem_rede(dados)
    with psycopg.connect(banco_com_acervo, autocommit=True) as conexao:
        relatorio = indexar(conexao, VetorizadorFalso(), um_trecho_por_artigo)
        recargas = carregar(conexao, dados)
        trechos = conexao.execute(
            "SELECT count(*) FROM trecho WHERE indexacao_id = %s", (relatorio.indexacao_id,)
        ).fetchone()

    assert trechos == (relatorio.trechos,)
    assert all(r.alterados == 0 and not r.indexacoes_desatualizadas for r in recargas)


def test_texto_alterado_na_recarga_avisa_que_a_indexacao_ficou_desatualizada(
    banco_com_acervo: str, tmp_path: Path
) -> None:
    (tmp_path / "alterado").mkdir()
    dados = preparar_dados(tmp_path / "alterado")
    ingerir_sem_rede(dados)
    arquivo = dados / "snapshot" / "cdc.dispositivos.jsonl"
    arquivo.write_text(
        arquivo.read_text("utf-8").replace("no prazo de 7 dias", "no prazo de 14 dias"),
        encoding="utf-8",
    )
    with psycopg.connect(banco_com_acervo, autocommit=True) as conexao:
        relatorio = indexar(conexao, VetorizadorFalso(), um_trecho_por_artigo)
        recargas = carregar(conexao, dados)
        trechos = conexao.execute(
            "SELECT count(*) FROM trecho WHERE indexacao_id = %s", (relatorio.indexacao_id,)
        ).fetchone()

    cdc = next(r for r in recargas if r.apelido == "CDC")
    assert cdc.alterados == 1
    assert cdc.indexacoes_desatualizadas
    assert trechos == (relatorio.trechos,)


def test_indexacao_inclui_todas_as_normas_do_acervo(banco_com_acervo: str) -> None:
    with psycopg.connect(banco_com_acervo, autocommit=True) as conexao:
        relatorio = indexar(conexao, VetorizadorFalso(), um_trecho_por_artigo)
        normas = conexao.execute(
            """
            SELECT DISTINCT n.slug FROM trecho t
            JOIN dispositivo a ON a.id = t.artigo_id JOIN norma n ON n.id = a.norma_id
            WHERE t.indexacao_id = %s ORDER BY n.slug
            """,
            (relatorio.indexacao_id,),
        ).fetchall()

    assert normas == [
        ("bem-de-familia",),
        ("cdc",),
        ("clt",),
        ("codigo-civil",),
        ("comercio-eletronico",),
        ("inquilinato",),
        ("lgpd",),
        ("maria-da-penha",),
        ("sac",),
    ]


def test_indexar_com_o_chunking_v1_grava_o_cabecalho_e_um_trecho_por_artigo(
    banco_com_acervo: str,
) -> None:
    with psycopg.connect(banco_com_acervo, autocommit=True) as conexao:
        relatorio = indexar(conexao, VetorizadorFalso())
        (texto_do_49,) = conexao.execute(  # type: ignore[misc]
            "SELECT t.texto FROM trecho t JOIN dispositivo a ON a.id = t.artigo_id"
            " JOIN norma n ON n.id = a.norma_id"
            " WHERE t.indexacao_id = %s AND n.slug = 'cdc' AND a.id_local = 'art49'",
            (relatorio.indexacao_id,),
        ).fetchone()

    assert relatorio.trechos == relatorio.artigos
    assert texto_do_49.splitlines()[0] == (
        "Lei nº 8.078, de 11 de setembro de 1990 (CDC) › TÍTULO I - DOS DIREITOS DO CONSUMIDOR"
        " › CAPÍTULO VI - DA PROTEÇÃO CONTRATUAL › Seção I - Disposições Gerais › Art. 49."
    )
    assert texto_do_49.splitlines()[2].startswith("Parágrafo único. Se o consumidor exercitar")


def test_trecho_que_aponta_artigo_de_fora_e_rejeitado(banco_com_acervo: str) -> None:
    def outro_artigo(artigo: ArtigoParaChunking, *_: object) -> list[TrechoNovo]:
        ids = tuple(d.id_local for d in artigo.dispositivos)
        return [TrechoNovo("texto", ids, artigo="art999")]

    with (
        psycopg.connect(banco_com_acervo, autocommit=True) as conexao,
        pytest.raises(TrechoInvalido, match="artigo do Trecho de fora"),
    ):
        indexar(conexao, VetorizadorFalso(), outro_artigo)


def _texto_do_49(conexao: psycopg.Connection, indexacao_id: int) -> str:
    (texto,) = conexao.execute(  # type: ignore[misc]
        "SELECT t.texto FROM trecho t JOIN dispositivo a ON a.id = t.artigo_id"
        " JOIN norma n ON n.id = a.norma_id"
        " WHERE t.indexacao_id = %s AND n.slug = 'cdc' AND a.id_local = 'art49'",
        (indexacao_id,),
    ).fetchone()
    return str(texto)


def _estrategia(conexao: psycopg.Connection, indexacao_id: int) -> tuple[object, ...] | None:
    return conexao.execute(
        "SELECT estrategia_chunking, parametros, ativa FROM indexacao WHERE id = %s",
        (indexacao_id,),
    ).fetchone()


def test_indexar_sem_cabecalho_registra_a_estrategia_e_comeca_pelo_caput(
    banco_com_acervo: str,
) -> None:
    with psycopg.connect(banco_com_acervo, autocommit=True) as conexao:
        relatorio = indexar(
            conexao, VetorizadorFalso(), chunking=ChunkingPorArtigo(cabecalho=False), ativar=False
        )
        estrategia = _estrategia(conexao, relatorio.indexacao_id)
        texto_do_49 = _texto_do_49(conexao, relatorio.indexacao_id)

    assert estrategia == (
        "v1-sem-cabecalho",
        {"limite_artigo": 800, "tamanho_janela": 400},
        False,
    )
    assert texto_do_49.splitlines()[0].startswith("O consumidor pode desistir do contrato")
    assert relatorio.trechos == relatorio.artigos


def test_indexar_ingenuo_corta_cada_norma_em_janelas_de_varios_artigos(
    banco_com_acervo: str,
) -> None:
    with psycopg.connect(banco_com_acervo, autocommit=True) as conexao:
        relatorio = indexar(
            conexao, VetorizadorFalso(), chunking=ChunkingIngenuo(60, 10), ativar=False
        )
        estrategia = _estrategia(conexao, relatorio.indexacao_id)
        por_trecho = conexao.execute(
            """
            SELECT t.id, count(DISTINCT d.artigo), count(DISTINCT d.norma_id),
                   bool_or(d.artigo = a.id_local AND d.norma_id = a.norma_id)
            FROM trecho t
            JOIN dispositivo a ON a.id = t.artigo_id
            JOIN trecho_dispositivo td ON td.trecho_id = t.id
            JOIN dispositivo d ON d.id = td.dispositivo_id
            WHERE t.indexacao_id = %s
            GROUP BY t.id
            """,
            (relatorio.indexacao_id,),
        ).fetchall()
        dispositivos = conexao.execute(
            "SELECT count(DISTINCT td.dispositivo_id) FROM trecho t"
            " JOIN trecho_dispositivo td ON td.trecho_id = t.id WHERE t.indexacao_id = %s",
            (relatorio.indexacao_id,),
        ).fetchone()
        cobriveis = conexao.execute(
            "SELECT count(*) FROM dispositivo d JOIN dispositivo a ON a.norma_id = d.norma_id"
            " AND a.id_local = d.artigo AND a.tipo = 'artigo' AND a.situacao = 'vigente'"
            " WHERE d.situacao = 'vigente' AND d.tipo <> 'artigo'"
        ).fetchone()

    assert estrategia == ("ingenuo", {"tamanho_janela": 60, "sobreposicao": 10}, False)
    assert len(por_trecho) == relatorio.trechos
    # Uma janela junta artigos, nunca Normas, e o artigo dela é um dos que ela cobre.
    assert any(artigos > 1 for _, artigos, _, _ in por_trecho)
    assert all(normas == 1 for _, _, normas, _ in por_trecho)
    assert all(do_artigo for _, _, _, do_artigo in por_trecho)
    # Juntas, as janelas cobrem todo Dispositivo vigente que o v1 cobre.
    assert dispositivos == cobriveis


@pytest.mark.parametrize(
    ("chunking", "mensagem"),
    [
        (ChunkingPorArtigo(cabecalho=False), "só o chunking v1"),
        (ChunkingIngenuo(), "só o chunking v1"),
    ],
)
def test_dividir_falso_so_substitui_o_v1(
    banco_com_acervo: str, chunking: ChunkingPorArtigo | ChunkingIngenuo, mensagem: str
) -> None:
    # Senão a Indexação registraria uma estratégia que não rodou.
    with (
        psycopg.connect(banco_com_acervo, autocommit=True) as conexao,
        pytest.raises(ValueError, match=mensagem),
    ):
        indexar(conexao, VetorizadorFalso(), um_trecho_por_artigo, False, chunking)


def test_indexar_nunca_ativa_o_ingenuo(banco_com_acervo: str) -> None:
    with psycopg.connect(banco_com_acervo, autocommit=True) as conexao:
        antes = conexao.execute("SELECT count(*), max(id) FROM indexacao").fetchone()
        with pytest.raises(ValueError, match="sem ativar"):
            indexar(conexao, VetorizadorFalso(), chunking=ChunkingIngenuo())
        depois = conexao.execute("SELECT count(*), max(id) FROM indexacao").fetchone()

    assert depois == antes


def test_cli_recusa_ativar_o_ingenuo() -> None:
    # O cartão e o prompt supõem um artigo por Trecho: o ingênuo é só a linha de base.
    resultado = CliRunner().invoke(app, ["indexar", "--chunking", "ingenuo"])

    assert resultado.exit_code == 2
    # No GitHub Actions o Typer colore a mensagem e destaca as opções `--...` com códigos ANSI.
    assert "--sem-ativar" in unstyle(resultado.output)


def test_cli_recusa_estrategia_desconhecida() -> None:
    resultado = CliRunner().invoke(app, ["indexar", "--chunking", "v2", "--sem-ativar"])

    assert resultado.exit_code == 2
    assert "v1-sem-cabecalho" in resultado.output
