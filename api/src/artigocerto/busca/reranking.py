"""Reranking em processo com ONNX Runtime: um cross-encoder reordena os Trechos da busca (#109).

Núcleo do RAG (CLAUDE.md, "Regra de aprendizado"); o conceito está em
docs/conceitos/reranking.md. Como o embedding (ADR 0005), o modelo é um ONNX numa revisão fixa
do Hugging Face, com o hash de cada arquivo conferido. Nenhum é o de produção: a API não usa
reranker, e o `avaliar --rerank` mede cada um contra a busca vetorial.

O catálogo fica fora de `embedding.py` de propósito: o cache de embeddings põe o código-fonte
daquele arquivo na chave, e um reranker novo não muda nenhum vetor.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Protocol

import httpx2
import numpy as np
import numpy.typing as npt
import onnxruntime as ort
from tokenizers import Tokenizer

from artigocerto.busca.embedding import ModeloCorrompido, _sha256

MAXIMO_TOKENS_PAR = 512
"""Tokens da Pergunta e do Trecho juntos, em todo o catálogo (reranking.md, seção 7)."""

Pontuacoes = npt.NDArray[np.float32]


@dataclass(frozen=True, eq=False)
class ModeloDeReranking:
    """Um cross-encoder do catálogo: os arquivos que decidem a pontuação de um par."""

    apelido: str
    """Nome do diretório em `dados/modelos/` e do reranker no nome dos resultados do `avaliar`."""
    repositorio: str
    revisao: str
    arquivos: Mapping[str, str]
    """Os arquivos baixados do repositório, com o sha256 de cada um."""
    grafo: str
    tokenizer: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "arquivos", MappingProxyType(dict(self.arquivos)))


_MMARCO = "cross-encoder/mmarco-mMiniLMv2-L12-H384-v1"
_MMARCO_REVISAO = "1427fd652930e4ba29e8149678df786c240d8825"
_MMARCO_TOKENIZER = "62c24cdc13d4c9952d63718d6c9fa4c287974249e16b7ade6d5a85e7bbb75626"
_BGE = "onnx-community/bge-reranker-v2-m3-ONNX"
_BGE_REVISAO = "6f5ff65298512715a1e669753bc754d2bc8f367b"
_BGE_TOKENIZER = "8bf8afbfd11306bd872018c53bfdf2e160a56f8edbcf49933324404791c148d3"
_GTE = "onnx-community/gte-multilingual-reranker-base"
_GTE_REVISAO = "ee64367e35a2db0da46bb6497e13a18f8bd585cb"
_GTE_TOKENIZER = "3ffb37461c391f096759f4a9bbbc329da0f36952f88bab061fcf84940c022e98"

MMARCO_MMINILM_INT8 = ModeloDeReranking(
    apelido="mmarco-mminilmv2-l12-h384-v1-int8",
    repositorio=_MMARCO,
    revisao=_MMARCO_REVISAO,
    arquivos={
        # uint8 para AVX2: roda em qualquer x86-64 dos últimos dez anos, inclusive no CI.
        "onnx/model_quint8_avx2.onnx": (
            "6c2513767fb63d008a4377bef7a7a3555433d9436342bb53e35a3a72ffc52d4b"
        ),
        "tokenizer.json": _MMARCO_TOKENIZER,
    },
    grafo="onnx/model_quint8_avx2.onnx",
    tokenizer="tokenizer.json",
)

BGE_RERANKER_V2_M3_INT8 = ModeloDeReranking(
    apelido="bge-reranker-v2-m3-int8",
    repositorio=_BGE,
    revisao=_BGE_REVISAO,
    arquivos={
        "onnx/model_quantized.onnx": (
            "912fc1215c2dbff6499700534bd8d31253af01573861abbfc43afd1fab6cce5d"
        ),
        "tokenizer.json": _BGE_TOKENIZER,
    },
    grafo="onnx/model_quantized.onnx",
    tokenizer="tokenizer.json",
)

GTE_MULTILINGUAL_RERANKER_BASE_INT8 = ModeloDeReranking(
    apelido="gte-multilingual-reranker-base-int8",
    repositorio=_GTE,
    revisao=_GTE_REVISAO,
    arquivos={
        "onnx/model_quantized.onnx": (
            "ccf51dba7f8aa9205753761cfaa68c55f741792501463a3bf25d7e5bcdac7c35"
        ),
        "tokenizer.json": _GTE_TOKENIZER,
    },
    grafo="onnx/model_quantized.onnx",
    tokenizer="tokenizer.json",
)

# Os float32 dos mesmos exports: dão as pontuações da referência, e o int8 não (reranking.md,
# seção 7.1). Medem o quanto a quantização custa.
MMARCO_MMINILM = ModeloDeReranking(
    apelido="mmarco-mminilmv2-l12-h384-v1",
    repositorio=_MMARCO,
    revisao=_MMARCO_REVISAO,
    arquivos={
        "onnx/model.onnx": "3e9a03ed1e966f7c5288dd4230e3d6a9bf5e3a170a06f1f4241c5bca12c6487c",
        "tokenizer.json": _MMARCO_TOKENIZER,
    },
    grafo="onnx/model.onnx",
    tokenizer="tokenizer.json",
)

BGE_RERANKER_V2_M3 = ModeloDeReranking(
    apelido="bge-reranker-v2-m3",
    repositorio=_BGE,
    revisao=_BGE_REVISAO,
    arquivos={
        "onnx/model.onnx": "faae32b124a9d54afb7e89b5e9896e03c18a9552d56d1d6b273a709a83012486",
        "onnx/model.onnx_data": (
            "f009aa6c6cf21986fd7e0021fa66b20ccce27abc6900a57c7109c8496811bcbe"
        ),
        "tokenizer.json": _BGE_TOKENIZER,
    },
    grafo="onnx/model.onnx",
    tokenizer="tokenizer.json",
)

GTE_MULTILINGUAL_RERANKER_BASE = ModeloDeReranking(
    apelido="gte-multilingual-reranker-base",
    repositorio=_GTE,
    revisao=_GTE_REVISAO,
    arquivos={
        "onnx/model.onnx": "4712afa6eed2ba8c3f00bf5b90f37fa2c58e60f4f22cf37763d4a48f523ffcc9",
        "tokenizer.json": _GTE_TOKENIZER,
    },
    grafo="onnx/model.onnx",
    tokenizer="tokenizer.json",
)

CATALOGO_RERANKING = {
    m.apelido: m
    for m in (
        MMARCO_MMINILM_INT8,
        BGE_RERANKER_V2_M3_INT8,
        GTE_MULTILINGUAL_RERANKER_BASE_INT8,
        MMARCO_MMINILM,
        BGE_RERANKER_V2_M3,
        GTE_MULTILINGUAL_RERANKER_BASE,
    )
}


class RerankerAusente(Exception):
    def __init__(self, diretorio: Path, modelo: ModeloDeReranking) -> None:
        super().__init__(
            f"reranker não encontrado em {diretorio}; rode"
            f" `python -m artigocerto baixar-modelo --reranker {modelo.apelido}`"
        )


def baixar_reranker(
    destino: Path, modelo: ModeloDeReranking, transporte: httpx2.BaseTransport | None = None
) -> list[str]:
    """Baixa os arquivos que faltam ou estão corrompidos; devolve os que foram baixados.

    O mesmo cuidado de `embedding.baixar_modelo`: cada arquivo vem da revisão fixada e só fica no
    disco se o hash conferir. O laço é uma cópia do de lá: tirá-lo de `embedding.py` mudaria o
    arquivo, e o cache de embeddings, que põe o código-fonte dele na chave, vetorizaria o Acervo
    inteiro de novo.
    """
    baixados = []
    with httpx2.Client(timeout=600.0, follow_redirects=True, transport=transporte) as http:
        for nome, esperado in modelo.arquivos.items():
            caminho = destino / nome
            if caminho.exists() and _sha256(caminho) == esperado:
                continue
            caminho.parent.mkdir(parents=True, exist_ok=True)
            parcial = caminho.with_name(caminho.name + ".parcial")
            url = f"https://huggingface.co/{modelo.repositorio}/resolve/{modelo.revisao}/{nome}"
            with http.stream("GET", url) as resposta_http, parcial.open("wb") as saida:
                resposta_http.raise_for_status()
                for pedaco in resposta_http.iter_bytes(1 << 20):
                    saida.write(pedaco)
            if _sha256(parcial) != esperado:
                parcial.unlink()
                raise ModeloCorrompido(nome)
            parcial.replace(caminho)
            baixados.append(nome)
    return baixados


class Reordenador(Protocol):
    """O que o `recuperar` usa do Reranker (os testes injetam um falso)."""

    def pontuar(self, pergunta: str, trechos: Sequence[str]) -> Pontuacoes: ...


class Reranker:
    """Um cross-encoder do catálogo: a pontuação de cada par (Pergunta, Trecho)."""

    def __init__(
        self,
        diretorio: Path,
        modelo: ModeloDeReranking,
        maximo_tokens: int = MAXIMO_TOKENS_PAR,
    ) -> None:
        for nome, esperado in modelo.arquivos.items():
            caminho = diretorio / nome
            if not caminho.exists():
                raise RerankerAusente(diretorio, modelo)
            if _sha256(caminho) != esperado:
                raise ModeloCorrompido(nome)
        # O `tokenizer.json` do gte traz enchimento e truncamento ligados, como o do Arctic no
        # embedding: sem lote, não há enchimento, e o corte é só do Trecho.
        self._tokenizer = Tokenizer.from_file(str(diretorio / modelo.tokenizer))
        self._tokenizer.no_padding()
        self._tokenizer.enable_truncation(maximo_tokens, strategy="only_second")
        self._sessao = ort.InferenceSession(
            str(diretorio / modelo.grafo), providers=["CPUExecutionProvider"]
        )
        # O export do gte pede `token_type_ids`; num par do XLM-RoBERTa, ela é toda zero.
        self._com_tipos = any(e.name == "token_type_ids" for e in self._sessao.get_inputs())

    def pontuar(self, pergunta: str, trechos: Sequence[str]) -> Pontuacoes:
        """O logit de cada par (Pergunta, Trecho), na ordem dos Trechos: maior é mais relevante.

        O tokenizer monta o par com os tokens especiais do modelo (`<s> Pergunta </s></s> Trecho
        </s>`) e corta só o Trecho quando o par passa de `maximo_tokens`.

        Um par por inferência, sem lote. Os três grafos são int8 dinâmicos: antes de cada
        `MatMulInteger`, o `DynamicQuantizeLinear` calcula uma escala só para o tensor inteiro,
        e, num lote, os outros pares e o enchimento mudam essa escala. A mesma Pergunta e o mesmo
        Trecho dariam notas diferentes conforme os vizinhos (até 0,6 no gte), e a ordem
        dependeria de quais 20 Trechos vieram juntos (docs/conceitos/reranking.md, seção 7).
        """
        pontuacoes = np.zeros(len(trechos), dtype=np.float32)
        pares = self._tokenizer.encode_batch([(pergunta, t) for t in trechos])
        for i, codificado in enumerate(pares):
            ids = np.array([codificado.ids], dtype=np.int64)
            entradas = {"input_ids": ids, "attention_mask": np.ones_like(ids)}
            if self._com_tipos:
                entradas["token_type_ids"] = np.zeros_like(ids)
            (logits,) = self._sessao.run(["logits"], entradas)
            pontuacoes[i] = logits[0, 0]
        return pontuacoes


def reordenar[T](itens: Sequence[T], pontuacoes: Sequence[float]) -> list[T]:
    """Os itens da maior pontuação para a menor; no empate, na ordem em que chegaram.

    Função pura. `sorted` é estável: entre pontuações iguais, fica a ordem da busca vetorial
    (reranking.md, seção 3.1). Um reranker que dá a mesma nota a todos não muda nada.
    """
    if len(itens) != len(pontuacoes):
        raise ValueError(f"{len(itens)} itens e {len(pontuacoes)} pontuações")
    ordem = sorted(range(len(itens)), key=lambda i: -pontuacoes[i])
    return [itens[i] for i in ordem]


def uma_janela_por_artigo[T](itens: Sequence[T], artigos: Sequence[int]) -> list[T]:
    """A primeira janela de cada artigo na posição dela; as outras, no fim, na mesma ordem.

    Função pura, para a variante da seção 8 do conceito. `artigos[i]` é o artigo de `itens[i]`.
    Com um Trecho por artigo, nada muda.
    """
    if len(itens) != len(artigos):
        raise ValueError(f"{len(itens)} itens e {len(artigos)} artigos")
    vistos: set[int] = set()
    primeiras: list[T] = []
    repetidas: list[T] = []
    for item, artigo in zip(itens, artigos, strict=True):
        (repetidas if artigo in vistos else primeiras).append(item)
        vistos.add(artigo)
    return primeiras + repetidas


@dataclass(frozen=True)
class Reranking:
    """Como a recuperação reordena os Trechos que passaram do corte: o modelo e a variante."""

    reordenador: Reordenador
    uma_janela_por_artigo: bool = False
