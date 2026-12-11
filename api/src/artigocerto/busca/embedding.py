"""Embedding dentro do processo com ONNX Runtime (ADR 0005).

Pergunta e Trechos passam pelo mesmo modelo, no mesmo formato e no mesmo runtime: o
EmbeddingGemma-300m exportado em ONNX int8, numa revisão fixa do Hugging Face, com o hash de
cada arquivo verificado.

O onnxruntime roda um grafo derivado do original (`derivar_grafo`), com os mesmos pesos e os
mesmos vetores, que não converte a tabela de embeddings inteira para float32 a cada inferência
(#50).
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
# Grafo derivado do original por `derivar_grafo`: aponta para o mesmo `model_quantized.onnx_data`.
ARQUIVO_SESSAO = "onnx/model_quantized_gather.onnx"
HASH_SESSAO = "dbc127ba0052199910051dab170c3632d922fd08ba4118b8b979f2da664d7971"
NOME_MODELO = "embeddinggemma-300m"
DIMENSAO = 768
MAXIMO_TOKENS = 2048
# Um lote ocupa `Trechos * tokens do mais longo` posições (com enchimento), e a memória da
# inferência cresce com elas e, na atenção, com o quadrado do comprimento. Com 8.192 posições o
# pico do embedding fica abaixo de 900 MB (docs/conceitos/embeddings-e-cosseno.md, seção 7).
ORCAMENTO_LOTE = 8192
MAXIMO_LOTE = 16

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


class GrafoInesperado(Exception):
    """O grafo original não tem a forma que `derivar_grafo` sabe reescrever."""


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
    sessao = destino / ARQUIVO_SESSAO
    if not (sessao.exists() and _sha256(sessao) == HASH_SESSAO):
        conteudo = derivar_grafo(destino)
        if hashlib.sha256(conteudo).hexdigest() != HASH_SESSAO:
            raise GrafoInesperado(
                "a derivação deu outros bytes; o onnx ou o protobuf mudaram de versão? "
                "Confira se os vetores continuam iguais antes de atualizar HASH_SESSAO"
            )
        parcial = sessao.with_name(sessao.name + ".parcial")
        parcial.write_bytes(conteudo)
        parcial.replace(sessao)
        baixados.append(ARQUIVO_SESSAO)
    return baixados


def derivar_grafo(diretorio: Path) -> bytes:
    """O grafo original com o `Gather` da tabela de embeddings antes do `DequantizeLinear`.

    No original, a tabela (262.144 tokens por 768 dimensões, em int8) passa inteira pelo
    `DequantizeLinear` e só depois o `Gather` escolhe as linhas dos tokens: cerca de 805 MB em
    float32 a cada inferência. Escolher as linhas em int8 e converter só elas dá os mesmos
    números, porque a conversão é elemento a elemento: `(q - zero_point) * escala`, com escala e
    zero point únicos para a tabela inteira. Os pesos continuam no `model_quantized.onnx_data`
    original.
    """
    # Só o `baixar-modelo` deriva o grafo: a API e os outros comandos não importam o onnx.
    import onnx
    from onnx import helper, numpy_helper

    modelo = onnx.load(str(diretorio / "onnx" / "model_quantized.onnx"), load_external_data=False)
    grafo = modelo.graph
    nos = {no.name: no for no in grafo.node}
    conversao = nos.get("model.embed_tokens.weight_dequantized_node")
    selecao = nos.get("/model/embed_tokens/Gather")
    if conversao is None or selecao is None or selecao.input[0] != conversao.output[0]:
        raise GrafoInesperado("DequantizeLinear → Gather da tabela de embeddings não encontrado")

    def consumidores(tensor: str) -> list[str]:
        return [no.name for no in grafo.node if tensor in no.input]

    # Sem o DequantizeLinear, quem mais lesse a tabela convertida ficaria sem entrada.
    if consumidores(conversao.output[0]) != [selecao.name]:
        raise GrafoInesperado("a tabela de embeddings convertida tem outros consumidores")
    iniciais = {inicial.name: inicial for inicial in grafo.initializer}
    if conversao.input[1] not in iniciais or conversao.input[2] not in iniciais:
        raise GrafoInesperado("escala ou zero point da tabela não são iniciais do grafo")
    escala = numpy_helper.to_array(iniciais[conversao.input[1]])
    zero_point = numpy_helper.to_array(iniciais[conversao.input[2]])
    if escala.size != 1 or zero_point.size != 1:
        raise GrafoInesperado("a tabela de embeddings não tem escala única")
    # Escalares com nomes novos: no DequantizeLinear, um vetor de 1 elemento seria lido como
    # escala por eixo, e as linhas escolhidas têm outra forma que a tabela. Os originais saem só
    # se ninguém mais os usa.
    escalares = {"embed_tokens_escala": escala, "embed_tokens_zero_point": zero_point}
    grafo.initializer.extend(
        numpy_helper.from_array(valor.reshape(()), nome) for nome, valor in escalares.items()
    )
    novos = [
        helper.make_node(
            "Gather",
            [conversao.input[0], selecao.input[1]],
            ["embed_tokens_linhas_int8"],
            name="embed_tokens_gather_int8",
            axis=0,
        ),
        helper.make_node(
            "DequantizeLinear",
            ["embed_tokens_linhas_int8", *escalares],
            [selecao.output[0]],
            name="embed_tokens_dequantize_linhas",
        ),
    ]
    # Na posição do Gather antigo: tudo de que os nós novos dependem já foi produzido ali.
    restantes = [no for no in grafo.node if no is not conversao]
    posicao = restantes.index(selecao)
    restantes[posicao : posicao + 1] = novos
    del grafo.node[:]
    grafo.node.extend(restantes)
    for nome in conversao.input[1:3]:
        if not consumidores(nome):
            grafo.initializer.remove(iniciais[nome])
    serializado: bytes = modelo.SerializeToString()
    return serializado


class Embedder:
    def __init__(self, diretorio: Path) -> None:
        for nome, esperado in ARQUIVOS.items():
            caminho = diretorio / nome
            if not caminho.exists():
                raise ModeloAusente(diretorio)
            if _sha256(caminho) != esperado:
                raise ModeloCorrompido(nome)
        sessao = diretorio / ARQUIVO_SESSAO
        if not sessao.exists():
            raise ModeloAusente(diretorio)
        if _sha256(sessao) != HASH_SESSAO:
            raise ModeloCorrompido(ARQUIVO_SESSAO)
        arquivo_tokenizer = str(diretorio / "tokenizer.json")
        self._tokenizer = Tokenizer.from_file(arquivo_tokenizer)
        self._tokenizer.enable_truncation(MAXIMO_TOKENS)
        self._enchimento = self._tokenizer.token_to_id("<pad>")
        # Para contar, sem truncamento: um artigo de 3.000 tokens precisa aparecer como 3.000.
        self._contador = Tokenizer.from_file(arquivo_tokenizer)
        self._sessao = ort.InferenceSession(
            str(sessao),
            providers=["CPUExecutionProvider"],
        )
        self.identidade = IdentidadeDoModelo(
            modelo=f"{REPOSITORIO}@{REVISAO}",
            runtime=f"onnxruntime {ort.__version__}",
            arquivo=ARQUIVO_SESSAO,
            # Grafo, pesos e tokenizer originais definem juntos os vetores: o hash cobre os três.
            # O grafo derivado dá os mesmos vetores, então não entra no hash, e as Indexações
            # feitas com o grafo original continuam valendo.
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

    def _vetorizar(self, textos: list[str]) -> Vetores:
        if not textos:
            return np.zeros((0, DIMENSAO), dtype=np.float32)
        # Só os ids, tokenizados em blocos: os objetos que o `encode_batch` devolve para os
        # milhares de Trechos do Acervo de uma vez ocupariam uns 200 MB.
        tokens_por_texto = [
            np.array(codificado.ids, dtype=np.int64)
            for inicio in range(0, len(textos), 256)
            for codificado in self._tokenizer.encode_batch(textos[inicio : inicio + 256])
        ]
        vetores = np.zeros((len(textos), DIMENSAO), dtype=np.float32)
        for indices in dividir_em_lotes([len(t) for t in tokens_por_texto]):
            comprimento = max(len(tokens_por_texto[i]) for i in indices)
            # Enchimento à direita, até o mais longo do lote; a máscara manda o modelo ignorá-lo.
            ids = np.full((len(indices), comprimento), self._enchimento, dtype=np.int64)
            mascara = np.zeros_like(ids)
            for linha, i in enumerate(indices):
                tokens = tokens_por_texto[i]
                ids[linha, : len(tokens)] = tokens
                mascara[linha, : len(tokens)] = 1
            (embeddings,) = self._sessao.run(
                ["sentence_embedding"], {"input_ids": ids, "attention_mask": mascara}
            )
            vetores[indices] = embeddings
        comprimentos = np.linalg.norm(vetores, axis=1, keepdims=True)
        return (vetores / comprimentos).astype(np.float32)


def dividir_em_lotes(
    comprimentos: list[int], orcamento: int = ORCAMENTO_LOTE, maximo: int = MAXIMO_LOTE
) -> list[list[int]]:
    """Os índices dos textos em lotes, do mais curto ao mais longo, pelo número de tokens.

    Em ordem crescente, quem entra é sempre o mais longo do lote: ele cabe enquanto
    `(Trechos já no lote + 1) * comprimento dele` não passa do orçamento. Um texto que sozinho
    passa do orçamento vai num lote só dele. Textos de comprimento parecido no mesmo lote
    também desperdiçam menos enchimento.
    """
    lotes: list[list[int]] = []
    lote: list[int] = []
    for i in sorted(range(len(comprimentos)), key=comprimentos.__getitem__):
        if lote and (len(lote) == maximo or (len(lote) + 1) * comprimentos[i] > orcamento):
            lotes.append(lote)
            lote = []
        lote.append(i)
    if lote:
        lotes.append(lote)
    return lotes
