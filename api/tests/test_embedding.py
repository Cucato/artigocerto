"""Consistência do embedding real: trocar runtime, quantização ou prompts quebra este teste.

Precisa do modelo baixado (`python -m artigocerto baixar-modelo`). Sem ele o teste é pulado,
exceto com EXIGIR_MODELO=1 (o CI define), em que a ausência vira falha.
"""

import hashlib
import json
from itertools import pairwise
from pathlib import Path

import numpy as np
import onnx
import pytest

from artigocerto.busca.embedding import (
    EMBEDDINGGEMMA_INT8,
    ORCAMENTO_LOTE,
    Embedder,
    derivar_grafo,
    dividir_em_lotes,
)
from artigocerto.config import Configuracao

REFERENCIA = json.loads(
    (Path(__file__).parent / "fixtures" / "embeddings_referencia.json").read_text("utf-8")
)


def vetorizar(embedder: Embedder, tipo: str, texto: str) -> np.ndarray:
    if tipo == "pergunta":
        return embedder.vetorizar_perguntas([texto])[0]
    return embedder.vetorizar_trechos([texto])[0]


def test_referencia_e_da_revisao_fixada() -> None:
    assert REFERENCIA["revisao"] == EMBEDDINGGEMMA_INT8.revisao


@pytest.mark.parametrize("frase", REFERENCIA["frases"], ids=lambda f: f"{f['tipo']}")
def test_embedding_bate_com_o_vetor_de_referencia(embedder: Embedder, frase: dict) -> None:
    obtido = vetorizar(embedder, frase["tipo"], frase["texto"])
    esperado = np.array(frase["vetor"], dtype=np.float32)

    assert obtido.shape == (EMBEDDINGGEMMA_INT8.dimensao,)
    assert float(np.linalg.norm(obtido)) == pytest.approx(1.0, abs=1e-5)
    assert float(obtido @ esperado) > 0.999
    assert float(np.max(np.abs(obtido - esperado))) < 5e-3


def test_pergunta_e_trecho_usam_prompts_diferentes(embedder: Embedder) -> None:
    texto = "comprei pela internet e me arrependi, o que posso fazer?"

    como_pergunta = embedder.vetorizar_perguntas([texto])[0]
    como_trecho = embedder.vetorizar_trechos([texto])[0]

    assert float(como_pergunta @ como_trecho) < 0.99


def test_contar_tokens_usa_o_tokenizer_do_modelo(embedder: Embedder) -> None:
    assert embedder.contar_tokens("O consumidor pode desistir do contrato") < 15
    assert embedder.contar_tokens("") == 0


def test_posicoes_dos_tokens_cobrem_o_texto_na_ordem(embedder: Embedder) -> None:
    # O chunking ingênuo (#70) corta o texto pelas posições: um token por posição, em ordem,
    # e a quebra de linha é um token próprio.
    texto = "O consumidor pode desistir do contrato.\nParágrafo único. Se o consumidor"
    posicoes = embedder.posicoes_dos_tokens(texto)

    assert len(posicoes) == embedder.contar_tokens(texto)
    assert posicoes[0][0] == 0 and posicoes[-1][1] == len(texto)
    assert all(fim <= inicio for (_, fim), (inicio, _) in pairwise(posicoes))
    assert any(texto[inicio:fim] == "\n" for inicio, fim in posicoes)
    assert embedder.posicoes_dos_tokens("") == []


def test_vetor_nao_depende_do_lote(embedder: Embedder) -> None:
    # Sozinho, o Trecho curto não tem enchimento; ao lado de um longo, recebe dezenas de <pad>.
    curto = "O consumidor pode desistir do contrato no prazo de 7 dias."
    longo = " ".join(["Parágrafo único. O fornecedor responde pelos vícios do produto."] * 20)

    sozinho = embedder.vetorizar_trechos([curto])[0]
    no_lote = embedder.vetorizar_trechos([longo, curto])[1]

    assert float(np.max(np.abs(sozinho - no_lote))) < 1e-5


def test_lotes_vao_do_mais_curto_ao_mais_longo() -> None:
    lotes = dividir_em_lotes([30, 10, 20], orcamento=100, maximo=2)

    assert lotes == [[1, 2], [0]]


def test_lote_respeita_o_orcamento_de_posicoes() -> None:
    # #80: 16 Trechos de 1.288 tokens no mesmo lote eram 20.608 posições, quase 2 GB de pico.
    comprimentos = [100] * 40 + [1288] * 16

    lotes = dividir_em_lotes(comprimentos)

    assert sorted(i for lote in lotes for i in lote) == list(range(len(comprimentos)))
    for lote in lotes:
        assert len(lote) * max(comprimentos[i] for i in lote) <= ORCAMENTO_LOTE
        assert len(lote) <= 16
    assert [len(lote) for lote in lotes] == [16, 16, 8, 6, 6, 4]


def test_texto_maior_que_o_orcamento_vai_sozinho() -> None:
    assert dividir_em_lotes([10, 50, 10], orcamento=40) == [[0, 2], [1]]


@pytest.fixture(scope="module")
def grafo_derivado(embedder: Embedder) -> bytes:
    """Derivado do mesmo diretório que o `embedder` carregou (a fixture garante o modelo)."""
    return derivar_grafo(Configuracao().diretorio_modelo, EMBEDDINGGEMMA_INT8.grafo)


def test_grafo_derivado_e_sempre_o_mesmo(grafo_derivado: bytes) -> None:
    # O `baixar-modelo` confere o grafo derivado pelo hash, como os arquivos baixados: a
    # derivação precisa dar os mesmos bytes em qualquer máquina.
    assert EMBEDDINGGEMMA_INT8.derivado is not None
    assert hashlib.sha256(grafo_derivado).hexdigest() == EMBEDDINGGEMMA_INT8.derivado.hash


def test_tabela_de_embeddings_e_escolhida_antes_de_virar_float32(grafo_derivado: bytes) -> None:
    # #50: no original, a tabela inteira (262.144 por 768) passava pelo DequantizeLinear e só
    # depois pelo Gather, uns 805 MB em float32 a cada inferência.
    grafo = onnx.load_from_string(grafo_derivado).graph
    tabela = "model.embed_tokens.weight_quantized"

    [uso] = [no for no in grafo.node if tabela in no.input]
    assert uso.op_type == "Gather"
    [conversao] = [no for no in grafo.node if uso.output[0] in no.input]
    assert conversao.op_type == "DequantizeLinear"
