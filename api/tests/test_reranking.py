"""Reranking com cross-encoder (#109): a ordem, a Recusa, o catálogo e a consistência do modelo.

O `recuperar` roda com um reranker falso, para fixar a ordem que ele devolve; os rerankers de
verdade têm o teste de consistência no fim, contra as pontuações da implementação de referência
(transformers e PyTorch, em float32), gravadas em `fixtures/reranking_referencia.json`. Sem o
modelo baixado, esse teste pula, exceto para os apelidos de EXIGIR_RERANKERS. O CI não baixa
nenhum (ADR 0013): a conferência é feita na máquina de quem mexe no reranker.
Conceito em docs/conceitos/reranking.md.
"""

import dataclasses
import json
import os
from collections.abc import Sequence
from pathlib import Path

import httpx2
import numpy as np
import psycopg
import pytest
from click import unstyle
from psycopg import AsyncConnection
from typer.testing import CliRunner

from artigocerto.__main__ import _diretorio_do_reranker, app
from artigocerto.avaliacao.calibracao import CalibracaoImpossivel, juntar
from artigocerto.avaliacao.coleta import coletar
from artigocerto.avaliacao.comparacao import comparar
from artigocerto.avaliacao.metricas import calcular_metricas
from artigocerto.avaliacao.relatorio import Execucao, gravar_resultados, ler_execucao
from artigocerto.busca.chunking import ArtigoParaChunking, TrechoNovo
from artigocerto.busca.consultas import (
    IndexacaoAtiva,
    TrechoSimilar,
    obter_indexacao_ativa,
)
from artigocerto.busca.embedding import ModeloCorrompido, Vetores
from artigocerto.busca.indexacao import indexar
from artigocerto.busca.reranking import (
    CATALOGO_RERANKING,
    ModeloDeReranking,
    Pontuacoes,
    Reranker,
    RerankerAusente,
    Reranking,
    baixar_reranker,
    reordenar,
    uma_janela_por_artigo,
)
from artigocerto.config import Configuracao
from artigocerto.resposta.fluxo import recuperar
from tests.apoio import VetorizadorFalso
from tests.test_avaliacao import (
    ARREPENDIMENTO,
    BOLO,
    BuscaFalsa,
    avaliar_bolo,
    banco_indexado,  # noqa: F401 (fixture)
    conectar,
    execucao,
)

pytestmark = pytest.mark.anyio

REFERENCIA = json.loads(
    (Path(__file__).parent / "fixtures" / "reranking_referencia.json").read_text("utf-8")
)


# Ordem: função pura


def test_reordena_da_maior_pontuacao_para_a_menor() -> None:
    assert reordenar(["a", "b", "c"], [0.1, 3.0, -2.0]) == ["b", "a", "c"]


def test_no_empate_fica_a_ordem_da_busca() -> None:
    assert reordenar(["a", "b", "c", "d"], [1.0, 2.0, 1.0, 2.0]) == ["b", "d", "a", "c"]
    assert reordenar(["a", "b", "c"], [0.0, 0.0, 0.0]) == ["a", "b", "c"]


def test_reordenar_sem_itens_e_lista_vazia() -> None:
    assert reordenar([], []) == []


def test_pontuacoes_a_mais_ou_a_menos_sao_erro() -> None:
    with pytest.raises(ValueError, match="2 itens e 1 pontuações"):
        reordenar(["a", "b"], [1.0])


def test_uma_janela_por_artigo_manda_as_repetidas_para_o_fim() -> None:
    # Três janelas do artigo 7 no topo: só a primeira fica, e as outras vão para o fim, na ordem.
    itens = ["7a", "7b", "3", "7c", "5"]

    assert uma_janela_por_artigo(itens, [7, 7, 3, 7, 5]) == ["7a", "3", "5", "7b", "7c"]


def test_uma_janela_por_artigo_nao_mexe_em_artigos_distintos() -> None:
    assert uma_janela_por_artigo(["a", "b", "c"], [1, 2, 3]) == ["a", "b", "c"]


# O recuperar com o reranker


class RerankerFalso:
    """Pontua cada Trecho pela posição de uma palavra numa lista; grava o que recebeu."""

    def __init__(self, *preferidas: str) -> None:
        self.preferidas = preferidas
        self.chamadas: list[tuple[str, list[str]]] = []

    def pontuar(self, pergunta: str, trechos: Sequence[str]) -> Pontuacoes:
        self.chamadas.append((pergunta, list(trechos)))
        return np.array(
            [
                -next((i for i, p in enumerate(self.preferidas) if p in t), len(self.preferidas))
                for t in trechos
            ],
            dtype=np.float32,
        )


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


TRES = ("art39", "art49", "art6")
"""A ordem da busca falsa, com distâncias 0,1, 0,2 e 0,3."""


async def _ativa(conexao: AsyncConnection) -> IndexacaoAtiva:
    ativa = await obter_indexacao_ativa(conexao)
    assert ativa is not None
    return ativa


async def test_reranker_reordena_os_trechos_e_le_o_texto_gravado(banco_indexado: str) -> None:  # noqa: F811
    # O `um_trecho_por_artigo` grava "Art. 49. ..." como texto: o reranker põe o 49 na frente.
    reranker = RerankerFalso("Art. 49.")
    async with await conectar(banco_indexado) as conexao:
        sem = await recuperar(
            conexao, VetorizadorFalso(), await _ativa(conexao), "x", buscar=BuscaFalsa(*TRES)
        )
        com = await recuperar(
            conexao,
            VetorizadorFalso(),
            await _ativa(conexao),
            "x",
            buscar=BuscaFalsa(*TRES),
            reranking=Reranking(reranker),
        )

    assert [t.artigo_id_citavel for t in sem.trechos] == ["cdc:art39", "cdc:art49", "cdc:art6"]
    # O 49 sobe; os outros dois empatam e ficam na ordem da busca.
    assert [t.artigo_id_citavel for t in com.trechos] == ["cdc:art49", "cdc:art39", "cdc:art6"]
    ((pergunta, textos),) = reranker.chamadas
    assert pergunta == "x"
    assert [t.split(" ", 2)[1] for t in textos] == ["39.", "49.", "6º"]
    # Cada Trecho continua com a distância dele, e as distâncias da busca não mudam de ordem.
    assert [round(t.distancia, 1) for t in com.trechos] == [0.2, 0.1, 0.3]
    assert com.distancias == sem.distancias


async def test_reranker_nao_muda_a_recusa(banco_indexado: str) -> None:  # noqa: F811
    """O corte vem antes do reranker: os mesmos Trechos passam, e a Recusa pelo corte é a mesma."""
    reranker = RerankerFalso("Art. 49.")
    async with await conectar(banco_indexado) as conexao:
        ativa = await _ativa(conexao)
        resultados = {}
        for corte in (0.05, 0.15, 0.25, 2.0):
            for reranking in (None, Reranking(reranker)):
                recuperacao = await recuperar(
                    conexao,
                    VetorizadorFalso(),
                    ativa,
                    "x",
                    buscar=BuscaFalsa(*TRES),
                    corte_distancia=corte,
                    reranking=reranking,
                )
                resultados[corte, reranking is None] = recuperacao

    for corte in (0.05, 0.15, 0.25, 2.0):
        sem, com = resultados[corte, True], resultados[corte, False]
        assert {t.trecho_id for t in com.trechos} == {t.trecho_id for t in sem.trechos}
        assert com.distancias == sem.distancias
    # Abaixo do 1º Trecho, nada passa: Recusa sem chamar o reranker. Com um Trecho só, também
    # não há o que reordenar.
    assert resultados[0.05, False].trechos == []
    assert len(reranker.chamadas) == 2


async def test_coleta_com_reranker_mede_a_ordem_dele(banco_indexado: str) -> None:  # noqa: F811
    reranker = RerankerFalso("Art. 49.")
    async with await conectar(banco_indexado) as conexao:
        coleta = await coletar(
            conexao,
            [ARREPENDIMENTO, BOLO],
            VetorizadorFalso(),
            None,
            buscar=BuscaFalsa("art6", "art49"),
            reranking=Reranking(reranker),
        )

    arrependimento, bolo = coleta.resultados
    assert [t.artigo for t in arrependimento.trechos] == ["cdc:art49", "cdc:art6"]
    assert calcular_metricas(coleta.resultados).mrr == 1.0
    assert [t.artigo for t in bolo.trechos] == ["cdc:art49", "cdc:art6"]


def duas_janelas_por_artigo(
    artigo: ArtigoParaChunking, contar_tokens: object, limite: int, janela: int
) -> list[TrechoNovo]:
    """Chunking falso: duas janelas de cada artigo, cada uma com todos os Dispositivos dele."""
    texto = " ".join(d.texto_vigente for d in artigo.dispositivos)
    ids = tuple(d.id_local for d in artigo.dispositivos)
    return [
        TrechoNovo(texto=f"{artigo.artigo.rotulo} janela {n}: {texto}", dispositivos=ids)
        for n in (1, 2)
    ]


async def janelas_do_cdc(
    conexao: AsyncConnection, indexacao: IndexacaoAtiva, vetor: Vetores, limite: int
) -> list[TrechoSimilar]:
    """Busca falsa: as duas janelas do art. 6 e as duas do art. 39, nesta ordem."""
    cursor = await conexao.execute(
        "SELECT t.id FROM trecho t JOIN dispositivo a ON a.id = t.artigo_id"
        " JOIN norma n ON n.id = a.norma_id"
        " WHERE t.indexacao_id = %s AND n.slug = 'cdc' AND a.id_local IN ('art6', 'art39')"
        " ORDER BY a.ordem, t.id",
        (indexacao.id,),
    )
    ids = [i for (i,) in await cursor.fetchall()]
    return [TrechoSimilar(i, 0.1 * (posicao + 1)) for posicao, i in enumerate(ids)]


@pytest.mark.parametrize(
    ("uma_por_artigo", "esperado"),
    [(False, ["6/1", "6/2", "39/1", "39/2"]), (True, ["6/1", "39/1", "6/2", "39/2"])],
    ids=["sem-variante", "variante"],
)
async def test_variante_deixa_uma_janela_por_artigo_no_topo(
    banco_com_acervo: str, uma_por_artigo: bool, esperado: list[str]
) -> None:
    with psycopg.connect(banco_com_acervo, autocommit=True) as conexao:
        indexar(conexao, VetorizadorFalso(), duas_janelas_por_artigo)
    # O reranker prefere o art. 6: as duas janelas dele ficam no topo, juntas.
    reranker = RerankerFalso("Art. 6º")
    async with await conectar(banco_com_acervo) as conexao:
        recuperacao = await recuperar(
            conexao,
            VetorizadorFalso(),
            await _ativa(conexao),
            "x",
            buscar=janelas_do_cdc,
            reranking=Reranking(reranker, uma_janela_por_artigo=uma_por_artigo),
        )

    # A distância diz a janela: 0,1 e 0,2 são as do art. 6; 0,3 e 0,4, as do art. 39.
    janelas = {0.1: "6/1", 0.2: "6/2", 0.3: "39/1", 0.4: "39/2"}
    assert [janelas[round(t.distancia, 1)] for t in recuperacao.trechos] == esperado


# Resultados versionados


async def coleta_com_reranker(url: str) -> Execucao:
    async with await conectar(url) as conexao:
        coleta = await coletar(
            conexao,
            [ARREPENDIMENTO],
            VetorizadorFalso(),
            None,
            buscar=BuscaFalsa("art6", "art49"),
            reranking=Reranking(RerankerFalso("Art. 49.")),
        )
    return execucao(coleta, calcular_metricas(coleta.resultados), None)


@pytest.mark.parametrize(
    ("uma_por_artigo", "sufixo"),
    [
        (False, "fumaca_recuperacao_rerank-mmarco"),
        (True, "fumaca_recuperacao_rerank-mmarco_janela-por-artigo"),
    ],
    ids=["reranker", "variante"],
)
async def test_reranker_entra_no_nome_no_json_e_na_tabela(
    banco_indexado: str,  # noqa: F811
    tmp_path: Path,
    uma_por_artigo: bool,
    sufixo: str,
) -> None:
    base = await coleta_com_reranker(banco_indexado)
    com_reranker = dataclasses.replace(
        base, reranker="mmarco", uma_janela_por_artigo=uma_por_artigo
    )

    destino = gravar_resultados(tmp_path, com_reranker)

    assert destino.name.endswith(sufixo)
    lida = ler_execucao(destino)
    assert (lida.reranker, lida.uma_janela_por_artigo) == ("mmarco", uma_por_artigo)
    tabela = (destino / "resultados.md").read_text(encoding="utf-8")
    assert "- Reranker: mmarco" in tabela
    assert ("uma janela por artigo" in tabela) is uma_por_artigo


async def test_resultado_antigo_e_sem_reranker(banco_indexado: str, tmp_path: Path) -> None:  # noqa: F811
    destino = gravar_resultados(tmp_path, await coleta_com_reranker(banco_indexado))
    dados = json.loads((destino / "resultados.json").read_text(encoding="utf-8"))
    del dados["reranker"], dados["uma_janela_por_artigo"]
    (destino / "resultados.json").write_text(json.dumps(dados), encoding="utf-8")

    lida = ler_execucao(destino)

    assert (lida.reranker, lida.uma_janela_por_artigo) == (None, False)
    assert "fumaca_recuperacao" in destino.name and "rerank" not in destino.name


async def test_comparar_mostra_o_reranker(banco_indexado: str) -> None:  # noqa: F811
    base = await coleta_com_reranker(banco_indexado)
    com = dataclasses.replace(base, reranker="mmarco")

    tabela = comparar([("sem", base), ("com", com)])

    assert "| Reranker | nenhum | mmarco |" in tabela


async def test_calibrar_corte_recusa_execucao_com_reranker(banco_indexado: str) -> None:  # noqa: F811
    base = await coleta_com_reranker(banco_indexado)
    com = dataclasses.replace(base, reranker="mmarco")

    with pytest.raises(CalibracaoImpossivel, match="reranker mmarco"):
        juntar([base, com], maior_corte=0.75)


# CLI


def texto_corrido(saida: str) -> str:
    """A saída sem cores e sem as bordas da caixa de erro do typer, com os espaços juntos.

    No CI, o rich colore a saída, e as cores quebram a frase no meio.
    """
    return " ".join(unstyle(saida).replace("│", " ").split())


def test_avaliar_com_reranker_grava_o_nome_dele(
    banco_indexado: str,  # noqa: F811
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    carregados: list[tuple[Path, str]] = []

    def reranker_falso(diretorio: Path, modelo: ModeloDeReranking) -> RerankerFalso:
        carregados.append((diretorio, modelo.apelido))
        return RerankerFalso()

    monkeypatch.setattr("artigocerto.__main__.Reranker", reranker_falso)
    apelido = "mmarco-mminilmv2-l12-h384-v1-int8"

    codigo, saida = avaliar_bolo(banco_indexado, tmp_path, monkeypatch, "--rerank", apelido)

    assert codigo == 0, saida
    ((diretorio, carregado),) = carregados
    assert carregado == apelido
    assert diretorio == Configuracao().diretorio_modelo.parent / apelido
    (destino,) = (tmp_path / "resultados").iterdir()
    assert destino.name.endswith(f"_recuperacao_rerank-{apelido}")
    dados = json.loads((destino / "resultados.json").read_text(encoding="utf-8"))
    assert dados["reranker"] == apelido


@pytest.mark.parametrize(
    ("extras", "mensagem"),
    [
        (["--rerank", "nenhum-desses"], "não está no catálogo de rerankers"),
        (["--uma-janela-por-artigo"], "use junto com --rerank"),
    ],
    ids=["fora-do-catalogo", "variante-sem-reranker"],
)
def test_avaliar_recusa_reranker_invalido(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, extras: list[str], mensagem: str
) -> None:
    codigo, saida = avaliar_bolo("postgresql://ninguem", tmp_path, monkeypatch, *extras)

    assert codigo == 2
    assert mensagem in texto_corrido(saida)


def test_avaliar_sem_o_reranker_baixado_ensina_a_baixar(
    banco_indexado: str,  # noqa: F811
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DIRETORIO_MODELO", str(tmp_path / "modelos" / "embedding"))
    apelido = "bge-reranker-v2-m3-int8"

    codigo, saida = avaliar_bolo(banco_indexado, tmp_path, monkeypatch, "--rerank", apelido)

    assert codigo == 1
    assert f"baixar-modelo --reranker {apelido}" in texto_corrido(saida)
    assert not (tmp_path / "resultados").exists()


def test_baixar_modelo_nao_aceita_modelo_e_reranker_juntos() -> None:
    resultado = CliRunner().invoke(
        app, ["baixar-modelo", "--modelo", "multilingual-e5-small", "--reranker", "x"]
    )

    assert resultado.exit_code == 2
    assert "um modelo por vez" in texto_corrido(resultado.output)


# baixar-modelo --reranker


def reranker_de_brinquedo(origem: Path) -> ModeloDeReranking:
    """Dois arquivos quaisquer, com o hash de cada um: o download não abre o modelo."""
    import hashlib

    (origem / "onnx").mkdir(parents=True)
    (origem / "onnx" / "model.onnx").write_bytes(b"grafo")
    (origem / "tokenizer.json").write_bytes(b"{}")
    return ModeloDeReranking(
        apelido="brinquedo",
        repositorio="exemplo/reranker",
        revisao="abc123",
        arquivos={
            nome: hashlib.sha256((origem / nome).read_bytes()).hexdigest()
            for nome in ("onnx/model.onnx", "tokenizer.json")
        },
        grafo="onnx/model.onnx",
        tokenizer="tokenizer.json",
    )


def hub_falso(origem: Path, modelo: ModeloDeReranking, pedidos: list[str], corromper: str = ""):  # type: ignore[no-untyped-def]
    def responder(pedido: httpx2.Request) -> httpx2.Response:
        pedidos.append(str(pedido.url))
        prefixo = f"/{modelo.repositorio}/resolve/{modelo.revisao}/"
        nome = pedido.url.path.removeprefix(prefixo)
        conteudo = (origem / nome).read_bytes()
        return httpx2.Response(200, content=b"x" + conteudo if nome == corromper else conteudo)

    return httpx2.MockTransport(responder)


def test_baixar_reranker_baixa_da_revisao_fixada_e_confere_o_hash(tmp_path: Path) -> None:
    modelo = reranker_de_brinquedo(tmp_path / "origem")
    pedidos: list[str] = []
    destino = tmp_path / "modelos" / modelo.apelido

    baixados = baixar_reranker(destino, modelo, hub_falso(tmp_path / "origem", modelo, pedidos))
    de_novo = baixar_reranker(destino, modelo, hub_falso(tmp_path / "origem", modelo, pedidos))

    assert sorted(baixados) == ["onnx/model.onnx", "tokenizer.json"]
    assert de_novo == []
    assert pedidos == [
        f"https://huggingface.co/exemplo/reranker/resolve/abc123/{nome}" for nome in modelo.arquivos
    ]


def test_baixar_reranker_corrompido_nao_deixa_arquivo(tmp_path: Path) -> None:
    modelo = reranker_de_brinquedo(tmp_path / "origem")
    transporte = hub_falso(tmp_path / "origem", modelo, [], corromper="tokenizer.json")
    destino = tmp_path / "modelo"

    with pytest.raises(ModeloCorrompido, match=r"tokenizer\.json"):
        baixar_reranker(destino, modelo, transporte)

    assert not (destino / "tokenizer.json").exists()
    assert not (destino / "tokenizer.json.parcial").exists()


def test_reranker_ausente_ou_corrompido(tmp_path: Path) -> None:
    modelo = reranker_de_brinquedo(tmp_path / "origem")

    with pytest.raises(RerankerAusente, match="baixar-modelo --reranker brinquedo"):
        Reranker(tmp_path / "vazio", modelo)
    (tmp_path / "origem" / "tokenizer.json").write_bytes(b"[]")
    with pytest.raises(ModeloCorrompido, match=r"tokenizer\.json"):
        Reranker(tmp_path / "origem", modelo)


def test_catalogo_nao_aceita_trocar_um_hash() -> None:
    modelo = next(iter(CATALOGO_RERANKING.values()))

    with pytest.raises(TypeError):
        modelo.arquivos["tokenizer.json"] = "0" * 64  # type: ignore[index]


# Consistência com a implementação de referência


def reranker_real(apelido: str) -> Reranker:
    modelo = CATALOGO_RERANKING[apelido]
    try:
        return Reranker(_diretorio_do_reranker(Configuracao(), modelo), modelo)
    except RerankerAusente:
        exigidos = os.environ.get("EXIGIR_RERANKERS", "").split(",")
        if apelido in exigidos:
            raise
        pytest.skip(f"reranker {apelido} não baixado")


def test_referencia_cobre_o_catalogo_nas_revisoes_fixadas() -> None:
    assert set(REFERENCIA["modelos"]) == set(CATALOGO_RERANKING)
    for apelido, referencia in REFERENCIA["modelos"].items():
        assert len(referencia["logits"]) == len(REFERENCIA["pares"])
        assert referencia["revisao_onnx"] == CATALOGO_RERANKING[apelido].revisao


@pytest.mark.parametrize("apelido", sorted(CATALOGO_RERANKING))
def test_pontuacoes_batem_com_a_referencia(apelido: str) -> None:
    reranker = reranker_real(apelido)
    referencia = REFERENCIA["modelos"][apelido]
    esperado = np.array(referencia["logits"], dtype=np.float32)
    pares = REFERENCIA["pares"]

    obtido = np.concatenate([reranker.pontuar(p["pergunta"], [p["trecho"]]) for p in pares])

    # A referência é float32: a tolerância do float32 é 1e-4, e a do int8 cobre a quantização.
    assert float(np.max(np.abs(obtido - esperado))) < referencia["tolerancia"]
    # A ordem dos Trechos de cada Pergunta é a da referência.
    for pergunta in dict.fromkeys(p["pergunta"] for p in pares):
        indices = [i for i, p in enumerate(pares) if p["pergunta"] == pergunta]
        assert reordenar(indices, obtido[indices].tolist()) == reordenar(
            indices, esperado[indices].tolist()
        )


@pytest.mark.parametrize("apelido", sorted(CATALOGO_RERANKING))
def test_pontuacao_de_um_par_nao_depende_dos_outros(apelido: str) -> None:
    # Int8 dinâmico: num lote, a escala da ativação dependeria dos vizinhos (reranking.md, 7).
    reranker = reranker_real(apelido)
    pergunta = REFERENCIA["pares"][2]["pergunta"]
    trechos = [p["trecho"] for p in REFERENCIA["pares"]]

    juntos = reranker.pontuar(pergunta, trechos)
    sozinhos = np.concatenate([reranker.pontuar(pergunta, [t]) for t in trechos])

    assert juntos.tolist() == sozinhos.tolist()
    assert reranker.pontuar(pergunta, []).shape == (0,)
