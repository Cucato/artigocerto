"""Embedding dentro do processo com ONNX Runtime (ADR 0005).

Pergunta e Trechos passam pelo mesmo modelo, no mesmo formato e no mesmo runtime: o
EmbeddingGemma-300m exportado em ONNX int8, numa revisão fixa do Hugging Face, com o hash de
cada arquivo verificado.
"""

import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

import httpx2
import numpy as np
import numpy.typing as npt
import onnxruntime as ort
from tokenizers import Tokenizer

REPOSITORIO = "onnx-community/embeddinggemma-300m-ONNX"
REVISAO = "5090578d9565bb06545b4552f76e6bc2c93e4a66"
ARQUIVOS = {
    "onnx/model_quantized.onnx": "172efde319fe1542dc41f31be6154910b05b78f7a861c265c4600eec906bd6d8",
    "onnx/model_quantized.onnx_data": (
        "705626e28e4c23c82ade34566b4197d97f534c12275fa406dfb71e9937d388c0"
    ),
    "tokenizer.json": "4dda02faaf32bc91031dc8c88457ac272b00c1016cc679757d1c441b248b9c47",
}
NOME_MODELO = "embeddinggemma-300m"
DIMENSAO = 768
MAXIMO_TOKENS = 2048

# Prompts de tarefa do EmbeddingGemma: o modelo é assimétrico, Pergunta e documento entram
# com prefixos diferentes. Mudar um deles exige uma nova Indexação.
PROMPT_PERGUNTA = "task: search result | query: "
PROMPT_TRECHO = "title: none | text: "

Vetores = npt.NDArray[np.float32]


class ModeloAusente(Exception):
    def __init__(self, diretorio: Path) -> None:
        super().__init__(
            f"modelo de embedding não encontrado em {diretorio}; "
            "rode `python -m artigocerto baixar-modelo`"
        )


class ModeloCorrompido(Exception):
    def __init__(self, arquivo: str) -> None:
        super().__init__(f"hash de {arquivo} não confere com a revisão fixada")


class Vetorizador(Protocol):
    """O que a indexação e a API usam do Embedder (os testes injetam um falso)."""

    identidade: "IdentidadeDoModelo"

    def contar_tokens(self, texto: str) -> int: ...

    def vetorizar_perguntas(self, perguntas: list[str]) -> Vetores: ...

    def vetorizar_trechos(self, trechos: list[str]) -> Vetores: ...


@dataclass(frozen=True)
class IdentidadeDoModelo:
    """O que a Indexação registra para que a Pergunta seja vetorizada do mesmo jeito."""

    modelo: str
    runtime: str
    arquivo: str
    hash: str
    prompt_pergunta: str
    prompt_trecho: str
    dimensao: int


def _sha256(caminho: Path) -> str:
    resumo = hashlib.sha256()
    with caminho.open("rb") as arquivo:
        for bloco in iter(lambda: arquivo.read(1 << 20), b""):
            resumo.update(bloco)
    return resumo.hexdigest()


def baixar_modelo(destino: Path) -> list[str]:
    """Baixa os arquivos que faltam ou estão corrompidos; devolve os que foram baixados."""
    baixados = []
    with httpx2.Client(timeout=600.0, follow_redirects=True) as http:
        for nome, esperado in ARQUIVOS.items():
            caminho = destino / nome
            if caminho.exists() and _sha256(caminho) == esperado:
                continue
            caminho.parent.mkdir(parents=True, exist_ok=True)
            parcial = caminho.with_name(caminho.name + ".parcial")
            url = f"https://huggingface.co/{REPOSITORIO}/resolve/{REVISAO}/{nome}"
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


class Embedder:
    def __init__(self, diretorio: Path) -> None:
        for nome, esperado in ARQUIVOS.items():
            caminho = diretorio / nome
            if not caminho.exists():
                raise ModeloAusente(diretorio)
            if _sha256(caminho) != esperado:
                raise ModeloCorrompido(nome)
        arquivo_tokenizer = str(diretorio / "tokenizer.json")
        self._tokenizer = Tokenizer.from_file(arquivo_tokenizer)
        self._tokenizer.enable_truncation(MAXIMO_TOKENS)
        self._tokenizer.enable_padding()
        # Para contar, sem truncamento: um artigo de 3.000 tokens precisa aparecer como 3.000.
        self._contador = Tokenizer.from_file(arquivo_tokenizer)
        self._sessao = ort.InferenceSession(
            str(diretorio / "onnx" / "model_quantized.onnx"),
            providers=["CPUExecutionProvider"],
        )
        self.identidade = IdentidadeDoModelo(
            modelo=f"{REPOSITORIO}@{REVISAO}",
            runtime=f"onnxruntime {ort.__version__}",
            arquivo="onnx/model_quantized.onnx",
            # Grafo, pesos e tokenizer definem juntos os vetores: o hash cobre os três.
            hash=hashlib.sha256(
                "".join(ARQUIVOS[n] for n in sorted(ARQUIVOS)).encode()
            ).hexdigest(),
            prompt_pergunta=PROMPT_PERGUNTA,
            prompt_trecho=PROMPT_TRECHO,
            dimensao=DIMENSAO,
        )

    def contar_tokens(self, texto: str) -> int:
        """Tokens do texto no tokenizer do modelo, sem prompt nem tokens especiais."""
        return len(self._contador.encode(texto, add_special_tokens=False).ids)

    def vetorizar_perguntas(self, perguntas: list[str]) -> Vetores:
        return self._vetorizar([PROMPT_PERGUNTA + p for p in perguntas])

    def vetorizar_trechos(self, trechos: list[str]) -> Vetores:
        return self._vetorizar([PROMPT_TRECHO + t for t in trechos])

    def _vetorizar(self, textos: list[str], lote: int = 16) -> Vetores:
        if not textos:
            return np.zeros((0, DIMENSAO), dtype=np.float32)
        # Lotes de textos de tamanho parecido desperdiçam menos padding.
        ordem = sorted(range(len(textos)), key=lambda i: len(textos[i]))
        vetores = np.zeros((len(textos), DIMENSAO), dtype=np.float32)
        for inicio in range(0, len(ordem), lote):
            indices = ordem[inicio : inicio + lote]
            codificados = self._tokenizer.encode_batch([textos[i] for i in indices])
            entradas = {
                "input_ids": np.array([c.ids for c in codificados], dtype=np.int64),
                "attention_mask": np.array([c.attention_mask for c in codificados], dtype=np.int64),
            }
            (embeddings,) = self._sessao.run(["sentence_embedding"], entradas)
            vetores[indices] = embeddings
        comprimentos = np.linalg.norm(vetores, axis=1, keepdims=True)
        return (vetores / comprimentos).astype(np.float32)
