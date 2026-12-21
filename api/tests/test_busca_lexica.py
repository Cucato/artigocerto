"""Busca léxica e recuperação híbrida (#107), contra o PostgreSQL real.

Os casos são os de docs/conceitos/busca-lexica-e-rrf.md, seções 2, 6 e 7. O chunking é o falso
`um_trecho_por_artigo` e os vetores vêm do `VetorizadorFalso`: o texto dos Trechos é o da lei,
que é o que a busca léxica olha, e as distâncias servem só para conferir o corte.
"""

import numpy as np
import psycopg
import pytest
from pgvector.psycopg import register_vector_async
from psycopg import AsyncConnection

from artigocerto.busca.consultas import (
    IndexacaoAtiva,
    TrechoSimilar,
    buscar_lexicos,
    buscar_similares,
)
from artigocerto.busca.fusao import fundir_por_rrf
from artigocerto.busca.indexacao import indexar
from artigocerto.busca.modelos import Busca
from artigocerto.resposta.fluxo import recuperar
from tests.apoio import VetorizadorFalso, um_trecho_por_artigo

pytestmark = pytest.mark.anyio

SEM_TERMO_DO_ACERVO = "xyzw qwerty blablabla"
SO_PALAVRAS_VAZIAS = "o que ele tem com isso?"
DESISTIR = "Posso desistir do contrato e devolver o produto?"


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture
def indexacao(banco_com_acervo: str) -> IndexacaoAtiva:
    with psycopg.connect(banco_com_acervo, autocommit=True) as conexao:
        relatorio = indexar(conexao, VetorizadorFalso(), um_trecho_por_artigo)
    return IndexacaoAtiva(relatorio.indexacao_id, VetorizadorFalso.identidade.dimensao)


async def conectar(url: str) -> AsyncConnection:
    conexao = await AsyncConnection.connect(url, autocommit=True)
    await register_vector_async(conexao)
    return conexao


async def lexicos(url: str, indexacao: IndexacaoAtiva, pergunta: str) -> list[TrechoSimilar]:
    vetor = VetorizadorFalso().vetorizar_perguntas([pergunta])[0]
    async with await conectar(url) as conexao:
        return await buscar_lexicos(conexao, indexacao, pergunta, vetor, 20)


async def artigos(url: str, similares: list[TrechoSimilar]) -> list[str]:
    """O id citável do artigo de cada Trecho, na ordem da busca."""
    async with await conectar(url) as conexao:
        cursor = await conexao.execute(
            "SELECT t.id, n.slug || ':' || a.id_local FROM trecho t"
            " JOIN dispositivo a ON a.id = t.artigo_id JOIN norma n ON n.id = a.norma_id"
            " WHERE t.id = ANY(%s)",
            ([s.trecho_id for s in similares],),
        )
        por_id = dict(await cursor.fetchall())
    return [por_id[s.trecho_id] for s in similares]


async def test_o_radical_junta_as_flexoes(banco_com_acervo: str, indexacao: IndexacaoAtiva) -> None:
    # "arrependi" não está na lei; "arrependimento" está (CDC, art. 49), e os dois viram `arrepend`.
    achados = await artigos(
        banco_com_acervo, await lexicos(banco_com_acervo, indexacao, "Me arrependi")
    )

    assert "cdc:art49" in achados
    assert "comercio-eletronico:art5" in achados


@pytest.mark.parametrize(
    ("palavras", "lexemas"),
    [
        ("demitido demitir", ["demit"]),
        ("demitido demissão", ["demissã", "demit"]),
        ("despedir despedida", ["desped"]),
        ("depósito caução", ["cauçã", "depósit"]),
    ],
    ids=["flexoes-do-verbo", "verbo-e-substantivo", "despedida", "sinonimos"],
)
async def test_o_que_o_stemmer_do_postgresql_faz(
    banco_com_acervo: str, palavras: str, lexemas: list[str]
) -> None:
    """Os exemplos da seção 2 do conceito: "demitido" e "demissão" ficam com radicais diferentes."""
    async with await conectar(banco_com_acervo) as conexao:
        cursor = await conexao.execute(
            "SELECT tsvector_to_array(to_tsvector('portuguese', %s))", (palavras,)
        )
        (achados,) = await cursor.fetchone()  # type: ignore[misc]

    assert sorted(achados) == lexemas


@pytest.mark.parametrize(
    ("pergunta", "acha_o_bem_de_familia"),
    [("fiança", True), ("fianças", True), ("fiador", False)],
    ids=["a-palavra-da-lei", "o-plural", "o-sinonimo-leigo"],
)
async def test_o_radical_nao_junta_sinonimos(
    banco_com_acervo: str, indexacao: IndexacaoAtiva, pergunta: str, acha_o_bem_de_familia: bool
) -> None:
    """Só o art. 3º da Lei do Bem de Família tem "fiança" nas fixtures, e ninguém tem "fiador"."""
    achados = await artigos(banco_com_acervo, await lexicos(banco_com_acervo, indexacao, pergunta))

    assert ("bem-de-familia:art3" in achados) is acha_o_bem_de_familia


@pytest.mark.parametrize(
    "pergunta", [SEM_TERMO_DO_ACERVO, SO_PALAVRAS_VAZIAS, ""], ids=["sem-termo", "vazias", "nada"]
)
async def test_pergunta_sem_palavra_que_case_devolve_lista_vazia_sem_erro(
    banco_com_acervo: str, indexacao: IndexacaoAtiva, pergunta: str
) -> None:
    assert await lexicos(banco_com_acervo, indexacao, pergunta) == []


async def test_a_distancia_e_a_vetorial(banco_com_acervo: str, indexacao: IndexacaoAtiva) -> None:
    pergunta = DESISTIR
    vetor = VetorizadorFalso().vetorizar_perguntas([pergunta])[0]
    async with await conectar(banco_com_acervo) as conexao:
        achados = await buscar_lexicos(conexao, indexacao, pergunta, vetor, 20)
        todos = await buscar_similares(conexao, indexacao, vetor, 10_000)

    distancias = {s.trecho_id: s.distancia for s in todos}
    assert len(achados) == 20
    assert [s.distancia for s in achados] == pytest.approx(
        [distancias[s.trecho_id] for s in achados], abs=1e-6
    )
    # A ordem é a das palavras, não a da distância.
    assert [s.distancia for s in achados] != sorted(s.distancia for s in achados)


async def test_respeita_o_limite_e_e_sempre_a_mesma_lista(
    banco_com_acervo: str, indexacao: IndexacaoAtiva
) -> None:
    pergunta = DESISTIR
    vetor = VetorizadorFalso().vetorizar_perguntas([pergunta])[0]
    async with await conectar(banco_com_acervo) as conexao:
        cinco = await buscar_lexicos(conexao, indexacao, pergunta, vetor, 5)
        vinte = await buscar_lexicos(conexao, indexacao, pergunta, vetor, 20)

    assert cinco == vinte[:5]


async def test_so_devolve_trechos_da_indexacao_pedida(
    banco_com_acervo: str, indexacao: IndexacaoAtiva
) -> None:
    with psycopg.connect(banco_com_acervo, autocommit=True) as conexao:
        outra = indexar(conexao, VetorizadorFalso(), um_trecho_por_artigo).indexacao_id
        ids_da_pedida = {
            i
            for (i,) in conexao.execute(
                "SELECT id FROM trecho WHERE indexacao_id = %s", (indexacao.id,)
            )
        }

    achados = await lexicos(banco_com_acervo, indexacao, "Me arrependi")

    assert outra != indexacao.id
    assert achados
    assert {s.trecho_id for s in achados} <= ids_da_pedida


async def test_vetor_de_outra_dimensao_e_rejeitado(
    banco_com_acervo: str, indexacao: IndexacaoAtiva
) -> None:
    async with await conectar(banco_com_acervo) as conexao:
        with pytest.raises(ValueError, match="dimensão 4"):
            await buscar_lexicos(conexao, indexacao, "fiança", np.ones(3, dtype=np.float32), 20)


# A recuperação com cada busca (seção 6 do conceito)


async def recuperar_ids(
    url: str, indexacao: IndexacaoAtiva, pergunta: str, busca: Busca, corte: float = 2.0
) -> list[tuple[int, float]]:
    async with await conectar(url) as conexao:
        recuperacao = await recuperar(
            conexao, VetorizadorFalso(), indexacao, pergunta, corte_distancia=corte, busca=busca
        )
    assert [t.distancia for t in recuperacao.trechos] == [
        d for d in recuperacao.distancias if d <= corte
    ]
    return [(t.trecho_id, t.distancia) for t in recuperacao.trechos]


async def test_a_hibrida_e_a_fusao_rrf_das_duas_listas(
    banco_com_acervo: str, indexacao: IndexacaoAtiva
) -> None:
    pergunta = DESISTIR
    vetor = VetorizadorFalso().vetorizar_perguntas([pergunta])[0]
    async with await conectar(banco_com_acervo) as conexao:
        vetoriais = await buscar_similares(conexao, indexacao, vetor, 20)
        palavras = await buscar_lexicos(conexao, indexacao, pergunta, vetor, 20)

    hibrida = await recuperar_ids(banco_com_acervo, indexacao, pergunta, Busca.HIBRIDA)

    esperada = fundir_por_rrf([[s.trecho_id for s in vetoriais], [s.trecho_id for s in palavras]])
    assert [i for i, _ in hibrida] == esperada[:20]
    # Há Trechos só da léxica entre os 20, e eles têm a sua distância vetorial.
    so_da_lexica = {i for i, _ in hibrida} - {s.trecho_id for s in vetoriais}
    assert so_da_lexica
    distancias = {s.trecho_id: s.distancia for s in palavras}
    assert all(d == pytest.approx(distancias[i]) for i, d in hibrida if i in so_da_lexica)


async def test_sem_palavra_do_acervo_a_hibrida_e_a_vetorial(
    banco_com_acervo: str, indexacao: IndexacaoAtiva
) -> None:
    vetorial = await recuperar_ids(banco_com_acervo, indexacao, SEM_TERMO_DO_ACERVO, Busca.VETORIAL)
    hibrida = await recuperar_ids(banco_com_acervo, indexacao, SEM_TERMO_DO_ACERVO, Busca.HIBRIDA)
    lexica = await recuperar_ids(banco_com_acervo, indexacao, SEM_TERMO_DO_ACERVO, Busca.LEXICA)

    assert hibrida == vetorial
    assert lexica == []


async def test_o_corte_vale_para_cada_trecho_e_a_recusa_da_hibrida_e_a_da_vetorial(
    banco_com_acervo: str, indexacao: IndexacaoAtiva
) -> None:
    pergunta = DESISTIR
    vetorial = await recuperar_ids(banco_com_acervo, indexacao, pergunta, Busca.VETORIAL)
    mais_proximo = vetorial[0][1]

    lexica = await recuperar_ids(banco_com_acervo, indexacao, pergunta, Busca.LEXICA, corte=0.05)
    no_1o = await recuperar_ids(banco_com_acervo, indexacao, pergunta, Busca.HIBRIDA, mais_proximo)
    abaixo = await recuperar_ids(
        banco_com_acervo, indexacao, pergunta, Busca.HIBRIDA, mais_proximo - 1e-6
    )

    # Na léxica, só passa quem está dentro do corte (`recuperar_ids` confere com as distâncias).
    assert all(d <= 0.05 for _, d in lexica)
    # Na híbrida, o 1º da vetorial está entre os fundidos: o corte nele deixa só ele passar...
    assert no_1o == [vetorial[0]]
    # ... e abaixo dele nada passa, como na vetorial: Recusa sem o LLM.
    assert abaixo == []
