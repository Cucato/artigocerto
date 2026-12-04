"""Consistência do embedding real: trocar runtime, quantização ou prompts quebra este teste.

Precisa do modelo baixado (`python -m artigocerto baixar-modelo`). Sem ele o teste é pulado,
exceto com EXIGIR_MODELO=1 (o CI define), em que a ausência vira falha.
"""

import json
import os
from pathlib import Path

import numpy as np
import pytest

from artigocerto.busca.embedding import DIMENSAO, REVISAO, Embedder, ModeloAusente
from artigocerto.config import Configuracao

REFERENCIA = json.loads(
    (Path(__file__).parent / "fixtures" / "embeddings_referencia.json").read_text("utf-8")
)


@pytest.fixture(scope="module")
def embedder() -> Embedder:
    try:
        return Embedder(Configuracao().diretorio_modelo)
    except ModeloAusente:
        if os.environ.get("EXIGIR_MODELO") == "1":
            raise
        pytest.skip("modelo de embedding não baixado")


def vetorizar(embedder: Embedder, tipo: str, texto: str) -> np.ndarray:
    if tipo == "pergunta":
        return embedder.vetorizar_perguntas([texto])[0]
    return embedder.vetorizar_trechos([texto])[0]


def test_referencia_e_da_revisao_fixada() -> None:
    assert REFERENCIA["revisao"] == REVISAO


@pytest.mark.parametrize("frase", REFERENCIA["frases"], ids=lambda f: f"{f['tipo']}")
def test_embedding_bate_com_o_vetor_de_referencia(embedder: Embedder, frase: dict) -> None:
    obtido = vetorizar(embedder, frase["tipo"], frase["texto"])
    esperado = np.array(frase["vetor"], dtype=np.float32)

    assert obtido.shape == (DIMENSAO,)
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
