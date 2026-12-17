"""Busca exata por distância de cosseno (issue #6), contra o PostgreSQL real.

O chunking é o falso `um_trecho_por_artigo` (o v1 é a issue #5) e os vetores vêm do
`VetorizadorFalso`; o que se testa aqui é a consulta, não a qualidade dos embeddings.
"""

from collections.abc import Callable
from dataclasses import replace

import numpy as np
import psycopg
import pytest
from pgvector.psycopg import register_vector, register_vector_async
from psycopg import sql

from artigocerto.busca.chunking import ArtigoParaChunking, TrechoNovo
from artigocerto.busca.consultas import (
    IndexacaoAtiva,
    TrechoSimilar,
    buscar_similares,
    comando_do_indice_hnsw,
    consulta_de_similares,
    nome_do_indice_hnsw,
)
from artigocerto.busca.embedding import Vetores, Vetorizador
from artigocerto.busca.indexacao import indexar
from tests.apoio import VetorizadorFalso
from tests.test_indexacao import um_trecho_por_artigo

PERGUNTA = np.array([0.1, 0.7, 0.2, 0.5], dtype=np.float32) / np.float32(
    np.linalg.norm([0.1, 0.7, 0.2, 0.5])
)


class VetorizadorDe3Dimensoes(VetorizadorFalso):
    """Outro "modelo", com outra dimensão: as duas Indexações convivem na mesma coluna."""

    identidade = replace(VetorizadorFalso.identidade, modelo="falso-3d", dimensao=3)

    @staticmethod
    def _vetores(textos: list[str]) -> Vetores:
        vetores = VetorizadorFalso._vetores(textos)[:, :3]
        return vetores / np.linalg.norm(vetores, axis=1, keepdims=True)


def _indexar(
    url: str,
    vetorizador: Vetorizador | None = None,
    dividir: Callable[..., list[TrechoNovo]] = um_trecho_por_artigo,
) -> IndexacaoAtiva:
    vetorizador = vetorizador or VetorizadorFalso()
    with psycopg.connect(url, autocommit=True) as conexao:
        relatorio = indexar(conexao, vetorizador, dividir)
    return IndexacaoAtiva(relatorio.indexacao_id, vetorizador.identidade.dimensao)


def _embeddings(url: str, indexacao: IndexacaoAtiva) -> dict[int, Vetores]:
    with psycopg.connect(url) as conexao:
        register_vector(conexao)
        linhas = conexao.execute(
            "SELECT id, embedding FROM trecho WHERE indexacao_id = %s", (indexacao.id,)
        ).fetchall()
    return {trecho_id: embedding.to_numpy() for trecho_id, embedding in linhas}


async def _buscar(
    url: str, indexacao: IndexacaoAtiva, vetor: Vetores, limite: int = 20
) -> list[TrechoSimilar]:
    async with await psycopg.AsyncConnection.connect(url) as conexao:
        await register_vector_async(conexao)
        return await buscar_similares(conexao, indexacao, vetor, limite)


def _distancia_de_cosseno(a: Vetores, b: Vetores) -> float:
    return 1 - float(a @ b) / float(np.linalg.norm(a) * np.linalg.norm(b))


@pytest.mark.anyio
async def test_devolve_os_20_mais_proximos_do_mais_proximo_ao_mais_distante(
    banco_com_acervo: str,
) -> None:
    indexacao = _indexar(banco_com_acervo)
    embeddings = _embeddings(banco_com_acervo, indexacao)

    similares = await _buscar(banco_com_acervo, indexacao, PERGUNTA)

    todas = sorted(_distancia_de_cosseno(e, PERGUNTA) for e in embeddings.values())
    distancias = [s.distancia for s in similares]
    assert len(embeddings) > 20
    assert distancias == sorted(distancias)
    assert distancias == pytest.approx(todas[:20], abs=1e-6)
    assert [_distancia_de_cosseno(embeddings[s.trecho_id], PERGUNTA) for s in similares] == (
        pytest.approx(distancias, abs=1e-6)
    )


@pytest.mark.anyio
async def test_trecho_identico_a_pergunta_vem_primeiro_com_distancia_zero(
    banco_com_acervo: str,
) -> None:
    indexacao = _indexar(banco_com_acervo)
    with psycopg.connect(banco_com_acervo) as conexao:
        register_vector(conexao)
        (trecho_id, embedding) = conexao.execute(  # type: ignore[misc]
            "SELECT t.id, t.embedding FROM trecho t JOIN dispositivo a ON a.id = t.artigo_id"
            " WHERE t.indexacao_id = %s AND a.id_local = 'art49'"
            " AND a.norma_id = (SELECT id FROM norma WHERE slug = 'cdc')",
            (indexacao.id,),
        ).fetchone()

    primeiro, segundo, *_ = await _buscar(banco_com_acervo, indexacao, embedding.to_numpy())

    assert primeiro.trecho_id == trecho_id
    assert primeiro.distancia == pytest.approx(0, abs=1e-6)
    assert segundo.distancia > primeiro.distancia


@pytest.mark.anyio
async def test_so_devolve_trechos_da_indexacao_pedida(banco_com_acervo: str) -> None:
    pedida = _indexar(banco_com_acervo)
    # Mesmo vetorizador: a outra Indexação tem os mesmos vetores, empataria com a pedida.
    _indexar(banco_com_acervo)
    _indexar(banco_com_acervo, VetorizadorDe3Dimensoes())

    similares = await _buscar(banco_com_acervo, pedida, PERGUNTA, limite=10_000)

    assert {s.trecho_id for s in similares} == set(_embeddings(banco_com_acervo, pedida))


@pytest.mark.anyio
async def test_cada_indexacao_e_consultada_na_sua_propria_dimensao(banco_com_acervo: str) -> None:
    de_4 = _indexar(banco_com_acervo)
    de_3 = _indexar(banco_com_acervo, VetorizadorDe3Dimensoes())
    pergunta_de_3 = PERGUNTA[:3] / np.linalg.norm(PERGUNTA[:3])

    similares_de_4 = await _buscar(banco_com_acervo, de_4, PERGUNTA)
    similares_de_3 = await _buscar(banco_com_acervo, de_3, pergunta_de_3)

    assert {s.trecho_id for s in similares_de_4} <= set(_embeddings(banco_com_acervo, de_4))
    assert {s.trecho_id for s in similares_de_3} <= set(_embeddings(banco_com_acervo, de_3))
    assert len(similares_de_4) == len(similares_de_3) == 20


@pytest.mark.anyio
async def test_a_consulta_usa_o_indice_hnsw_parcial_quando_ele_existe(
    banco_com_acervo: str,
) -> None:
    indexacao = _indexar(banco_com_acervo)
    async with await psycopg.AsyncConnection.connect(banco_com_acervo) as conexao:
        await register_vector_async(conexao)
        async with conexao.transaction(force_rollback=True):
            # O índice que o `medir-hnsw` constrói (ADR 0007): parcial, com o cast.
            await conexao.execute(comando_do_indice_hnsw(indexacao, m=16, ef_construction=64))
            # Com poucos Trechos, o planejador prefere ordenar tudo: sem o Sort, sobra o índice.
            await conexao.execute("SET LOCAL enable_sort = off")
            cursor = await conexao.execute(
                sql.SQL("EXPLAIN ") + consulta_de_similares(indexacao),
                {"pergunta": PERGUNTA, "limite": 20},
            )
            plano = "\n".join(str(linha[0]) for linha in await cursor.fetchall())
            await conexao.execute("SET LOCAL hnsw.ef_search = 3")
            # Com a varredura iterativa (pgvector 0.8), o índice passaria de `ef_search`.
            await conexao.execute("SET LOCAL hnsw.iterative_scan = off")
            similares = await buscar_similares(conexao, indexacao, PERGUNTA, 20)

    assert f"Index Scan using {nome_do_indice_hnsw(indexacao.id)}" in plano
    # Pelo HNSW, a busca devolve no máximo `ef_search` Trechos: só 3 prova que o índice serviu.
    # Se a expressão da consulta fosse outra, o PostgreSQL o ignoraria e devolveria 20.
    assert len(similares) == 3


def _plano_generico(conexao: psycopg.Connection, consulta: str, argumentos: str) -> str:
    """O plano genérico de uma consulta preparada, como o de uma consulta repetida na API."""
    conexao.execute("DEALLOCATE ALL")
    conexao.execute(f"PREPARE similares AS {consulta}")
    conexao.execute("SET LOCAL plan_cache_mode = force_generic_plan")
    linhas = conexao.execute(f"EXPLAIN EXECUTE similares({argumentos})").fetchall()
    return "\n".join(str(linha[0]) for linha in linhas)


def test_no_plano_generico_so_o_filtro_literal_casa_com_o_indice_parcial(
    banco_com_acervo: str,
) -> None:
    """Por que o id da Indexação entra na consulta como literal, e não como parâmetro.

    Uma consulta repetida vira consulta preparada, e o PostgreSQL pode planejá-la uma vez só,
    sem olhar os valores (plano genérico). Aí `indexacao_id = $3` não prova que o Trecho é da
    Indexação do índice parcial, e o índice fica de fora.
    """
    indexacao = _indexar(banco_com_acervo)
    vetor = sql.Literal("[" + ",".join(str(float(x)) for x in PERGUNTA) + "]")
    with psycopg.connect(banco_com_acervo) as conexao, conexao.transaction(force_rollback=True):
        conexao.execute(comando_do_indice_hnsw(indexacao, m=16, ef_construction=64))
        conexao.execute("SET LOCAL enable_sort = off")
        da_api = (
            consulta_de_similares(indexacao)
            .as_string(conexao)
            .replace("%(pergunta)s", "$1::vector")
            .replace("%(limite)s", "$2::int")
        )
        com_parametro = da_api.replace(f"indexacao_id = {indexacao.id}", "indexacao_id = $3")
        argumentos = vetor.as_string(conexao) + ", 20"

        plano_da_api = _plano_generico(conexao, da_api, argumentos)
        plano_com_parametro = _plano_generico(
            conexao, com_parametro, f"{argumentos}, {indexacao.id}"
        )

    indice = nome_do_indice_hnsw(indexacao.id)
    assert f"Index Scan using {indice}" in plano_da_api
    assert indice not in plano_com_parametro
    assert "Sort" in plano_com_parametro


@pytest.mark.anyio
async def test_respeita_o_limite(banco_com_acervo: str) -> None:
    indexacao = _indexar(banco_com_acervo)

    cinco = await _buscar(banco_com_acervo, indexacao, PERGUNTA, limite=5)
    vinte = await _buscar(banco_com_acervo, indexacao, PERGUNTA)

    assert cinco == vinte[:5]


@pytest.mark.anyio
@pytest.mark.parametrize(
    "vetor",
    [PERGUNTA[:3], PERGUNTA.reshape(1, 4)],
    ids=["outra dimensao", "matriz de uma linha"],
)
async def test_vetor_que_nao_e_da_dimensao_da_indexacao_e_rejeitado(
    banco_com_acervo: str, vetor: Vetores
) -> None:
    indexacao = _indexar(banco_com_acervo)

    with pytest.raises(ValueError, match="dimensão 4"):
        await _buscar(banco_com_acervo, indexacao, vetor)


def _so_arts_48_e_49_do_cdc(artigo: ArtigoParaChunking, *args: object) -> list[TrechoNovo]:
    if artigo.norma_apelido != "CDC" or artigo.artigo.id_local not in {"art48", "art49"}:
        return []
    return um_trecho_por_artigo(artigo, *args)  # type: ignore[arg-type]


@pytest.mark.anyio
async def test_com_menos_trechos_que_o_limite_devolve_os_que_houver(
    banco_com_acervo: str,
) -> None:
    indexacao = _indexar(banco_com_acervo, dividir=_so_arts_48_e_49_do_cdc)

    similares = await _buscar(banco_com_acervo, indexacao, PERGUNTA)

    assert {s.trecho_id for s in similares} == set(_embeddings(banco_com_acervo, indexacao))
    assert len(similares) == 2


@pytest.mark.anyio
async def test_indexacao_sem_trechos_devolve_lista_vazia(banco_com_acervo: str) -> None:
    indexacao = _indexar(banco_com_acervo, dividir=lambda *_: [])

    assert await _buscar(banco_com_acervo, indexacao, PERGUNTA) == []


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"
