"""Embedding dentro do processo com ONNX Runtime (ADR 0005).

Pergunta e Trechos passam pelo mesmo modelo, no mesmo formato e no mesmo runtime: um modelo de
embedding exportado em ONNX, numa revisão fixa do Hugging Face, com o hash de cada arquivo
verificado. O de produção é o EmbeddingGemma-300m int8; os outros do `CATALOGO` existem para a
comparação de modelos (#69, docs/conceitos/modelos-de-embedding.md).

O catálogo fica neste arquivo de propósito: o cache de embeddings (`cache_embeddings.py`) põe o
código-fonte do vetorizador na chave, e o contexto e o pooling de cada modelo também decidem os
vetores.

No EmbeddingGemma int8, o onnxruntime roda um grafo derivado do original (`derivar_grafo`), com
os mesmos pesos e os mesmos vetores, que não converte a tabela de embeddings inteira para
float32 a cada inferência (#50).
"""

import hashlib
from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from types import MappingProxyType
from typing import Protocol

import httpx2
import numpy as np
import numpy.typing as npt
import onnxruntime as ort
from tokenizers import Tokenizer

# Um lote ocupa `Trechos * tokens do mais longo` posições (com enchimento), e a memória da
# inferência cresce com elas e, na atenção, com o quadrado do comprimento. Com 8.192 posições o
# pico do embedding fica abaixo de 900 MB (docs/conceitos/embeddings-e-cosseno.md, seção 7).
ORCAMENTO_LOTE = 8192
MAXIMO_LOTE = 16

Vetores = npt.NDArray[np.float32]


class Pooling(StrEnum):
    """Como o vetor do texto sai dos vetores dos tokens (modelos-de-embedding.md, seção 2.6)."""

    NO_GRAFO = "no_grafo"
    """O grafo já devolve o vetor do texto, na saída `sentence_embedding`."""
    MEDIA = "media"
    """O grafo devolve um vetor por token (`last_hidden_state`); a média sai daqui, sem o
    enchimento."""


@dataclass(frozen=True)
class GrafoDerivado:
    """Um grafo que o `baixar-modelo` deriva do original, com os mesmos vetores e hash próprio."""

    arquivo: str
    hash: str


@dataclass(frozen=True, eq=False)
class ModeloDeEmbedding:
    """Tudo o que decide os vetores de um modelo, além do texto.

    Mudar qualquer campo muda os vetores e exige uma nova Indexação. Cada entrada do catálogo é
    única: dois modelos são iguais só se forem o mesmo objeto, e `arquivos` não aceita escrita.
    """

    apelido: str
    """Nome do diretório em `dados/modelos/` e do modelo no nome dos resultados do `avaliar`."""
    repositorio: str
    revisao: str
    arquivos: Mapping[str, str]
    """Os arquivos baixados do repositório, com o sha256 de cada um."""
    grafo: str
    """O grafo ONNX original, um dos `arquivos`."""
    tokenizer: str
    prompt_pergunta: str
    """Os modelos são assimétricos: Pergunta e Trecho entram com prefixos diferentes."""
    prompt_trecho: str
    dimensao: int
    maximo_tokens: int
    """O contexto do modelo: o tokenizer corta o que passa disso."""
    pooling: Pooling
    derivado: GrafoDerivado | None = None

    def __post_init__(self) -> None:
        # Um dict comum deixaria trocar o hash de um arquivo do modelo de produção em silêncio.
        object.__setattr__(self, "arquivos", MappingProxyType(dict(self.arquivos)))

    @property
    def arquivo_sessao(self) -> str:
        """O grafo que o onnxruntime de fato roda."""
        return self.derivado.arquivo if self.derivado else self.grafo

    @property
    def hash(self) -> str:
        """O hash da identidade: grafo, pesos e tokenizer originais definem juntos os vetores.

        O grafo derivado dá os mesmos vetores, então não entra, e as Indexações feitas com o
        grafo original continuam valendo.
        """
        return hashlib.sha256(
            "".join(self.arquivos[n] for n in sorted(self.arquivos)).encode()
        ).hexdigest()


# Prompts de tarefa do EmbeddingGemma, os mesmos no int8 e no float32.
_GEMMA_PERGUNTA = "task: search result | query: "
_GEMMA_TRECHO = "title: none | text: "
_GEMMA = "onnx-community/embeddinggemma-300m-ONNX"
_GEMMA_REVISAO = "5090578d9565bb06545b4552f76e6bc2c93e4a66"
_GEMMA_TOKENIZER = "4dda02faaf32bc91031dc8c88457ac272b00c1016cc679757d1c441b248b9c47"

EMBEDDINGGEMMA_INT8 = ModeloDeEmbedding(
    apelido="embeddinggemma-300m-int8",
    repositorio=_GEMMA,
    revisao=_GEMMA_REVISAO,
    arquivos={
        "onnx/model_quantized.onnx": (
            "172efde319fe1542dc41f31be6154910b05b78f7a861c265c4600eec906bd6d8"
        ),
        "onnx/model_quantized.onnx_data": (
            "705626e28e4c23c82ade34566b4197d97f534c12275fa406dfb71e9937d388c0"
        ),
        "tokenizer.json": _GEMMA_TOKENIZER,
    },
    grafo="onnx/model_quantized.onnx",
    tokenizer="tokenizer.json",
    prompt_pergunta=_GEMMA_PERGUNTA,
    prompt_trecho=_GEMMA_TRECHO,
    dimensao=768,
    maximo_tokens=2048,
    pooling=Pooling.NO_GRAFO,
    # Aponta para o mesmo `model_quantized.onnx_data`.
    derivado=GrafoDerivado(
        "onnx/model_quantized_gather.onnx",
        "dbc127ba0052199910051dab170c3632d922fd08ba4118b8b979f2da664d7971",
    ),
)

EMBEDDINGGEMMA = ModeloDeEmbedding(
    apelido="embeddinggemma-300m",
    repositorio=_GEMMA,
    revisao=_GEMMA_REVISAO,
    arquivos={
        "onnx/model.onnx": "ea91fd315a7c152d427d231746f0f811a1ac93beaba656abfdf2b24e091265e4",
        "onnx/model.onnx_data": (
            "ef835ae565d8695236652475903078e8ed794c7c35faf1164d78ec3238e8a88d"
        ),
        "tokenizer.json": _GEMMA_TOKENIZER,
    },
    grafo="onnx/model.onnx",
    tokenizer="tokenizer.json",
    prompt_pergunta=_GEMMA_PERGUNTA,
    prompt_trecho=_GEMMA_TRECHO,
    dimensao=768,
    maximo_tokens=2048,
    pooling=Pooling.NO_GRAFO,
)

MULTILINGUAL_E5_BASE = ModeloDeEmbedding(
    apelido="multilingual-e5-base",
    repositorio="intfloat/multilingual-e5-base",
    revisao="d128750597153bb5987e10b1c3493a34e5a4502a",
    arquivos={
        "onnx/model.onnx": "84a4d426f7e87a6bf5bf195f0bae2c4a7d15f675b23ca96f42fab8326d7a77aa",
        "onnx/tokenizer.json": ("62c24cdc13d4c9952d63718d6c9fa4c287974249e16b7ade6d5a85e7bbb75626"),
    },
    grafo="onnx/model.onnx",
    tokenizer="onnx/tokenizer.json",
    prompt_pergunta="query: ",
    prompt_trecho="passage: ",
    dimensao=768,
    maximo_tokens=512,
    pooling=Pooling.MEDIA,
)

MULTILINGUAL_E5_SMALL = ModeloDeEmbedding(
    apelido="multilingual-e5-small",
    repositorio="intfloat/multilingual-e5-small",
    revisao="614241f622f53c4eeff9890bdc4f31cfecc418b3",
    arquivos={
        "onnx/model.onnx": "ca456c06b3a9505ddfd9131408916dd79290368331e7d76bb621f1cba6bc8665",
        "onnx/tokenizer.json": ("0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39"),
    },
    grafo="onnx/model.onnx",
    tokenizer="onnx/tokenizer.json",
    prompt_pergunta="query: ",
    prompt_trecho="passage: ",
    dimensao=384,
    maximo_tokens=512,
    pooling=Pooling.MEDIA,
)

ARCTIC_EMBED_M_V2_INT8 = ModeloDeEmbedding(
    apelido="snowflake-arctic-embed-m-v2-0-int8",
    repositorio="Snowflake/snowflake-arctic-embed-m-v2.0",
    revisao="95c2741480856aa9666782eb4afe11959938017f",
    arquivos={
        "onnx/model_quantized.onnx": (
            "03d923bb1850ebdccb068e2f3abd8aa43fe81c50d07d037ef103fe3d0fb78e3b"
        ),
        "tokenizer.json": "f1cc44ad7faaeec47241864835473fd5403f2da94673f3f764a77ebcb0a803ec",
    },
    grafo="onnx/model_quantized.onnx",
    tokenizer="tokenizer.json",
    # Só a Pergunta tem prefixo. O pooling (o vetor do primeiro token) está dentro do grafo.
    prompt_pergunta="query: ",
    prompt_trecho="",
    dimensao=768,
    maximo_tokens=8192,
    pooling=Pooling.NO_GRAFO,
)

CATALOGO = {
    m.apelido: m
    for m in (
        EMBEDDINGGEMMA_INT8,
        EMBEDDINGGEMMA,
        MULTILINGUAL_E5_BASE,
        MULTILINGUAL_E5_SMALL,
        ARCTIC_EMBED_M_V2_INT8,
    )
}
MODELO_PADRAO = EMBEDDINGGEMMA_INT8
"""O modelo de produção: o da API e o padrão da CLI."""


def modelo_por_hash(hash_modelo: str) -> ModeloDeEmbedding | None:
    """O modelo do catálogo com este hash de identidade, o que uma Indexação registra."""
    return next((m for m in CATALOGO.values() if m.hash == hash_modelo), None)


class ModeloAusente(Exception):
    def __init__(self, diretorio: Path, modelo: ModeloDeEmbedding = MODELO_PADRAO) -> None:
        opcao = "" if modelo is MODELO_PADRAO else f" --modelo {modelo.apelido}"
        super().__init__(
            f"modelo de embedding não encontrado em {diretorio}; "
            f"rode `python -m artigocerto baixar-modelo{opcao}`"
        )


class ModeloCorrompido(Exception):
    def __init__(self, arquivo: str) -> None:
        super().__init__(f"hash de {arquivo} não confere com a revisão fixada")


class TokenizerSemEnchimento(Exception):
    def __init__(self, arquivo: str) -> None:
        super().__init__(
            f"{arquivo} não tem o token <pad>, que o Embedder usa para encher os lotes;"
            " o hash confere, então baixar de novo não resolve"
        )


class GrafoInesperado(Exception):
    """O grafo original não tem a forma que `derivar_grafo` sabe reescrever."""


class Vetorizador(Protocol):
    """O que a indexação e a API usam do Embedder (os testes injetam um falso)."""

    identidade: "IdentidadeDoModelo"

    def contar_tokens(self, texto: str) -> int: ...

    def posicoes_dos_tokens(self, texto: str) -> list[tuple[int, int]]: ...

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


def baixar_modelo(
    destino: Path,
    modelo: ModeloDeEmbedding = MODELO_PADRAO,
    transporte: httpx2.BaseTransport | None = None,
) -> list[str]:
    """Baixa os arquivos que faltam ou estão corrompidos; devolve os que foram baixados.

    Cada arquivo vem da revisão fixada e só fica no disco se o hash conferir. Se o modelo tem um
    grafo derivado, ele é derivado depois e conferido do mesmo jeito.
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
    derivado = modelo.derivado
    if derivado is None:
        return baixados
    sessao = destino / derivado.arquivo
    if not (sessao.exists() and _sha256(sessao) == derivado.hash):
        conteudo = derivar_grafo(destino, modelo.grafo)
        if hashlib.sha256(conteudo).hexdigest() != derivado.hash:
            raise GrafoInesperado(
                "a derivação deu outros bytes; o onnx ou o protobuf mudaram de versão? "
                "Confira se os vetores continuam iguais antes de atualizar o hash do derivado"
            )
        parcial = sessao.with_name(sessao.name + ".parcial")
        parcial.write_bytes(conteudo)
        parcial.replace(sessao)
        baixados.append(derivado.arquivo)
    return baixados


def derivar_grafo(diretorio: Path, grafo_original: str) -> bytes:
    """O grafo original com o `Gather` da tabela de embeddings antes do `DequantizeLinear`.

    No original, a tabela (262.144 tokens por 768 dimensões, em int8) passa inteira pelo
    `DequantizeLinear` e só depois o `Gather` escolhe as linhas dos tokens: cerca de 805 MB em
    float32 a cada inferência. Escolher as linhas em int8 e converter só elas dá os mesmos
    números, porque a conversão é elemento a elemento: `(q - zero_point) * escala`, com escala e
    zero point únicos para a tabela inteira. Os pesos continuam no `model_quantized.onnx_data`
    original.

    A reescrita é a do grafo do EmbeddingGemma int8: os nomes dos nós são os dele. Em outro grafo,
    ela para com `GrafoInesperado` em vez de derivar algo diferente.
    """
    # Só o `baixar-modelo` deriva o grafo: a API e os outros comandos não importam o onnx.
    import onnx
    from onnx import helper, numpy_helper

    modelo = onnx.load(str(diretorio / grafo_original), load_external_data=False)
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
    def __init__(self, diretorio: Path, modelo: ModeloDeEmbedding = MODELO_PADRAO) -> None:
        for nome, esperado in modelo.arquivos.items():
            caminho = diretorio / nome
            if not caminho.exists():
                raise ModeloAusente(diretorio, modelo)
            if _sha256(caminho) != esperado:
                raise ModeloCorrompido(nome)
        if modelo.derivado is not None:
            derivado = diretorio / modelo.derivado.arquivo
            if not derivado.exists():
                raise ModeloAusente(diretorio, modelo)
            if _sha256(derivado) != modelo.derivado.hash:
                raise ModeloCorrompido(modelo.derivado.arquivo)
        self._modelo = modelo
        arquivo_tokenizer = str(diretorio / modelo.tokenizer)
        # O `tokenizer.json` pode trazer enchimento e truncamento ligados (o do Arctic traz os
        # dois, com 512 tokens): o enchimento é feito à mão, nos lotes, e o truncamento é o do
        # contexto do modelo.
        self._tokenizer = Tokenizer.from_file(arquivo_tokenizer)
        self._tokenizer.no_padding()
        self._tokenizer.enable_truncation(modelo.maximo_tokens)
        enchimento = self._tokenizer.token_to_id("<pad>")
        if enchimento is None:
            raise TokenizerSemEnchimento(modelo.tokenizer)
        self._enchimento = enchimento
        # Para contar, sem truncamento: um artigo de 3.000 tokens precisa aparecer como 3.000.
        self._contador = Tokenizer.from_file(arquivo_tokenizer)
        self._contador.no_padding()
        self._contador.no_truncation()
        self._sessao = ort.InferenceSession(
            str(diretorio / modelo.arquivo_sessao),
            providers=["CPUExecutionProvider"],
        )
        # O e5-small pede `token_type_ids`; num modelo com um tipo de token só, ela é toda zero.
        self._com_tipos = any(e.name == "token_type_ids" for e in self._sessao.get_inputs())
        self._saida = (
            "sentence_embedding" if modelo.pooling is Pooling.NO_GRAFO else "last_hidden_state"
        )
        self.identidade = IdentidadeDoModelo(
            modelo=f"{modelo.repositorio}@{modelo.revisao}",
            runtime=f"onnxruntime {ort.__version__}",
            arquivo=modelo.arquivo_sessao,
            hash=modelo.hash,
            prompt_pergunta=modelo.prompt_pergunta,
            prompt_trecho=modelo.prompt_trecho,
            dimensao=modelo.dimensao,
        )

    def contar_tokens(self, texto: str) -> int:
        """Tokens do texto no tokenizer do modelo, sem prompt nem tokens especiais."""
        return len(self._contador.encode(texto, add_special_tokens=False).ids)

    def posicoes_dos_tokens(self, texto: str) -> list[tuple[int, int]]:
        """Onde cada token do texto começa e termina, em caracteres; para o chunking ingênuo."""
        return list(self._contador.encode(texto, add_special_tokens=False).offsets)

    def vetorizar_perguntas(self, perguntas: list[str]) -> Vetores:
        return self._vetorizar([self._modelo.prompt_pergunta + p for p in perguntas])

    def vetorizar_trechos(self, trechos: list[str]) -> Vetores:
        return self._vetorizar([self._modelo.prompt_trecho + t for t in trechos])

    def _vetorizar(self, textos: list[str]) -> Vetores:
        dimensao = self._modelo.dimensao
        if not textos:
            return np.zeros((0, dimensao), dtype=np.float32)
        # Só os ids, tokenizados em blocos: os objetos que o `encode_batch` devolve para os
        # milhares de Trechos do Acervo de uma vez ocupariam uns 200 MB.
        tokens_por_texto = [
            np.array(codificado.ids, dtype=np.int64)
            for inicio in range(0, len(textos), 256)
            for codificado in self._tokenizer.encode_batch(textos[inicio : inicio + 256])
        ]
        vetores = np.zeros((len(textos), dimensao), dtype=np.float32)
        for indices in dividir_em_lotes([len(t) for t in tokens_por_texto]):
            comprimento = max(len(tokens_por_texto[i]) for i in indices)
            # Enchimento à direita, até o mais longo do lote; a máscara manda o modelo ignorá-lo.
            ids = np.full((len(indices), comprimento), self._enchimento, dtype=np.int64)
            mascara = np.zeros_like(ids)
            for linha, i in enumerate(indices):
                tokens = tokens_por_texto[i]
                ids[linha, : len(tokens)] = tokens
                mascara[linha, : len(tokens)] = 1
            entradas = {"input_ids": ids, "attention_mask": mascara}
            if self._com_tipos:
                entradas["token_type_ids"] = np.zeros_like(ids)
            (saida,) = self._sessao.run([self._saida], entradas)
            if self._modelo.pooling is Pooling.MEDIA:
                # A média só dos tokens do texto: o enchimento tem máscara 0 e fica de fora.
                pesos = mascara[:, :, np.newaxis].astype(np.float32)
                saida = (saida * pesos).sum(axis=1) / pesos.sum(axis=1)
            vetores[indices] = saida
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
