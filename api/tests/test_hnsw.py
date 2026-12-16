"""HNSW contra a busca exata (issue #72): o recall e a medição, cenários de docs/conceitos/hnsw.md.

A medição roda contra o PostgreSQL real, com os vetores de 4 dimensões do `VetorizadorFalso`: o
que se testa é o procedimento (variantes, planos, transação desfeita), não os números.
"""

import json
from datetime import datetime
from pathlib import Path

import numpy as np
import psycopg
import pytest
from pgvector.psycopg import register_vector_async

from artigocerto.avaliacao.consultas import DescricaoDaIndexacao
from artigocerto.avaliacao.hnsw import (
    ARQUIVO_JSON,
    ARQUIVO_MD,
    MedicaoDoHnsw,
    MedidaDoBanco,
    Plano,
    gravar_medicao,
    medir_hnsw,
    recall_contra_exata,
    validar_medicao,
)
from artigocerto.avaliacao.relatorio import ResultadoJaExiste
from artigocerto.busca.consultas import (
    IndexacaoAtiva,
    TrechoSimilar,
    comando_do_indice_hnsw,
    nome_do_indice_hnsw,
)
from tests.test_busca_exata import PERGUNTA, _indexar


def _trechos(*pares: tuple[int, float]) -> list[TrechoSimilar]:
    return [TrechoSimilar(trecho_id, distancia) for trecho_id, distancia in pares]


EXATOS = _trechos((1, 0.40), (2, 0.42), (3, 0.45), (4, 0.50))


def test_recall_e_1_quando_o_hnsw_devolve_os_mesmos_trechos() -> None:
    assert recall_contra_exata(EXATOS, EXATOS) == 1


def test_a_ordem_dentro_da_lista_nao_importa() -> None:
    assert recall_contra_exata(EXATOS, list(reversed(EXATOS))) == 1


def test_cada_trecho_que_falta_tira_a_sua_fracao() -> None:
    aproximados = _trechos((1, 0.40), (2, 0.42), (9, 0.55), (8, 0.60))

    assert recall_contra_exata(EXATOS, aproximados) == 0.5


def test_empate_na_fronteira_conta_como_achado() -> None:
    # O Trecho 7 está à mesma distância do 4, o último da busca exata: os dois estão certos.
    aproximados = _trechos((1, 0.40), (2, 0.42), (3, 0.45), (7, 0.50))

    assert recall_contra_exata(EXATOS, aproximados) == 1


def test_empate_nao_cobre_a_falta_de_um_trecho_mais_proximo() -> None:
    # O HNSW perdeu o 3 (0,45) e trouxe o 7, empatado com o 4 na fronteira, que ele também
    # trouxe. O 7 não está no lugar de ninguém empatado: o 3 continua perdido.
    aproximados = _trechos((1, 0.40), (2, 0.42), (4, 0.50), (7, 0.50))

    assert recall_contra_exata(EXATOS, aproximados) == 0.75


def test_o_hnsw_devolver_menos_trechos_conta_como_perda() -> None:
    assert recall_contra_exata(EXATOS, EXATOS[:3]) == 0.75


def test_trechos_alem_do_tamanho_da_lista_exata_nao_contam() -> None:
    # Indexação com 4 Trechos e limite de 20: o denominador é 4, e só os 4 primeiros valem.
    aproximados = _trechos((9, 0.30), (1, 0.40), (2, 0.42), (3, 0.45), (4, 0.50))

    assert recall_contra_exata(EXATOS, aproximados) == 0.75


def test_sem_trechos_na_busca_exata_nao_ha_o_que_medir() -> None:
    assert recall_contra_exata([], []) is None


def _vetores() -> np.ndarray:
    outra = np.array([0.6, 0.1, 0.7, 0.2], dtype=np.float32)
    return np.stack([PERGUNTA, outra / np.linalg.norm(outra)])


async def _medir(url: str, indexacao: IndexacaoAtiva, efs: list[int]) -> MedidaDoBanco:
    async with await psycopg.AsyncConnection.connect(url, autocommit=True) as conexao:
        await register_vector_async(conexao)
        return await medir_hnsw(conexao, indexacao, _vetores(), efs, repeticoes=2)


def _indice_existe(url: str, indexacao: IndexacaoAtiva) -> bool:
    with psycopg.connect(url) as conexao:
        linha = conexao.execute(
            "SELECT to_regclass(%s) IS NOT NULL", (nome_do_indice_hnsw(indexacao.id),)
        ).fetchone()
    return bool(linha and linha[0])


@pytest.mark.anyio
async def test_medicao_compara_exata_hnsw_forcado_e_planejador_e_desfaz_o_indice(
    banco_com_acervo: str,
) -> None:
    indexacao = _indexar(banco_com_acervo)

    medida = await _medir(banco_com_acervo, indexacao, [20, 40])

    assert [(linha.plano, linha.ef_search) for linha in medida.linhas] == [
        (Plano.EXATA, None),
        (Plano.HNSW, 20),
        (Plano.HNSW, 40),
        (Plano.PLANEJADOR, 40),
    ]
    exata, *outras = medida.linhas
    assert exata.recall_medio is None
    assert all(0 <= (linha.recall_medio or 0) <= 1 for linha in outras)
    assert list(medida.recalls) == ["hnsw-20", "hnsw-40", "planejador-40"]
    assert all(len(recalls) == 2 for recalls in medida.recalls.values())
    indice = nome_do_indice_hnsw(indexacao.id)
    assert f"Index Scan using {indice}" in medida.planos["hnsw"]
    assert indice not in medida.planos["exata"]
    assert "'[vetor da Pergunta]'::vector" in medida.planos["exata"]
    assert medida.trechos > 20
    assert medida.tamanho_indice_bytes > 0
    # A medição não muda o banco: o índice só existiu dentro da transação desfeita.
    assert not _indice_existe(banco_com_acervo, indexacao)


@pytest.mark.anyio
async def test_ef_search_abaixo_do_limite_e_recusado(banco_com_acervo: str) -> None:
    indexacao = _indexar(banco_com_acervo)

    with pytest.raises(ValueError, match="abaixo do limite"):
        await _medir(banco_com_acervo, indexacao, [10, 40])


@pytest.mark.parametrize(
    ("efs", "repeticoes", "m", "ef_construction", "dimensao", "motivo"),
    [
        ([], 1, 16, 64, 768, "nenhum ef_search"),
        ([40, 40], 1, 16, 64, 768, "repetido"),
        ([20, 1001], 1, 16, 64, 768, "acima de 1000"),
        ([40], 0, 16, 64, 768, "rodada"),
        ([40], 1, 101, 1000, 768, "m fora"),
        ([40], 1, 64, 64, 768, "ef_construction fora"),
        ([40], 1, 16, 64, 2048, "2048 dimensões"),
    ],
    ids=["vazio", "repetido", "ef alto", "sem rodada", "m alto", "efc baixo", "dimensões"],
)
def test_o_que_o_pgvector_recusaria_para_antes_de_medir(
    efs: list[int], repeticoes: int, m: int, ef_construction: int, dimensao: int, motivo: str
) -> None:
    with pytest.raises(ValueError, match=motivo):
        validar_medicao(efs, repeticoes, 20, m, ef_construction, dimensao)


@pytest.mark.anyio
async def test_indice_que_ja_existe_e_recusado(banco_com_acervo: str) -> None:
    indexacao = _indexar(banco_com_acervo)
    with psycopg.connect(banco_com_acervo, autocommit=True) as conexao:
        conexao.execute(comando_do_indice_hnsw(indexacao, m=16, ef_construction=64))
    try:
        with pytest.raises(ValueError, match="já existe"):
            await _medir(banco_com_acervo, indexacao, [20])
    finally:
        with psycopg.connect(banco_com_acervo, autocommit=True) as conexao:
            conexao.execute(f"DROP INDEX {nome_do_indice_hnsw(indexacao.id)}")


@pytest.mark.anyio
async def test_gravacao_tem_tabela_e_json_e_nunca_sobrescreve(
    banco_com_acervo: str, tmp_path: Path
) -> None:
    indexacao = _indexar(banco_com_acervo)
    medicao = MedicaoDoHnsw(
        quando=datetime(2026, 12, 16, 15, 0).astimezone(),
        conjunto="dados/avaliacao/conjunto-fase-2.yaml",
        hash_conjunto="a" * 64,
        perguntas=["primeira", "segunda"],
        indexacao=DescricaoDaIndexacao(
            id=indexacao.id,
            modelo="falso",
            hash_modelo="0" * 64,
            dimensao=4,
            estrategia_chunking="v1",
            parametros={"limite_artigo": 800},
            criada_em=datetime(2026, 12, 15).astimezone(),
        ),
        limite=20,
        repeticoes=2,
        condicoes={"CPUs do cliente": "4"},
        medida=await _medir(banco_com_acervo, indexacao, [20]),
    )
    destino = tmp_path / "2026-12-16_indexacao-1_hnsw"

    gravar_medicao(destino, medicao)

    tabela = (destino / ARQUIVO_MD).read_text(encoding="utf-8")
    assert "| exata | — | 1,000 (referência) |" in tabela
    assert "| HNSW (forçado) | 20 |" in tabela
    assert "m = 16, ef_construction = 64" in tabela
    dados = json.loads((destino / ARQUIVO_JSON).read_text(encoding="utf-8"))
    assert dados["medida"]["recalls"].keys() == {"hnsw-20", "planejador-40"}
    with pytest.raises(ResultadoJaExiste):
        gravar_medicao(destino, medicao)


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"
