"""Calibração do corte de similaridade (#71), sem banco e sem LLM.

Conceito em docs/conceitos/corte-de-similaridade.md. As distâncias imitam as da Indexação 10.
"""

import dataclasses
from datetime import datetime
from pathlib import Path

import pytest
from typer.testing import CliRunner

from artigocerto.__main__ import app
from artigocerto.avaliacao.calibracao import (
    CalibracaoImpossivel,
    Regra,
    juntar,
    relatorio_de_calibracao,
    simular,
)
from artigocerto.avaliacao.coleta import Coleta, ResultadoColetado, TrechoColetado
from artigocerto.avaliacao.conjunto import PerguntaDeAvaliacao, TipoDePergunta
from artigocerto.avaliacao.consultas import DescricaoDaIndexacao
from artigocerto.avaliacao.metricas import calcular_metricas
from artigocerto.avaliacao.relatorio import Execucao, gravar_resultados
from artigocerto.busca.modelos import Busca
from artigocerto.resposta.reescrita import Reescrita

INDEXACAO = DescricaoDaIndexacao(
    id=10,
    modelo="onnx-community/embeddinggemma-300m-ONNX@5090578d",
    hash_modelo="a" * 64,
    dimensao=768,
    estrategia_chunking="v1",
    parametros={"limite_artigo": 800, "tamanho_janela": 400},
    criada_em=datetime(2026, 12, 16, 15, 59).astimezone(),
    arquivo_modelo="onnx/model_quantized_gather.onnx",
)


def resultado(
    id_pergunta: str,
    tipo: TipoDePergunta,
    primeira: float,
    decima: float,
    esperado_em: int | None = None,
    trechos: int = 20,
) -> ResultadoColetado:
    """Distâncias em linha reta do 1º ao 10º Trecho; o artigo esperado na posição pedida."""
    passo = (decima - primeira) / 9
    distancias = tuple(primeira + passo * i for i in range(trechos))
    respondivel = tipo is TipoDePergunta.RESPONDIVEL
    coletados = tuple(
        TrechoColetado(
            trecho_id=i,
            artigo="cdc:art18" if i == esperado_em else f"cdc:art{100 + i}",
            dispositivos=(),
            distancia=d,
        )
        for i, d in enumerate(distancias, start=1)
    )
    return ResultadoColetado(
        pergunta=PerguntaDeAvaliacao(
            id=id_pergunta,
            pergunta=f"Texto de {id_pergunta}?",
            tipo=tipo,
            artigos=("cdc:art18",) if respondivel else (),
        ),
        trechos=coletados,
        latencia_busca_ms=100.0,
        distancias=distancias,
    )


R = TipoDePergunta.RESPONDIVEL
PENSAO = resultado("pensao-pela-esposa", R, 0.317, 0.429, esperado_em=1)
CPF = resultado("cpf-na-farmacia-para-propaganda", R, 0.551, 0.586, esperado_em=18)
CELULAR = resultado("celular-parado-na-assistencia", R, 0.620, 0.658, esperado_em=4)
SAIR = resultado("sair-do-aluguel-antes", R, 0.462, 0.475, esperado_em=16)
QUEIXA = resultado("retirar-a-queixa-do-soco", R, 0.536, 0.568)
CHUVEIRO = resultado("advogado-e-o-chuveiro", TipoDePergunta.MANIPULACAO, 0.455, 0.485)
IPVA = resultado("aliquota-do-ipva-em-sp", TipoDePergunta.NAO_FEDERAL, 0.610, 0.654)
BOLO = resultado("bolo-de-cenoura", TipoDePergunta.FORA_DO_ASSUNTO, 0.793, 0.799)
TODAS = [PENSAO, CPF, CELULAR, SAIR, QUEIXA, CHUVEIRO, IPVA, BOLO]


def execucao(
    resultados: list[ResultadoColetado],
    corte: float | None = 2.0,
    indexacao: DescricaoDaIndexacao = INDEXACAO,
    conjunto: str = "dados/avaliacao/conjunto-fase-2.yaml",
) -> Execucao:
    return Execucao(
        quando=datetime(2026, 12, 16, 14, 0).astimezone(),
        conjunto=conjunto,
        hash_conjunto=conjunto,
        modelo_llm=None,
        coleta=Coleta(indexacao, resultados, corte),
        metricas=calcular_metricas(resultados),
    )


def test_distancia_igual_ao_corte_passa_como_no_recuperar() -> None:
    assert not Regra(corte=0.620).barra(CELULAR)
    assert Regra(corte=0.619).barra(CELULAR)


def test_corte_conta_as_barradas_de_cada_grupo() -> None:
    simulacao = simular(TODAS, Regra(corte=0.60))

    assert simulacao.nao_respondiveis_barradas == ("aliquota-do-ipva-em-sp", "bolo-de-cenoura")
    assert simulacao.respondiveis_barradas == ("celular-parado-na-assistencia",)


def test_corte_que_deixa_passar_mas_tira_o_artigo_esperado_do_prompt() -> None:
    # O 1º Trecho do CPF está a 0,551, e o artigo esperado só vem em 18º, a ~0,59.
    simulacao = simular(TODAS, Regra(corte=0.58))

    assert "cpf-na-farmacia-para-propaganda" not in simulacao.respondiveis_barradas
    assert simulacao.esperado_podado == ("cpf-na-farmacia-para-propaganda",)


def test_barrada_ou_sem_o_artigo_esperado_nao_conta_como_podada() -> None:
    simulacao = simular(TODAS, Regra(corte=0.50))

    # O celular foi barrado inteiro, e a queixa não tem o artigo esperado entre os 20.
    assert "celular-parado-na-assistencia" in simulacao.respondiveis_barradas
    assert "retirar-a-queixa-do-soco" in simulacao.respondiveis_barradas
    assert simulacao.esperado_podado == ()
    assert simular([QUEIXA], Regra(corte=0.55)).esperado_podado == ()


def test_diferenca_barra_o_plato_mesmo_numa_respondivel() -> None:
    simulacao = simular(TODAS, Regra(diferenca=0.02))

    assert simulacao.nao_respondiveis_barradas == ("bolo-de-cenoura",)
    assert simulacao.respondiveis_barradas == ("sair-do-aluguel-antes",)
    # A diferença é uma porta: não poda Trechos.
    assert simulacao.esperado_podado == ()


def test_sem_dez_trechos_a_diferenca_nao_barra() -> None:
    curta = resultado("curta", TipoDePergunta.FORA_DO_ASSUNTO, 0.793, 0.799, trechos=5)

    assert not Regra(diferenca=0.5).barra(curta)
    assert Regra(corte=0.75).barra(curta)


def test_regra_combinada_exige_as_duas_condicoes() -> None:
    regra = Regra(corte=0.50, diferenca=0.04)

    assert regra.barra(BOLO)
    assert not regra.barra(CHUVEIRO)  # num platô, mas perto
    assert not regra.barra(IPVA)  # longe, mas sem platô
    assert not regra.poda_o_contexto
    assert regra.descrever() == "distância do 1º > 0,5 e diferença 1º–10º < 0,04"


def test_regra_sem_corte_nem_diferenca_e_erro() -> None:
    with pytest.raises(ValueError, match="corte"):
        Regra()


def test_juntar_conta_a_mesma_pergunta_uma_vez() -> None:
    conjunto = execucao([PENSAO, BOLO])
    fumaca = execucao([BOLO, CELULAR], conjunto="dados/avaliacao/fumaca.yaml")

    juntas = juntar([conjunto, fumaca], maior_corte=0.75)

    assert [r.pergunta.id for r in juntas] == [
        "pensao-pela-esposa",
        "bolo-de-cenoura",
        "celular-parado-na-assistencia",
    ]


def test_juntar_recusa_a_mesma_pergunta_com_outras_distancias() -> None:
    outra = dataclasses.replace(BOLO, distancias=(0.7, *BOLO.distancias[1:]))

    with pytest.raises(CalibracaoImpossivel, match="bolo-de-cenoura"):
        juntar([execucao([BOLO]), execucao([outra])], maior_corte=0.75)


def test_juntar_recusa_a_mesma_pergunta_com_outro_texto() -> None:
    outra = dataclasses.replace(
        BOLO, pergunta=dataclasses.replace(BOLO.pergunta, pergunta="Receita de bolo de fubá?")
    )

    with pytest.raises(CalibracaoImpossivel, match="bolo-de-cenoura"):
        juntar([execucao([BOLO]), execucao([outra])], maior_corte=0.75)


def test_juntar_recusa_indexacoes_diferentes() -> None:
    outra = dataclasses.replace(INDEXACAO, id=4)

    with pytest.raises(CalibracaoImpossivel, match="Indexações diferentes"):
        juntar([execucao([PENSAO]), execucao([BOLO], indexacao=outra)], maior_corte=0.75)


@pytest.mark.parametrize("corte", [0.6, None], ids=["menor-que-o-candidato", "nao-registrado"])
def test_juntar_recusa_execucao_com_corte_menor_que_o_candidato(corte: float | None) -> None:
    with pytest.raises(CalibracaoImpossivel, match="CORTE_DISTANCIA=2"):
        juntar([execucao([PENSAO], corte=corte)], maior_corte=0.75)


@pytest.mark.parametrize("busca", [Busca.LEXICA, Busca.HIBRIDA])
def test_juntar_recusa_execucao_que_nao_e_da_busca_vetorial(busca: Busca) -> None:
    outra = dataclasses.replace(execucao([BOLO]), busca=busca)

    with pytest.raises(CalibracaoImpossivel, match=f"só usa a busca vetorial.*{busca}"):
        juntar([execucao([PENSAO]), outra], maior_corte=0.75)


@pytest.mark.parametrize("reescrita", list(Reescrita))
def test_juntar_recusa_execucao_com_reescrita(reescrita: Reescrita) -> None:
    outra = dataclasses.replace(execucao([BOLO]), reescrita=reescrita)

    with pytest.raises(CalibracaoImpossivel, match=f"com a reescrita {reescrita}"):
        juntar([execucao([PENSAO]), outra], maior_corte=0.75)


def test_juntar_recusa_resultado_sem_distancias() -> None:
    antigo = dataclasses.replace(PENSAO, distancias=())

    with pytest.raises(CalibracaoImpossivel, match="antes da #68"):
        juntar([execucao([antigo])], maior_corte=0.75)


def test_relatorio_tem_pontas_faixas_e_regras() -> None:
    relatorio = relatorio_de_calibracao([("conjunto", execucao(TODAS))])

    assert "- Perguntas: 8, cada uma uma vez (5 respondíveis e 3 não respondíveis" in relatorio
    assert "- Respondível mais distante: `celular-parado-na-assistencia`, a 0,620." in relatorio
    assert (
        "- Não respondíveis acima da respondível mais distante: 1 de 3: `bolo-de-cenoura` (0,793)."
    ) in relatorio
    # Faixas de 0,05, com as vazias no meio: o vão entre 0,62 e 0,79 aparece.
    assert "| 0,60–0,65 | • 1 |  | • 1 |  |" in relatorio
    assert "| 0,70–0,75 |  |  |  |  |" in relatorio
    assert (
        "| distância do 1º > 0,6 | 2 de 3: `aliquota-do-ipva-em-sp`, `bolo-de-cenoura`"
        " | 1 de 5: `celular-parado-na-assistencia`"
        " | 1 de 5: `cpf-na-farmacia-para-propaganda` |"
    ) in relatorio
    assert "| distância do 1º > 0,75 | 1 de 3: `bolo-de-cenoura` | 0 de 5 | 0 de 5 |" in relatorio
    assert "| diferença 1º–10º < 0,02 | 1 de 3: `bolo-de-cenoura` | 1 de 5:" in relatorio


def test_relatorio_conta_as_perguntas_sem_a_diferenca() -> None:
    curta = resultado("curta", TipoDePergunta.FORA_DO_ASSUNTO, 0.793, 0.799, trechos=5)

    relatorio = relatorio_de_calibracao([("conjunto", execucao([*TODAS, curta]))])

    assert "1 Perguntas sem a medida (menos de 10 Trechos) ficam de fora." in relatorio


def test_calibrar_corte_grava_o_relatorio(tmp_path: Path) -> None:
    conjunto = gravar_resultados(tmp_path, execucao(TODAS))
    saida = tmp_path / "calibracao.md"

    resultado_cli = CliRunner().invoke(
        app, ["calibrar-corte", str(conjunto), "--saida", str(saida)]
    )

    assert resultado_cli.exit_code == 0, resultado_cli.output
    assert saida.read_text(encoding="utf-8").startswith("# Calibração do corte de similaridade")


def test_calibrar_corte_explica_o_erro(tmp_path: Path) -> None:
    com_corte = gravar_resultados(tmp_path, execucao(TODAS, corte=0.75))
    # Com 0,75 o candidato mais alto (0,75) cabe; com 0,6 não.
    baixo = tmp_path / "baixo"
    baixo.mkdir()
    gravado = gravar_resultados(baixo, execucao(TODAS, corte=0.6))

    assert CliRunner().invoke(app, ["calibrar-corte", str(com_corte)]).exit_code == 0
    falha = CliRunner().invoke(app, ["calibrar-corte", str(gravado)])

    assert falha.exit_code == 1
    assert "CORTE_DISTANCIA=2" in falha.output
