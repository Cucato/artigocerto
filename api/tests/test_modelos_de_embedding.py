"""Catálogo de modelos de embedding, `baixar-modelo` e o Embedder com outros modelos (#69).

O Embedder roda aqui com um modelo de brinquedo: um grafo ONNX que devolve, para cada token, a
linha dele numa tabela pequena, e um tokenizer de palavras inteiras. Assim o pooling pela média,
o enchimento e o truncamento têm resultado exato, sem baixar nenhum modelo de verdade. O
EmbeddingGemma real tem os testes de consistência em test_embedding.py.
"""

import dataclasses
import hashlib
from datetime import UTC, datetime
from pathlib import Path

import httpx2
import numpy as np
import onnx
import pytest
from click import unstyle
from onnx import TensorProto, helper, numpy_helper
from tokenizers import Tokenizer
from tokenizers.models import WordLevel
from tokenizers.pre_tokenizers import WhitespaceSplit
from typer.testing import CliRunner

from artigocerto.__main__ import _diretorio_do_modelo, _embedder_da_indexacao, app
from artigocerto.avaliacao.coleta import AvaliacaoImpossivel
from artigocerto.avaliacao.consultas import DescricaoDaIndexacao
from artigocerto.busca.embedding import (
    ARCTIC_EMBED_M_V2_INT8,
    CATALOGO,
    EMBEDDINGGEMMA,
    EMBEDDINGGEMMA_INT8,
    MODELO_PADRAO,
    MULTILINGUAL_E5_SMALL,
    Embedder,
    ModeloAusente,
    ModeloCorrompido,
    ModeloDeEmbedding,
    Pooling,
    TokenizerSemEnchimento,
    baixar_modelo,
    modelo_por_hash,
)
from artigocerto.config import Configuracao

PALAVRAS = ["<pad>", "<unk>", "q", "p", "a", "b", "c", "d", "e", "f", "g", "h"]
DIMENSAO = 3
# Linhas distintas e sem simetria: a média de linhas diferentes dá vetores diferentes.
TABELA = np.array([[i + 1.0, (i * 7) % 5 - 2.0, (i * i) % 11 * 0.5] for i in range(12)], np.float32)


def sha256(caminho: Path) -> str:
    return hashlib.sha256(caminho.read_bytes()).hexdigest()


def gravar_tokenizer(caminho: Path, *, com_enchimento_e_truncamento: bool = False) -> None:
    tokenizer = Tokenizer(WordLevel({p: i for i, p in enumerate(PALAVRAS)}, unk_token="<unk>"))
    tokenizer.pre_tokenizer = WhitespaceSplit()  # type: ignore[assignment]
    if com_enchimento_e_truncamento:
        # Como o `tokenizer.json` do Arctic: os dois ligados no próprio arquivo.
        tokenizer.enable_padding(pad_id=0, pad_token="<pad>", length=6)
        tokenizer.enable_truncation(2)
    tokenizer.save(str(caminho))


def gravar_grafo(caminho: Path, *, com_tipos: bool = False) -> None:
    """input_ids → a linha de cada token na TABELA (`last_hidden_state`), sem atenção."""
    entradas = [
        helper.make_tensor_value_info("input_ids", TensorProto.INT64, ["lote", "tokens"]),
        helper.make_tensor_value_info("attention_mask", TensorProto.INT64, ["lote", "tokens"]),
    ]
    saidas = [
        helper.make_tensor_value_info(
            "last_hidden_state", TensorProto.FLOAT, ["lote", "tokens", DIMENSAO]
        ),
        # As outras entradas viram saídas para o grafo usá-las: sem uso, o onnxruntime as
        # descartaria, e o teste não veria o Embedder alimentá-las.
        helper.make_tensor_value_info("mascara", TensorProto.INT64, ["lote", "tokens"]),
    ]
    nos = [
        helper.make_node("Gather", ["tabela", "input_ids"], ["last_hidden_state"], axis=0),
        helper.make_node("Identity", ["attention_mask"], ["mascara"]),
    ]
    if com_tipos:
        entradas.append(
            helper.make_tensor_value_info("token_type_ids", TensorProto.INT64, ["lote", "tokens"])
        )
        saidas.append(helper.make_tensor_value_info("tipos", TensorProto.INT64, ["lote", "tokens"]))
        nos.append(helper.make_node("Identity", ["token_type_ids"], ["tipos"]))
    grafo = helper.make_graph(
        nos, "brinquedo", entradas, saidas, [numpy_helper.from_array(TABELA, "tabela")]
    )
    modelo = helper.make_model(grafo, opset_imports=[helper.make_opsetid("", 17)])
    modelo.ir_version = 8
    onnx.save(modelo, str(caminho))


def modelo_de_brinquedo(
    diretorio: Path,
    *,
    maximo_tokens: int = 8,
    com_tipos: bool = False,
    com_enchimento_e_truncamento: bool = False,
) -> ModeloDeEmbedding:
    (diretorio / "onnx").mkdir(parents=True, exist_ok=True)
    gravar_grafo(diretorio / "onnx" / "model.onnx", com_tipos=com_tipos)
    gravar_tokenizer(
        diretorio / "tokenizer.json", com_enchimento_e_truncamento=com_enchimento_e_truncamento
    )
    return ModeloDeEmbedding(
        apelido="brinquedo",
        repositorio="exemplo/brinquedo",
        revisao="abc123",
        arquivos={nome: sha256(diretorio / nome) for nome in ("onnx/model.onnx", "tokenizer.json")},
        grafo="onnx/model.onnx",
        tokenizer="tokenizer.json",
        prompt_pergunta="q ",
        prompt_trecho="p ",
        dimensao=DIMENSAO,
        maximo_tokens=maximo_tokens,
        pooling=Pooling.MEDIA,
    )


def media_normalizada(palavras: str) -> np.ndarray:
    linhas = TABELA[[PALAVRAS.index(p) for p in palavras.split()]]
    media = linhas.mean(axis=0)
    return media / np.linalg.norm(media)


# Catálogo


def test_o_modelo_de_producao_mantem_o_hash_das_indexacoes_existentes() -> None:
    # As Indexações 1 a 4 do banco de dev, e os resultados versionados, registraram este hash. Se
    # ele mudar, o `avaliar` não acha mais o modelo delas no catálogo.
    assert MODELO_PADRAO is EMBEDDINGGEMMA_INT8
    assert EMBEDDINGGEMMA_INT8.hash == (
        "39e68d57ba73d0855548f2fe6ec6cd83417ad70693b02f7cace590d8deba61dd"
    )


def test_cada_modelo_do_catalogo_tem_um_hash_proprio() -> None:
    hashes = [m.hash for m in CATALOGO.values()]

    assert len(set(hashes)) == len(hashes)
    for modelo in CATALOGO.values():
        assert modelo_por_hash(modelo.hash) is modelo
    assert modelo_por_hash("0" * 64) is None


def test_o_catalogo_nao_aceita_escrita_e_serve_de_chave() -> None:
    # Trocar o hash de um arquivo do modelo de produção mudaria a identidade em silêncio.
    with pytest.raises(TypeError):
        EMBEDDINGGEMMA_INT8.arquivos["tokenizer.json"] = "0" * 64  # type: ignore[index]
    assert {MODELO_PADRAO: "produção"}[EMBEDDINGGEMMA_INT8] == "produção"
    assert EMBEDDINGGEMMA != EMBEDDINGGEMMA_INT8


def test_int8_e_float32_do_mesmo_repositorio_sao_modelos_diferentes() -> None:
    # Mesma revisão e mesmo tokenizer; o arquivo dos pesos é outro, e os vetores também.
    assert EMBEDDINGGEMMA.repositorio == EMBEDDINGGEMMA_INT8.repositorio
    assert EMBEDDINGGEMMA.hash != EMBEDDINGGEMMA_INT8.hash
    assert EMBEDDINGGEMMA.derivado is None
    assert EMBEDDINGGEMMA.arquivo_sessao == "onnx/model.onnx"
    assert EMBEDDINGGEMMA_INT8.arquivo_sessao == "onnx/model_quantized_gather.onnx"


@pytest.mark.parametrize("modelo", CATALOGO.values(), ids=lambda m: m.apelido)
def test_o_apelido_e_o_mesmo_do_nome_dos_resultados(modelo: ModeloDeEmbedding) -> None:
    # O diretório do modelo em dados/modelos e o nome do diretório de resultados do `avaliar`
    # usam o mesmo apelido, calculado do que a Indexação registra.
    indexacao = DescricaoDaIndexacao(
        id=1,
        modelo=f"{modelo.repositorio}@{modelo.revisao}",
        hash_modelo=modelo.hash,
        dimensao=modelo.dimensao,
        estrategia_chunking="v1",
        parametros={},
        criada_em=datetime(2026, 12, 15, tzinfo=UTC),
        arquivo_modelo=modelo.arquivo_sessao,
    )

    assert indexacao.apelido_do_modelo == modelo.apelido
    assert modelo.grafo in modelo.arquivos
    assert modelo.tokenizer in modelo.arquivos


# Embedder com outros modelos


def test_media_ignora_o_enchimento_do_lote(tmp_path: Path) -> None:
    embedder = Embedder(tmp_path, modelo_de_brinquedo(tmp_path))

    # No mesmo lote, "a" recebe 4 <pad> para ficar do tamanho de "a b c d e".
    curto, _longo = embedder.vetorizar_trechos(["a", "a b c d e"])
    sozinho = embedder.vetorizar_trechos(["a"])[0]

    np.testing.assert_allclose(curto, media_normalizada("p a"), atol=1e-6)
    np.testing.assert_allclose(curto, sozinho, atol=1e-6)


def test_pergunta_e_trecho_usam_os_prompts_do_modelo(tmp_path: Path) -> None:
    embedder = Embedder(tmp_path, modelo_de_brinquedo(tmp_path))

    np.testing.assert_allclose(
        embedder.vetorizar_perguntas(["b"])[0], media_normalizada("q b"), atol=1e-6
    )
    np.testing.assert_allclose(
        embedder.vetorizar_trechos(["b"])[0], media_normalizada("p b"), atol=1e-6
    )
    assert embedder.identidade.prompt_pergunta == "q "
    assert embedder.identidade.dimensao == DIMENSAO


def test_texto_maior_que_o_contexto_e_cortado_mas_contado_inteiro(tmp_path: Path) -> None:
    embedder = Embedder(tmp_path, modelo_de_brinquedo(tmp_path, maximo_tokens=4))

    assert embedder.contar_tokens("a b c d e f") == 6
    # "p a b c" são os 4 primeiros tokens: o resto não entra no vetor.
    np.testing.assert_allclose(
        embedder.vetorizar_trechos(["a b c d e f"])[0], media_normalizada("p a b c"), atol=1e-6
    )


def test_enchimento_e_truncamento_do_arquivo_do_tokenizer_sao_ignorados(tmp_path: Path) -> None:
    # O tokenizer.json do Arctic vem com truncamento em 512 e enchimento ligados. Aqui, 2 e 6.
    modelo = modelo_de_brinquedo(tmp_path, com_enchimento_e_truncamento=True)
    embedder = Embedder(tmp_path, modelo)

    # Sem desligar, o contador diria 2, e o chunking não dividiria um artigo longo.
    assert embedder.contar_tokens("a b c d e") == 5
    # Sem desligar, o vetor seria a média de "p a" com quatro <pad> do enchimento do arquivo.
    np.testing.assert_allclose(
        embedder.vetorizar_trechos(["a b c"])[0], media_normalizada("p a b c"), atol=1e-6
    )


def test_grafo_que_pede_token_type_ids_recebe_zeros(tmp_path: Path) -> None:
    # O e5-small pede essa entrada; sem ela, o onnxruntime recusa rodar.
    embedder = Embedder(tmp_path, modelo_de_brinquedo(tmp_path, com_tipos=True))

    np.testing.assert_allclose(
        embedder.vetorizar_trechos(["c d"])[0], media_normalizada("p c d"), atol=1e-6
    )


def test_modelo_fora_do_padrao_ausente_ensina_a_baixar_com_o_apelido(tmp_path: Path) -> None:
    with pytest.raises(
        ModeloAusente, match=f"baixar-modelo --modelo {MULTILINGUAL_E5_SMALL.apelido}"
    ):
        Embedder(tmp_path, MULTILINGUAL_E5_SMALL)
    with pytest.raises(ModeloAusente, match="baixar-modelo`"):
        Embedder(tmp_path, MODELO_PADRAO)


def test_arquivo_com_outro_hash_e_recusado(tmp_path: Path) -> None:
    modelo = modelo_de_brinquedo(tmp_path)
    (tmp_path / "tokenizer.json").write_text("{}", encoding="utf-8")

    with pytest.raises(ModeloCorrompido, match=r"tokenizer\.json"):
        Embedder(tmp_path, modelo)


def test_tokenizer_sem_pad_tem_erro_proprio(tmp_path: Path) -> None:
    # O hash confere: dizer "corrompido" mandaria baixar de novo à toa.
    modelo = modelo_de_brinquedo(tmp_path)
    vocabulario = {p: i for i, p in enumerate(PALAVRAS) if p != "<pad>"}
    Tokenizer(WordLevel(vocabulario, unk_token="<unk>")).save(str(tmp_path / "tokenizer.json"))
    arquivos = dict(modelo.arquivos, **{"tokenizer.json": sha256(tmp_path / "tokenizer.json")})
    sem_pad = dataclasses.replace(modelo, arquivos=arquivos)

    with pytest.raises(TokenizerSemEnchimento, match="baixar de novo não resolve"):
        Embedder(tmp_path, sem_pad)


# baixar-modelo


class HuggingFaceFalso:
    """Serve os arquivos do modelo de brinquedo pela URL da revisão fixada."""

    def __init__(self, origem: Path, modelo: ModeloDeEmbedding) -> None:
        self.origem = origem
        self.modelo = modelo
        self.pedidos: list[str] = []
        self.corromper: set[str] = set()

    def __call__(self, pedido: httpx2.Request) -> httpx2.Response:
        self.pedidos.append(str(pedido.url))
        prefixo = f"/{self.modelo.repositorio}/resolve/{self.modelo.revisao}/"
        if not pedido.url.path.startswith(prefixo):
            return httpx2.Response(404)
        nome = pedido.url.path.removeprefix(prefixo)
        conteudo = (self.origem / nome).read_bytes()
        return httpx2.Response(200, content=b"x" + conteudo if nome in self.corromper else conteudo)


def test_baixar_modelo_baixa_da_revisao_fixada_e_confere_o_hash(tmp_path: Path) -> None:
    modelo = modelo_de_brinquedo(tmp_path / "origem")
    hub = HuggingFaceFalso(tmp_path / "origem", modelo)
    destino = tmp_path / "dados" / "modelos" / modelo.apelido

    baixados = baixar_modelo(destino, modelo, httpx2.MockTransport(hub))

    assert sorted(baixados) == sorted(modelo.arquivos)
    assert hub.pedidos == [
        f"https://huggingface.co/exemplo/brinquedo/resolve/abc123/{nome}"
        for nome in modelo.arquivos
    ]
    assert Embedder(destino, modelo).vetorizar_trechos(["a"]).shape == (1, DIMENSAO)


def test_baixar_modelo_de_novo_nao_baixa_o_que_ja_confere(tmp_path: Path) -> None:
    modelo = modelo_de_brinquedo(tmp_path / "origem")
    hub = HuggingFaceFalso(tmp_path / "origem", modelo)
    destino = tmp_path / "modelo"
    baixar_modelo(destino, modelo, httpx2.MockTransport(hub))
    (destino / "tokenizer.json").write_text("{}", encoding="utf-8")
    hub.pedidos.clear()

    baixados = baixar_modelo(destino, modelo, httpx2.MockTransport(hub))

    assert baixados == ["tokenizer.json"]
    assert [p.rsplit("/", 1)[-1] for p in hub.pedidos] == ["tokenizer.json"]


def test_baixar_modelo_corrompido_nao_deixa_arquivo(tmp_path: Path) -> None:
    modelo = modelo_de_brinquedo(tmp_path / "origem")
    hub = HuggingFaceFalso(tmp_path / "origem", modelo)
    hub.corromper.add("tokenizer.json")
    destino = tmp_path / "modelo"

    with pytest.raises(ModeloCorrompido, match=r"tokenizer\.json"):
        baixar_modelo(destino, modelo, httpx2.MockTransport(hub))

    assert not (destino / "tokenizer.json").exists()
    assert not (destino / "tokenizer.json.parcial").exists()


# O modelo que o `avaliar` usa sai da Indexação


def descricao(modelo: ModeloDeEmbedding | None) -> DescricaoDaIndexacao:
    """Uma Indexação feita com `modelo`; sem ele, com um modelo fora do catálogo."""
    return DescricaoDaIndexacao(
        id=7,
        modelo="exemplo/fora@1" if modelo is None else f"{modelo.repositorio}@{modelo.revisao}",
        hash_modelo="f" * 64 if modelo is None else modelo.hash,
        dimensao=768,
        estrategia_chunking="v1",
        parametros={},
        criada_em=datetime(2026, 12, 15, tzinfo=UTC),
    )


def test_outros_modelos_ficam_ao_lado_do_de_producao(tmp_path: Path) -> None:
    configuracao = Configuracao(diretorio_modelo=tmp_path / "modelos" / "embeddinggemma-300m-int8")

    assert _diretorio_do_modelo(configuracao, MODELO_PADRAO) == configuracao.diretorio_modelo
    assert _diretorio_do_modelo(configuracao, ARCTIC_EMBED_M_V2_INT8) == (
        tmp_path / "modelos" / "snowflake-arctic-embed-m-v2-0-int8"
    )


def test_indexar_outro_modelo_so_sem_ativar() -> None:
    # Ativada, a Indexação do e5 deixaria a API em 503: ela vetoriza com o modelo de produção.
    resultado = CliRunner().invoke(app, ["indexar", "--modelo", "multilingual-e5-small"])

    assert resultado.exit_code == 2
    # No GitHub Actions o Typer colore a mensagem e destaca as opções `--...` com códigos ANSI.
    assert "--sem-ativar" in unstyle(resultado.output)


def test_avaliar_vetoriza_com_o_modelo_que_a_indexacao_registrou(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    carregados: list[tuple[Path, ModeloDeEmbedding]] = []
    monkeypatch.setattr(
        "artigocerto.__main__.Embedder", lambda d, m: carregados.append((d, m)) or "embedder"
    )
    configuracao = Configuracao(diretorio_modelo=tmp_path / "embeddinggemma-300m-int8")

    _embedder_da_indexacao(configuracao, descricao(MULTILINGUAL_E5_SMALL))
    _embedder_da_indexacao(configuracao, None)

    assert carregados == [
        (tmp_path / "multilingual-e5-small", MULTILINGUAL_E5_SMALL),
        (configuracao.diretorio_modelo, MODELO_PADRAO),
    ]


def test_indexacao_de_modelo_fora_do_catalogo_impede_a_avaliacao(tmp_path: Path) -> None:
    configuracao = Configuracao(diretorio_modelo=tmp_path)

    with pytest.raises(AvaliacaoImpossivel, match="fora do catálogo"):
        _embedder_da_indexacao(configuracao, descricao(None))
