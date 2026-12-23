"""O `avaliar` com um LLM por API (#114): falha por Pergunta, interrupção, retomada e gravação.

Conceito em docs/conceitos/llm-por-api.md, seções 6, 7 e 12. O LLM é falso; o cliente HTTP tem
testes próprios (test_llm_por_api.py).
"""

import json
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path
from typing import Any

import psycopg
import pytest
from typer.testing import CliRunner

from artigocerto.__main__ import app
from artigocerto.avaliacao.coleta import Coleta, ResultadoColetado, coletar
from artigocerto.avaliacao.comparacao import comparar
from artigocerto.avaliacao.conjunto import PerguntaDeAvaliacao, TipoDePergunta
from artigocerto.avaliacao.consultas import DescricaoDaIndexacao
from artigocerto.avaliacao.metricas import calcular_metricas
from artigocerto.avaliacao.relatorio import (
    ARQUIVO_MD,
    Execucao,
    ExecucaoIncompleta,
    ResultadoJaExiste,
    gravar_resultados,
    ler_execucao,
)
from artigocerto.avaliacao.revisao import ARQUIVO_LISTA
from artigocerto.busca.indexacao import indexar
from artigocerto.config import Configuracao
from artigocerto.resposta.llm import (
    CotaEsgotada,
    Mensagem,
    SaidaInvalidaDoLLM,
    UsoDoLLM,
)
from artigocerto.resposta.llm_por_api import CATALOGO_LLM, ModeloDeLLM
from tests.apoio import VetorizadorFalso, um_trecho_por_artigo
from tests.test_avaliacao import BuscaFalsa, conectar, montar_falso, saida_do_llm

pytestmark = pytest.mark.anyio

FLASH_LITE = CATALOGO_LLM["gemini-3.5-flash-lite"]
_DESCRICAO = DescricaoDaIndexacao(
    id=14,
    modelo="google/embeddinggemma-300m",
    hash_modelo="b" * 64,
    dimensao=768,
    estrategia_chunking="v1",
    parametros={"limite_artigo_tokens": 800, "tamanho_janela_tokens": 400},
    criada_em=datetime(2026, 12, 20, 10, 0).astimezone(),
    arquivo_modelo="onnx/model_quantized.onnx",
)


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture
def banco_indexado(banco_com_acervo: str) -> str:
    with psycopg.connect(banco_com_acervo, autocommit=True) as conexao:
        indexar(conexao, VetorizadorFalso(), um_trecho_por_artigo)
    return banco_com_acervo


def pergunta(id_: str, tipo: TipoDePergunta = TipoDePergunta.RESPONDIVEL) -> PerguntaDeAvaliacao:
    respondivel = tipo is TipoDePergunta.RESPONDIVEL
    return PerguntaDeAvaliacao(
        id=id_,
        pergunta=f"Pergunta {id_}: comprei pela internet e me arrependi, posso devolver?",
        tipo=tipo,
        artigos=("cdc:art49",) if respondivel else (),
    )


CITA_O_49 = saida_do_llm(True, ["cdc:art49_cpt"])


class LLMDeAPIFalso:
    """Como o `LLMPorAPI` visto de fora: devolve o roteiro, levanta exceções e informa o uso."""

    def __init__(self, *roteiro: dict[str, Any] | Exception) -> None:
        self.roteiro = list(roteiro)
        self.chamadas = 0
        self.ultimo_uso: UsoDoLLM | None = None

    async def gerar_json(
        self, mensagens: Sequence[Mensagem], esquema: dict[str, Any]
    ) -> dict[str, Any]:
        self.ultimo_uso = None
        item = self.roteiro[min(self.chamadas, len(self.roteiro) - 1)]
        self.chamadas += 1
        if isinstance(item, CotaEsgotada):
            raise item
        self.ultimo_uso = UsoDoLLM(
            tokens_entrada=4000,
            tokens_saida=300,
            custo_de_tabela_usd=0.002,
            tentativas=2,
            segundos=0.5,
        )
        if isinstance(item, Exception):
            raise item
        return item

    async def fechar(self) -> None:
        pass


async def coletar_com(
    url: str, conjunto: Sequence[PerguntaDeAvaliacao], llm: LLMDeAPIFalso, **opcoes: Any
) -> Coleta:
    async with await conectar(url) as conexao:
        return await coletar(
            conexao,
            conjunto,
            VetorizadorFalso(),
            llm,
            buscar=BuscaFalsa("art49"),
            montar=montar_falso,
            **opcoes,
        )


async def test_saida_invalida_vira_falha_da_pergunta_e_a_coleta_segue(
    banco_indexado: str,
) -> None:
    llm = LLMDeAPIFalso(SaidaInvalidaDoLLM("a saída não é JSON: Claro!"), CITA_O_49)

    coleta = await coletar_com(banco_indexado, [pergunta("a"), pergunta("b")], llm)

    falha, certa = coleta.resultados
    assert coleta.interrupcao is None
    assert falha.falha_do_llm == "a saída não é JSON: Claro!"
    # Nem Resposta nem Recusa: `recusa` fica None, como sem o LLM.
    assert falha.recusa is None
    assert falha.rodou_o_llm
    # A latência é a do pedido que valeu, que o cliente informa, sem as esperas.
    assert falha.latencia_llm_ms == pytest.approx(500)
    assert falha.uso_do_llm is not None
    assert falha.dispositivos_no_prompt == ()  # o montar falso não lista ids
    assert certa.falha_do_llm is None
    assert certa.recusa is False


async def test_falha_conta_como_erro_no_acerto_e_fora_da_recusa(banco_indexado: str) -> None:
    conjunto = [pergunta("a"), pergunta("b"), pergunta("bolo", TipoDePergunta.FORA_DO_ASSUNTO)]
    llm = LLMDeAPIFalso(SaidaInvalidaDoLLM("x"), CITA_O_49, SaidaInvalidaDoLLM("y"))

    coleta = await coletar_com(banco_indexado, conjunto, llm)
    metricas = calcular_metricas(coleta.resultados)

    assert metricas.falhas_do_llm == 2
    # Uma das duas respondíveis citou o artigo: a falha fica no denominador.
    assert metricas.acerto_de_artigo == pytest.approx(0.5)
    # A não respondível falhou: não é Recusa, e fica no denominador.
    assert metricas.recusa_correta == 0
    assert metricas.recusa_indevida == 0
    assert metricas.respostas_fora_do_formato == 0
    # As três chamadas entram nos percentis do LLM.
    assert metricas.latencia_llm_p95_ms == pytest.approx(500)
    assert metricas.tokens_de_entrada_medio == 4000
    assert metricas.custo_de_tabela_medio_usd == pytest.approx(0.002)


async def test_interrupcao_devolve_o_que_ja_foi_respondido(banco_indexado: str) -> None:
    llm = LLMDeAPIFalso(CITA_O_49, CotaEsgotada("a cota gratuita do dia acabou"))
    gravadas: list[int] = []

    coleta = await coletar_com(
        banco_indexado,
        [pergunta("a"), pergunta("b"), pergunta("c")],
        llm,
        ao_coletar=lambda parcial: gravadas.append(len(parcial.resultados)),
    )

    assert coleta.interrupcao == "a cota gratuita do dia acabou"
    assert [r.pergunta.id for r in coleta.resultados] == ["a"]
    # Cada Pergunta nova é entregue para gravar antes da próxima chamada.
    assert gravadas == [1]


async def test_retomada_roda_so_as_que_faltam_na_ordem_do_conjunto(banco_indexado: str) -> None:
    conjunto = [pergunta("a"), pergunta("b"), pergunta("c")]
    primeira = await coletar_com(
        banco_indexado, conjunto, LLMDeAPIFalso(CITA_O_49, CotaEsgotada("cota"))
    )
    llm = LLMDeAPIFalso(CITA_O_49)

    coleta = await coletar_com(banco_indexado, conjunto, llm, ja_coletados=primeira.resultados)

    assert coleta.interrupcao is None
    assert [r.pergunta.id for r in coleta.resultados] == ["a", "b", "c"]
    assert coleta.resultados[0] == primeira.resultados[0]
    assert llm.chamadas == 2


async def test_sem_chamada_ao_llm_nao_ha_uso(banco_indexado: str) -> None:
    llm = LLMDeAPIFalso(CITA_O_49)
    async with await conectar(banco_indexado) as conexao:
        coleta = await coletar(
            conexao,
            [pergunta("a"), pergunta("b")],
            VetorizadorFalso(),
            llm,
            buscar=BuscaFalsa("art49"),
            montar=montar_falso,
            # Um corte que nenhum Trecho passa: Recusa sem chamar o LLM.
            corte_distancia=0.01,
        )

    assert llm.chamadas == 0
    assert all(r.uso_do_llm is None and r.recusa for r in coleta.resultados)


def execucao_de(coleta: Coleta, perguntas: int, modelo: ModeloDeLLM = FLASH_LITE) -> Execucao:
    completa = len(coleta.resultados) >= perguntas
    return Execucao(
        quando=datetime(2026, 12, 22, 15, 0).astimezone(),
        conjunto="dados/avaliacao/fumaca.yaml",
        hash_conjunto="a" * 64,
        modelo_llm=modelo.modelo,
        coleta=coleta,
        metricas=calcular_metricas(coleta.resultados) if completa else None,
        prompt="base",
        llm_por_api=modelo,
        perguntas_no_conjunto=perguntas,
    )


async def test_resultado_grava_o_candidato_o_uso_e_as_falhas(
    banco_indexado: str, tmp_path: Path
) -> None:
    coleta = await coletar_com(
        banco_indexado,
        [pergunta("a"), pergunta("b")],
        LLMDeAPIFalso(SaidaInvalidaDoLLM("saída vazia"), CITA_O_49),
    )

    destino = gravar_resultados(tmp_path, execucao_de(coleta, 2))

    assert destino.name.endswith("_fumaca_llm-gemini-3.5-flash-lite")
    lida = ler_execucao(destino)
    assert lida.llm_por_api == FLASH_LITE
    assert lida.coleta.resultados == coleta.resultados
    assert lida.metricas is not None
    assert lida.metricas.falhas_do_llm == 1
    assert lida.completa
    tabela = (destino / ARQUIVO_MD).read_text(encoding="utf-8")
    assert "- LLM: gemini-3.5-flash-lite (gemini, `gemini-3.5-flash-lite`, esquema no pedido" in (
        tabela
    )
    assert "preço de tabela de 22/12/2026" in tabela
    assert "| Falhas do LLM | 1 |" in tabela
    assert "| Custo de tabela por Pergunta (US$) | 0,00200 |" in tabela
    assert "## Falhas do LLM" in tabela
    assert "| a | saída vazia |" in tabela
    assert "| falha do LLM |" in tabela


async def test_execucao_incompleta_nao_tem_metricas_nem_entra_no_comparar(
    banco_indexado: str, tmp_path: Path
) -> None:
    coleta = await coletar_com(
        banco_indexado,
        [pergunta("a"), pergunta("b")],
        LLMDeAPIFalso(CITA_O_49, CotaEsgotada("a cota gratuita do dia acabou")),
    )
    incompleta = execucao_de(coleta, 2)

    destino = gravar_resultados(tmp_path, incompleta)

    dados = json.loads((destino / "resultados.json").read_text(encoding="utf-8"))
    assert dados["metricas"] is None
    assert dados["perguntas_no_conjunto"] == 2
    assert dados["interrupcao"] == "a cota gratuita do dia acabou"
    tabela = (destino / ARQUIVO_MD).read_text(encoding="utf-8")
    assert "## Execução incompleta" in tabela
    assert "Parou em 1 de 2 Perguntas: a cota gratuita do dia acabou." in tabela
    assert "## Métricas" not in tabela
    with pytest.raises(ExecucaoIncompleta, match="avaliar --retomar"):
        ler_execucao(destino)
    assert not ler_execucao(destino, aceitar_incompleta=True).completa
    with pytest.raises(ValueError, match="incompletas"):
        comparar([("x", incompleta)])


async def test_comparar_mostra_o_raciocinio_pedido_pelo_catalogo(banco_indexado: str) -> None:
    coleta = await coletar_com(banco_indexado, [pergunta("a")], LLMDeAPIFalso(CITA_O_49))
    nemotron = CATALOGO_LLM["nemotron-3-ultra"]

    tabela = comparar(
        [("flash", execucao_de(coleta, 1)), ("nemotron", execucao_de(coleta, 1, nemotron))]
    )

    assert (
        '| Raciocínio do LLM | reasoning_effort="minimal" | reasoning={"enabled": false} |'
        in tabela
    )


async def test_so_a_execucao_incompleta_pode_ser_regravada(
    banco_indexado: str, tmp_path: Path
) -> None:
    conjunto = [pergunta("a"), pergunta("b")]
    parcial = await coletar_com(
        banco_indexado, conjunto, LLMDeAPIFalso(CITA_O_49, CotaEsgotada("cota"))
    )
    gravar_resultados(tmp_path, execucao_de(parcial, 2))
    completa = await coletar_com(
        banco_indexado, conjunto, LLMDeAPIFalso(CITA_O_49), ja_coletados=parcial.resultados
    )

    # Sem `continuar_incompleta`, nem a incompleta é sobrescrita.
    with pytest.raises(ResultadoJaExiste):
        gravar_resultados(tmp_path, execucao_de(completa, 2))
    destino = gravar_resultados(tmp_path, execucao_de(completa, 2), continuar_incompleta=True)

    assert ler_execucao(destino).completa
    # Completa, ela não pode mais ser trocada.
    with pytest.raises(ResultadoJaExiste):
        gravar_resultados(tmp_path, execucao_de(completa, 2), continuar_incompleta=True)


def test_resultado_antigo_e_do_ollama_e_esta_completo(tmp_path: Path) -> None:
    antigo = Path(__file__).parents[2] / "dados" / "avaliacao" / "resultados"
    destino = antigo / "2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca"
    if not destino.exists():
        pytest.skip("resultado versionado ausente")

    execucao = ler_execucao(destino)

    assert execucao.llm_por_api is None
    assert execucao.completa
    assert execucao.apelido_do_llm == "qwen3:8b-q4_K_M"
    assert execucao.metricas is not None
    assert execucao.metricas.falhas_do_llm is None
    assert all(r.uso_do_llm is None and r.falha_do_llm is None for r in execucao.coleta.resultados)


# --- O comando ---------------------------------------------------------------------------


def avaliar_flash_lite(conjunto: Path) -> list[str]:
    return ["avaliar", "--conjunto", str(conjunto), "--llm", "gemini-3.5-flash-lite"]


def preparar(
    banco: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, llm: LLMDeAPIFalso
) -> tuple[Path, list[ModeloDeLLM]]:
    """O `avaliar` com o LLM por API falso e um Conjunto de três Perguntas com decisivo."""
    conjunto = tmp_path / "tres.yaml"
    linhas = ["perguntas:"]
    for id_ in ("a", "b", "c"):
        linhas += [
            f"  - id: {id_}",
            f"    pergunta: Pergunta {id_}, comprei pela internet e me arrependi?",
            "    tipo: respondivel",
            "    artigos: [cdc:art49]",
            "    decisivos: [cdc:art49_cpt]",
        ]
    conjunto.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    monkeypatch.setenv("DATABASE_URL", banco)
    monkeypatch.setenv("CORTE_DISTANCIA", "2.0")
    # O Conjunto fica "dentro do repositório", como os de verdade: a retomada o acha pelo caminho.
    monkeypatch.setattr("artigocerto.__main__.RAIZ_REPOSITORIO", tmp_path)
    monkeypatch.setattr(
        "artigocerto.__main__._embedder_da_indexacao", lambda *_: VetorizadorFalso()
    )
    pedidos: list[ModeloDeLLM] = []

    def criar(_configuracao: Configuracao, modelo: ModeloDeLLM) -> LLMDeAPIFalso:
        pedidos.append(modelo)
        return llm

    monkeypatch.setattr("artigocerto.__main__.criar_llm_por_api", criar)
    return conjunto, pedidos


def test_avaliar_com_llm_por_api_grava_llm_no_nome_e_o_candidato(
    banco_indexado: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    conjunto, pedidos = preparar(banco_indexado, tmp_path, monkeypatch, LLMDeAPIFalso(CITA_O_49))
    resultados = tmp_path / "resultados"

    saida = CliRunner().invoke(
        app,
        [*avaliar_flash_lite(conjunto), "--resultados", str(resultados)],
    )

    assert saida.exit_code == 0, saida.output
    assert pedidos == [FLASH_LITE]
    (destino,) = resultados.iterdir()
    assert destino.name.endswith("_tres_llm-gemini-3.5-flash-lite")
    execucao = ler_execucao(destino)
    assert execucao.modelo_llm == "gemini-3.5-flash-lite"
    assert execucao.pensar_llm is None
    assert execucao.perguntas_no_conjunto == 3
    assert "LLM gemini-3.5-flash-lite" in (destino / ARQUIVO_LISTA).read_text(encoding="utf-8")


def test_avaliar_para_na_cota_e_retoma_no_mesmo_diretorio(
    banco_indexado: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    llm = LLMDeAPIFalso(CITA_O_49, CotaEsgotada("a cota gratuita do dia acabou"))
    conjunto, _ = preparar(banco_indexado, tmp_path, monkeypatch, llm)
    resultados = tmp_path / "resultados"

    parou = CliRunner().invoke(
        app,
        [*avaliar_flash_lite(conjunto), "--resultados", str(resultados)],
    )

    assert parou.exit_code == 1
    assert "parou em 1 de 3 Perguntas" in parou.output
    (destino,) = resultados.iterdir()
    assert f"avaliar --retomar {destino}" in parou.output.replace("\n", "")
    primeira = ler_execucao(destino, aceitar_incompleta=True).coleta.resultados
    # Incompleta, sem lista de revisão: ela sai quando a execução terminar.
    assert not (destino / ARQUIVO_LISTA).exists()

    llm.roteiro = [CITA_O_49]
    retomou = CliRunner().invoke(app, ["avaliar", "--retomar", str(destino)])

    assert retomou.exit_code == 0, retomou.output
    assert list(resultados.iterdir()) == [destino]
    execucao = ler_execucao(destino)
    assert [r.pergunta.id for r in execucao.coleta.resultados] == ["a", "b", "c"]
    assert execucao.coleta.resultados[0] == primeira[0]
    assert execucao.metricas is not None
    assert execucao.llm_por_api == FLASH_LITE
    assert (destino / ARQUIVO_LISTA).exists()


def test_retomar_usa_so_as_opcoes_gravadas(
    banco_indexado: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    saida = CliRunner().invoke(
        app, ["avaliar", "--retomar", str(tmp_path), "--llm", "glm-5.3", "--rotulo", "x"]
    )

    assert saida.exit_code == 2
    # A caixa do rich quebra a mensagem; o começo dela cabe numa linha.
    assert "opções gravadas" in saida.output


def test_retomar_execucao_completa_e_erro(
    banco_indexado: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    conjunto, _ = preparar(banco_indexado, tmp_path, monkeypatch, LLMDeAPIFalso(CITA_O_49))
    resultados = tmp_path / "resultados"
    argumentos = ["avaliar", "--conjunto", str(conjunto), "--llm", "gemini-3.5-flash-lite"]
    assert CliRunner().invoke(app, [*argumentos, "--resultados", str(resultados)]).exit_code == 0
    (destino,) = resultados.iterdir()

    saida = CliRunner().invoke(app, ["avaliar", "--retomar", str(destino)])

    assert saida.exit_code == 1
    assert "já está completa" in saida.output


def test_retomar_com_o_conjunto_mudado_e_erro(
    banco_indexado: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    llm = LLMDeAPIFalso(CITA_O_49, CotaEsgotada("cota"))
    conjunto, _ = preparar(banco_indexado, tmp_path, monkeypatch, llm)
    resultados = tmp_path / "resultados"
    argumentos = ["avaliar", "--conjunto", str(conjunto), "--llm", "gemini-3.5-flash-lite"]
    CliRunner().invoke(app, [*argumentos, "--resultados", str(resultados)])
    (destino,) = resultados.iterdir()
    conjunto.write_text(conjunto.read_text(encoding="utf-8") + "\n", encoding="utf-8")

    saida = CliRunner().invoke(app, ["avaliar", "--retomar", str(destino)])

    assert saida.exit_code == 1
    assert "mudou desde o início" in saida.output


def test_avaliar_sem_a_chave_para_antes_de_gravar(
    banco_indexado: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    conjunto, _ = preparar(banco_indexado, tmp_path, monkeypatch, LLMDeAPIFalso(CITA_O_49))
    # O criador de verdade, com as chaves zeradas pelo conftest.
    monkeypatch.undo()
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setenv("DATABASE_URL", banco_indexado)
    monkeypatch.setattr(
        "artigocerto.__main__._embedder_da_indexacao", lambda *_: VetorizadorFalso()
    )
    resultados = tmp_path / "resultados"

    saida = CliRunner().invoke(
        app,
        [*avaliar_flash_lite(conjunto), "--resultados", str(resultados)],
    )

    assert saida.exit_code == 1
    assert "falta a GEMINI_API_KEY" in saida.output
    assert not resultados.exists() or not any(resultados.iterdir())


def test_avaliar_recusa_llm_fora_do_catalogo(tmp_path: Path) -> None:
    saida = CliRunner().invoke(app, ["avaliar", "--llm", "gpt-5"])

    assert saida.exit_code != 0
    assert "gemini-3.5-flash-lite" in saida.output


def test_resultado_com_uso_e_falha_volta_igual_do_json(tmp_path: Path) -> None:
    resultado = ResultadoColetado(
        pergunta=pergunta("a"),
        trechos=(),
        latencia_busca_ms=1.0,
        falha_do_llm="saída vazia",
        latencia_llm_ms=500.0,
        uso_do_llm=UsoDoLLM(10, 2, 1, "m", 3, 0.0001, "2026-12-22T15:00:00-03:00", 0.5),
    )
    coleta = Coleta(_DESCRICAO, [resultado], corte_distancia=0.75, interrupcao=None)

    destino = gravar_resultados(tmp_path, execucao_de(coleta, 1))

    assert ler_execucao(destino).coleta.resultados == [resultado]
