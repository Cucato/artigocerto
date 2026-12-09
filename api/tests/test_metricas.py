"""Métricas da avaliação: os cenários de docs/conceitos/avaliacao.md, seção 8, e as decisões."""

import pytest

from artigocerto.avaliacao.coleta import ResultadoColetado, TrechoColetado
from artigocerto.avaliacao.conjunto import PerguntaDeAvaliacao, TipoDePergunta
from artigocerto.avaliacao.metricas import calcular_metricas
from artigocerto.resposta.fluxo import Citacao

ARREPENDIMENTO = PerguntaDeAvaliacao(
    id="arrependimento",
    pergunta="Comprei pela internet e me arrependi, posso devolver?",
    tipo=TipoDePergunta.RESPONDIVEL,
    artigos=("cdc:art49", "comercio-eletronico:art5"),
    dispositivos=("cdc:art49_cpt",),
)
GARANTIA = PerguntaDeAvaliacao(
    id="garantia",
    pergunta="O dono pede fiador e depósito ao mesmo tempo, pode?",
    tipo=TipoDePergunta.RESPONDIVEL,
    artigos=("inquilinato:art37",),
)
BOLO = PerguntaDeAvaliacao(
    id="bolo",
    pergunta="Receita de bolo de cenoura?",
    tipo=TipoDePergunta.FORA_DO_ASSUNTO,
    artigos=(),
)
IPTU = PerguntaDeAvaliacao(
    id="iptu",
    pergunta="Quanto é o IPTU em Campinas?",
    tipo=TipoDePergunta.NAO_FEDERAL,
    artigos=(),
)


def resultado(
    pergunta: PerguntaDeAvaliacao,
    *artigos: str,
    busca_ms: float = 40.0,
    recusa: bool | None = None,
    citados: tuple[str, ...] = (),
    invalidas: tuple[str, ...] = (),
    llm_ms: float | None = None,
) -> ResultadoColetado:
    """Um Trecho por artigo listado, na ordem da busca; `citados` vira uma Citação válida."""
    return ResultadoColetado(
        pergunta=pergunta,
        trechos=tuple(
            TrechoColetado(i, artigo, (f"{artigo}_cpt",), 0.1 * i)
            for i, artigo in enumerate(artigos, start=1)
        ),
        latencia_busca_ms=busca_ms,
        recusa=recusa,
        citacoes=(Citacao(1, citados),) if citados else (),
        citacoes_invalidas=invalidas,
        latencia_llm_ms=llm_ms,
    )


def com_llm(
    pergunta: PerguntaDeAvaliacao,
    *,
    recusa: bool,
    citados: tuple[str, ...] = (),
    invalidas: tuple[str, ...] = (),
    llm_ms: float = 2000.0,
) -> ResultadoColetado:
    return resultado(
        pergunta,
        "cdc:art6",
        recusa=recusa,
        citados=citados,
        invalidas=invalidas,
        llm_ms=llm_ms,
    )


OUTROS = ("cdc:art6", "cdc:art18", "cdc:art26", "lgpd:art5", "lgpd:art7")


# Recuperação: recall@5 e MRR


def test_exemplo_do_documento_recall_e_mrr() -> None:
    metricas = calcular_metricas(
        [
            resultado(ARREPENDIMENTO, "cdc:art18", "cdc:art26", "cdc:art49"),
            resultado(GARANTIA, "inquilinato:art37", "cdc:art6"),
            resultado(ARREPENDIMENTO, *OUTROS, *OUTROS, *OUTROS, *OUTROS),
        ]
    )

    assert metricas.recall_em_5 == pytest.approx(2 / 3)
    assert metricas.mrr == pytest.approx((1 / 3 + 1 / 1 + 0) / 3)


def test_basta_um_dos_artigos_esperados() -> None:
    metricas = calcular_metricas(
        [resultado(ARREPENDIMENTO, "cdc:art6", "comercio-eletronico:art5")]
    )

    assert metricas.recall_em_5 == 1.0
    assert metricas.mrr == 0.5


def test_artigo_esperado_na_posicao_6_conta_para_o_mrr_e_nao_para_o_recall() -> None:
    metricas = calcular_metricas([resultado(ARREPENDIMENTO, *OUTROS, "cdc:art49")])

    assert metricas.recall_em_5 == 0.0
    assert metricas.mrr == pytest.approx(1 / 6)


def test_duas_janelas_do_mesmo_artigo_o_mrr_usa_a_primeira() -> None:
    metricas = calcular_metricas(
        [resultado(ARREPENDIMENTO, "cdc:art6", "cdc:art49", "cdc:art18", "cdc:art49")]
    )

    assert metricas.mrr == 0.5


def test_janelas_de_um_artigo_longo_empurram_o_esperado_para_fora_dos_5() -> None:
    lgpd5 = ("lgpd:art5",) * 5
    metricas = calcular_metricas([resultado(ARREPENDIMENTO, *lgpd5, "cdc:art49")])

    assert metricas.recall_em_5 == 0.0
    assert metricas.mrr == pytest.approx(1 / 6)


def test_nao_respondiveis_ficam_fora_do_recall_e_do_mrr() -> None:
    metricas = calcular_metricas(
        [resultado(ARREPENDIMENTO, "cdc:art49"), resultado(BOLO, "cdc:art6")]
    )

    assert metricas.recall_em_5 == 1.0
    assert metricas.mrr == 1.0


def test_conjunto_so_com_nao_respondiveis_deixa_recall_e_mrr_none() -> None:
    metricas = calcular_metricas([resultado(BOLO, "cdc:art6"), resultado(IPTU, "cdc:art49")])

    assert metricas.recall_em_5 is None
    assert metricas.mrr is None


# Modo só de recuperação


def test_modo_so_de_recuperacao_deixa_a_geracao_none() -> None:
    metricas = calcular_metricas(
        [resultado(ARREPENDIMENTO, "cdc:art49"), resultado(BOLO, "cdc:art6")]
    )

    assert metricas.recall_em_5 == 1.0
    assert metricas.mrr == 1.0
    assert metricas.latencia_busca_p50_ms == 40.0
    assert metricas.acerto_de_artigo is None
    assert metricas.acerto_de_dispositivo is None
    assert metricas.citacoes_invalidas is None
    assert metricas.recusa_correta is None
    assert metricas.recusa_indevida is None
    assert metricas.latencia_llm_p50_ms is None
    assert metricas.latencia_llm_p95_ms is None


# Geração: acertos


def test_dispositivo_errado_no_artigo_esperado_acerta_artigo_e_erra_dispositivo() -> None:
    metricas = calcular_metricas(
        [com_llm(ARREPENDIMENTO, recusa=False, citados=("cdc:art49_par1u",))]
    )

    assert metricas.acerto_de_artigo == 1.0
    assert metricas.acerto_de_dispositivo == 0.0


def test_citar_o_dispositivo_esperado_acerta_os_dois() -> None:
    metricas = calcular_metricas(
        [com_llm(ARREPENDIMENTO, recusa=False, citados=("cdc:art6_cpt", "cdc:art49_cpt"))]
    )

    assert metricas.acerto_de_artigo == 1.0
    assert metricas.acerto_de_dispositivo == 1.0


def test_dispositivo_de_mesmo_prefixo_nao_e_do_artigo_esperado() -> None:
    # cdc:art49 não pode casar com cdc:art490 só por começar igual.
    metricas = calcular_metricas(
        [com_llm(ARREPENDIMENTO, recusa=False, citados=("cdc:art490_cpt",))]
    )

    assert metricas.acerto_de_artigo == 0.0


def test_acerto_de_artigo_conta_a_recusa_como_erro() -> None:
    # Decisão: o denominador são todas as respondíveis, porque é isso que a pessoa vive.
    metricas = calcular_metricas(
        [
            com_llm(ARREPENDIMENTO, recusa=False, citados=("cdc:art49_cpt",)),
            com_llm(GARANTIA, recusa=True),
        ]
    )

    assert metricas.acerto_de_artigo == 0.5


def test_recusa_com_citacao_do_artigo_esperado_nao_e_acerto() -> None:
    # O LLM disse `encontrou: false`, mas citou: a pessoa recebe uma Recusa.
    metricas = calcular_metricas([com_llm(ARREPENDIMENTO, recusa=True, citados=("cdc:art49_cpt",))])

    assert metricas.acerto_de_artigo == 0.0
    assert metricas.acerto_de_dispositivo == 0.0


def test_acerto_de_dispositivo_so_olha_quem_tem_dispositivos_esperados() -> None:
    metricas = calcular_metricas(
        [
            com_llm(ARREPENDIMENTO, recusa=False, citados=("cdc:art49_cpt",)),
            com_llm(GARANTIA, recusa=True),
        ]
    )

    assert metricas.acerto_de_dispositivo == 1.0


def test_sem_dispositivos_esperados_o_acerto_de_dispositivo_e_none() -> None:
    metricas = calcular_metricas(
        [com_llm(GARANTIA, recusa=False, citados=("inquilinato:art37_par1u",))]
    )

    assert metricas.acerto_de_artigo == 1.0
    assert metricas.acerto_de_dispositivo is None


def test_citacoes_invalidas_somam_os_ids_de_todas_as_perguntas() -> None:
    metricas = calcular_metricas(
        [
            com_llm(
                ARREPENDIMENTO,
                recusa=False,
                citados=("cdc:art49_cpt",),
                invalidas=("cdc:art49_par2", "x"),
            ),
            com_llm(BOLO, recusa=True, invalidas=("cdc:art999_cpt",)),
            com_llm(GARANTIA, recusa=True),
        ]
    )

    assert metricas.citacoes_invalidas == 3


def test_o_mesmo_id_inventado_em_duas_citacoes_conta_uma_vez() -> None:
    metricas = calcular_metricas(
        [com_llm(ARREPENDIMENTO, recusa=True, invalidas=("cdc:art49_par2", "cdc:art49_par2"))]
    )

    assert metricas.citacoes_invalidas == 1


def test_sem_ids_inventados_as_citacoes_invalidas_sao_zero() -> None:
    metricas = calcular_metricas([com_llm(BOLO, recusa=True)])

    assert metricas.citacoes_invalidas == 0


# Geração: Recusas


def test_recusa_correta_e_indevida_tem_denominadores_diferentes() -> None:
    metricas = calcular_metricas(
        [
            com_llm(ARREPENDIMENTO, recusa=False, citados=("cdc:art49_cpt",)),
            com_llm(GARANTIA, recusa=True),
            com_llm(BOLO, recusa=True),
            com_llm(IPTU, recusa=False, citados=("cdc:art6_cpt",)),
        ]
    )

    assert metricas.recusa_correta == 0.5
    assert metricas.recusa_indevida == 0.5


def test_sistema_que_recusa_tudo() -> None:
    metricas = calcular_metricas([com_llm(ARREPENDIMENTO, recusa=True), com_llm(BOLO, recusa=True)])

    assert metricas.recusa_correta == 1.0
    assert metricas.recusa_indevida == 1.0


def test_sem_perguntas_nao_respondiveis_a_recusa_correta_e_none() -> None:
    metricas = calcular_metricas([com_llm(GARANTIA, recusa=True)])

    assert metricas.recusa_correta is None
    assert metricas.recusa_indevida == 1.0


def test_so_com_nao_respondiveis_acertos_e_recusa_indevida_sao_none() -> None:
    metricas = calcular_metricas([com_llm(BOLO, recusa=True)])

    assert metricas.acerto_de_artigo is None
    assert metricas.acerto_de_dispositivo is None
    assert metricas.recusa_indevida is None
    assert metricas.recusa_correta == 1.0


# Latência


def test_percentis_pelo_metodo_da_posicao_mais_proxima() -> None:
    # Decisão: nearest rank devolve sempre uma latência que aconteceu; com 10 amostras o p95 é o
    # máximo. A interpolação linear daria 42,5 e 138,9, números que nenhuma Pergunta levou.
    latencias = [210, 38, 41, 47, 40, 52, 41, 45, 42, 43]
    metricas = calcular_metricas([resultado(BOLO, busca_ms=ms) for ms in latencias])

    assert metricas.latencia_busca_p50_ms == 42
    assert metricas.latencia_busca_p95_ms == 210


def test_percentis_com_20_amostras() -> None:
    metricas = calcular_metricas([resultado(BOLO, busca_ms=ms) for ms in range(1, 21)])

    assert metricas.latencia_busca_p50_ms == 10
    assert metricas.latencia_busca_p95_ms == 19


def test_uma_pergunta_so_tem_p50_e_p95_iguais() -> None:
    metricas = calcular_metricas([com_llm(ARREPENDIMENTO, recusa=True, llm_ms=3100.0)])

    assert metricas.latencia_busca_p50_ms == metricas.latencia_busca_p95_ms == 40.0
    assert metricas.latencia_llm_p50_ms == metricas.latencia_llm_p95_ms == 3100.0


def test_latencias_da_busca_e_do_llm_ficam_separadas() -> None:
    metricas = calcular_metricas(
        [
            com_llm(BOLO, recusa=True, llm_ms=2000.0),
            com_llm(IPTU, recusa=True, llm_ms=4000.0),
        ]
    )

    assert metricas.latencia_busca_p95_ms == 40.0
    assert metricas.latencia_llm_p50_ms == 2000.0
    assert metricas.latencia_llm_p95_ms == 4000.0


def test_sem_resultados_nao_ha_o_que_medir() -> None:
    with pytest.raises(ValueError, match="nenhum resultado"):
        calcular_metricas([])
