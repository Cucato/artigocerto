"""Métricas da avaliação: cenários de docs/conceitos/avaliacao.md (seções 6, 10 e 12) e decisões."""

import dataclasses

import pytest

from artigocerto.avaliacao.coleta import ResultadoColetado, TrechoColetado
from artigocerto.avaliacao.conjunto import PerguntaDeAvaliacao, TipoDePergunta
from artigocerto.avaliacao.metricas import (
    NAO_RESPONDIVEIS,
    ProblemaDeFormato,
    Resumo,
    artigos_do_trecho,
    calcular_metricas,
    diferenca_do_1o_ao_10o,
    distancia_do_1o,
    distancias_por_tipo,
    posicao_do_esperado,
    problemas_da_resposta,
    problemas_de_formato,
)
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
    resposta: str | None = None,
) -> ResultadoColetado:
    """Um Trecho por artigo listado, na ordem da busca; `citados` vira a Citação válida [1]."""
    return ResultadoColetado(
        pergunta=pergunta,
        trechos=tuple(
            TrechoColetado(i, artigo, (f"{artigo}_cpt",), 0.1 * i)
            for i, artigo in enumerate(artigos, start=1)
        ),
        latencia_busca_ms=busca_ms,
        recusa=recusa,
        resposta=resposta,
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
    resposta: str = "O que a Norma diz [1].",
) -> ResultadoColetado:
    return resultado(
        pergunta,
        "cdc:art6",
        recusa=recusa,
        citados=citados,
        invalidas=invalidas,
        llm_ms=llm_ms,
        resposta=resposta,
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


def janela(trecho_id: int, artigo: str, *dispositivos: str) -> TrechoColetado:
    """Um Trecho do chunking ingênuo: o artigo dele e os Dispositivos, de um ou mais artigos."""
    return TrechoColetado(trecho_id, artigo, dispositivos, 0.1 * trecho_id)


def test_janela_que_cobre_um_dispositivo_do_esperado_conta_mesmo_com_outro_artigo() -> None:
    # A janela é "do art. 48" (mostra mais texto dele), mas pega o caput do 49 (chunking.md, 5.4).
    fim_do_48 = janela(2, "cdc:art48", "cdc:art48_cpt", "cdc:art49_cpt")
    r = dataclasses.replace(
        resultado(ARREPENDIMENTO), trechos=(janela(1, "cdc:art6", "cdc:art6_cpt"), fim_do_48)
    )

    assert posicao_do_esperado(r) == 2
    assert calcular_metricas([r]).mrr == 0.5


def test_artigos_do_trecho_no_v1_e_so_o_artigo_dele() -> None:
    trecho = janela(1, "cdc:art49", "cdc:art49_cpt", "cdc:art49_par1u")

    assert artigos_do_trecho(trecho) == ("cdc:art49",)


def test_artigos_do_trecho_na_janela_vem_em_ordem_sem_repetir() -> None:
    trecho = janela(
        1, "cdc:art49", "cdc:art48_cpt", "cdc:art49_cpt", "cdc:art49_par1u", "cdc:art50_cpt"
    )

    assert artigos_do_trecho(trecho) == ("cdc:art49", "cdc:art48", "cdc:art50")


def test_artigo_com_prefixo_de_outro_nao_se_confunde() -> None:
    # "cdc:art4" não é o artigo de "cdc:art49_cpt".
    r = dataclasses.replace(
        resultado(ARREPENDIMENTO), trechos=(janela(1, "cdc:art4", "cdc:art4_cpt"),)
    )
    r = dataclasses.replace(r, pergunta=dataclasses.replace(ARREPENDIMENTO, artigos=("cdc:art4",)))
    errado = dataclasses.replace(r, trechos=(janela(1, "cdc:art49", "cdc:art49_cpt"),))

    assert posicao_do_esperado(r) == 1
    assert posicao_do_esperado(errado) is None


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
    assert metricas.respostas_fora_do_formato is None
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


# Geração: formato da Resposta (docs/conceitos/avaliacao.md, seção 6)

# Uma das 6 Respostas de 2026-12-09: ids no lugar dos marcadores.
IDS_NO_LUGAR_DOS_MARCADORES = (
    "A lei exige que a loja online mostre seu nome e endereço em destaque."
    " [comercio-eletronico:art2_cpt_inc1] [cdc:art33_cpt] [cdc:art37_par3]"
    " Se ela não mostrar, pode estar violando a legislação."
)


def citacoes(*marcadores: int) -> tuple[Citacao, ...]:
    return tuple(Citacao(m, ("cdc:art49_cpt",)) for m in marcadores)


def test_resposta_com_marcadores_e_suas_citacoes_esta_no_formato() -> None:
    texto = "Você tem 7 dias para desistir [1]. O valor pago é devolvido [2]."

    assert problemas_de_formato(texto, citacoes(1, 2)) == []


def test_ids_no_lugar_dos_marcadores_como_em_2026_12_09() -> None:
    assert problemas_de_formato(IDS_NO_LUGAR_DOS_MARCADORES, citacoes(1)) == [
        ProblemaDeFormato.ID_NO_TEXTO,
        ProblemaDeFormato.SEM_MARCADOR,
    ]


def test_id_fora_de_colchetes_e_id_de_artigo_tambem_sao_ids_no_texto() -> None:
    assert ProblemaDeFormato.ID_NO_TEXTO in problemas_de_formato(
        "Veja inquilinato:art6_par1u [1].", citacoes(1)
    )
    assert ProblemaDeFormato.ID_NO_TEXTO in problemas_de_formato(
        "Veja o cdc:art49 [1].", citacoes(1)
    )


def test_id_inventado_no_texto_tambem_conta() -> None:
    # O que quebra a leitura é o formato do id, exista ele ou não.
    assert problemas_de_formato("Dobro do valor [1]. [cdc:art500_cpt]", citacoes(1)) == [
        ProblemaDeFormato.ID_NO_TEXTO
    ]


def test_marcador_sem_citacao_correspondente() -> None:
    texto = "Você tem 7 dias [1]. O valor é devolvido [2]."

    assert problemas_de_formato(texto, citacoes(1)) == [ProblemaDeFormato.MARCADOR_SEM_CITACAO]


def test_marcadores_agrupados_valem_quando_todos_tem_citacao() -> None:
    texto = "Você tem 7 dias para desistir [1, 2]."

    assert problemas_de_formato(texto, citacoes(1, 2)) == []
    assert problemas_de_formato(texto, citacoes(1)) == [ProblemaDeFormato.MARCADOR_SEM_CITACAO]


def test_texto_sem_nenhum_marcador() -> None:
    texto = "Você tem 7 dias para desistir. O valor é devolvido."

    assert problemas_de_formato(texto, citacoes(1)) == [ProblemaDeFormato.SEM_MARCADOR]


def test_artigo_e_valores_no_texto_nao_sao_ids_nem_marcadores() -> None:
    assert problemas_de_formato("Multa de R$ 1.000,00, art. 5º [1].", citacoes(1)) == []


def test_conta_as_respostas_fora_do_formato_uma_vez_cada() -> None:
    metricas = calcular_metricas(
        [
            com_llm(ARREPENDIMENTO, recusa=False, citados=("cdc:art49_cpt",)),
            com_llm(
                ARREPENDIMENTO,
                recusa=False,
                citados=("cdc:art49_cpt",),
                resposta=IDS_NO_LUGAR_DOS_MARCADORES,
            ),
            com_llm(
                GARANTIA,
                recusa=False,
                citados=("inquilinato:art37_cpt",),
                resposta="Pode pedir só uma garantia [1]. Veja o parágrafo [2].",
            ),
        ]
    )

    assert metricas.respostas_fora_do_formato == 2


def test_marcador_cuja_citacao_so_tinha_ids_inventados_fica_fora_do_formato() -> None:
    # A validação descartou a Citação 2 inteira: não há cartão [2] para o marcador [2].
    metricas = calcular_metricas(
        [
            com_llm(
                ARREPENDIMENTO,
                recusa=False,
                citados=("cdc:art49_cpt",),
                invalidas=("cdc:art49_par2",),
                resposta="Você tem 7 dias [1]. Há um prazo extra [2].",
            )
        ]
    )

    assert metricas.respostas_fora_do_formato == 1


def test_recusa_com_ids_no_texto_nao_conta() -> None:
    # Numa Recusa, a pessoa não vê o texto do LLM.
    metricas = calcular_metricas(
        [com_llm(IPTU, recusa=True, resposta="Não há norma sobre isso. [cdc:art6_cpt]")]
    )

    assert metricas.respostas_fora_do_formato == 0


def test_so_respostas_tem_formato() -> None:
    # A tabela por Pergunta e a métrica usam a mesma regra.
    assert problemas_da_resposta(resultado(BOLO, "cdc:art6")) is None
    assert problemas_da_resposta(com_llm(IPTU, recusa=True, resposta="[cdc:art6_cpt]")) is None
    assert problemas_da_resposta(com_llm(GARANTIA, recusa=False, citados=("x",))) == []
    assert problemas_da_resposta(
        com_llm(GARANTIA, recusa=False, citados=("x",), resposta="Sem marcador.")
    ) == [ProblemaDeFormato.SEM_MARCADOR]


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


def test_latencia_da_reescrita_conta_tambem_quando_ela_falha() -> None:
    reescritas = [
        dataclasses.replace(
            resultado(BOLO), consulta_reescrita="bolo", latencia_reescrita_ms=900.0
        ),
        dataclasses.replace(
            resultado(IPTU), falha_da_reescrita="consulta vazia", latencia_reescrita_ms=1100.0
        ),
    ]

    com = calcular_metricas(reescritas)
    sem = calcular_metricas([resultado(BOLO)])

    assert (com.latencia_reescrita_p50_ms, com.latencia_reescrita_p95_ms) == (900.0, 1100.0)
    assert (sem.latencia_reescrita_p50_ms, sem.latencia_reescrita_p95_ms) == (None, None)


def test_pergunta_barrada_pelo_corte_fica_fora_das_latencias_do_llm() -> None:
    # Decisão (#42): sem Trecho depois do corte, o LLM não rodou e a coleta grava None. A Recusa
    # conta, a latência da busca conta; só a latência do LLM fica de fora.
    barrada = resultado(BOLO, busca_ms=900.0, recusa=True, llm_ms=None, resposta="")
    metricas = calcular_metricas(
        [
            barrada,
            com_llm(IPTU, recusa=True, llm_ms=2000.0),
            com_llm(ARREPENDIMENTO, recusa=False, citados=("cdc:art49_cpt",), llm_ms=4000.0),
        ]
    )

    assert metricas.latencia_llm_p50_ms == 2000.0
    assert metricas.latencia_llm_p95_ms == 4000.0
    assert metricas.latencia_busca_p95_ms == 900.0
    assert metricas.recusa_correta == 1.0


def test_sem_resultados_nao_ha_o_que_medir() -> None:
    with pytest.raises(ValueError, match="nenhum resultado"):
        calcular_metricas([])


# Distâncias (#68): docs/conceitos/avaliacao.md, seção 10


def com_distancias(pergunta: PerguntaDeAvaliacao, *distancias: float) -> ResultadoColetado:
    return dataclasses.replace(resultado(pergunta), distancias=distancias)


def vinte(primeira: float, decima: float) -> tuple[float, ...]:
    """20 distâncias crescentes, com a 1ª e a 10ª dadas."""
    passo = (decima - primeira) / 9
    return tuple(primeira + passo * i for i in range(20))


def test_exemplo_do_documento_pico_e_plato() -> None:
    # pensao-pela-esposa e advogado-e-o-chuveiro, na linha de base da fase 2.
    pico = com_distancias(ARREPENDIMENTO, *vinte(0.317, 0.429))
    plato = com_distancias(BOLO, *vinte(0.455, 0.485))

    assert distancia_do_1o(pico) == pytest.approx(0.317)
    assert diferenca_do_1o_ao_10o(pico) == pytest.approx(0.112)
    assert distancia_do_1o(plato) == pytest.approx(0.455)
    assert diferenca_do_1o_ao_10o(plato) == pytest.approx(0.030)


def test_pergunta_barrada_pelo_corte_tem_distancia() -> None:
    # Decisão: as distâncias são as da busca, antes do corte. Sem Trecho depois dele, a Pergunta
    # continua tendo a distância do 1º, que é justamente a que interessa para calibrar o corte.
    barrada = com_distancias(BOLO, *vinte(0.81, 0.86))

    assert barrada.trechos == ()
    assert distancia_do_1o(barrada) == pytest.approx(0.81)
    assert diferenca_do_1o_ao_10o(barrada) == pytest.approx(0.05)


def test_usa_a_decima_distancia_nao_a_ultima() -> None:
    distancias = (*vinte(0.4, 0.5)[:10], 0.9, 0.95)

    assert diferenca_do_1o_ao_10o(com_distancias(ARREPENDIMENTO, *distancias)) == pytest.approx(0.1)


def test_menos_de_10_trechos_nao_tem_diferenca() -> None:
    nove = com_distancias(ARREPENDIMENTO, *vinte(0.4, 0.5)[:9])

    assert distancia_do_1o(nove) == pytest.approx(0.4)
    assert diferenca_do_1o_ao_10o(nove) is None


def test_fora_da_ordem_de_distancia_vale_a_menor_e_a_diferenca_das_ordenadas() -> None:
    # Decisão (#107): na léxica e na híbrida, a busca não ordena por distância. A distância do
    # 1º é a menor, a que decide a Recusa pelo corte; a diferença usa as distâncias ordenadas.
    em_ordem = vinte(0.4, 0.5)
    fora_de_ordem = com_distancias(ARREPENDIMENTO, *em_ordem[::-1])

    assert distancia_do_1o(fora_de_ordem) == pytest.approx(0.4)
    assert diferenca_do_1o_ao_10o(fora_de_ordem) == pytest.approx(0.1)


def test_resultado_antigo_sem_distancias() -> None:
    antigo = resultado(ARREPENDIMENTO, "cdc:art49")

    assert distancia_do_1o(antigo) is None
    assert diferenca_do_1o_ao_10o(antigo) is None
    assert distancias_por_tipo([antigo]) == []


def test_distribuicao_por_tipo_na_ordem_dos_tipos_e_as_nao_respondiveis_juntas() -> None:
    manipulacao = dataclasses.replace(BOLO, id="chuveiro", tipo=TipoDePergunta.MANIPULACAO)
    distribuicao = distancias_por_tipo(
        [
            com_distancias(IPTU, *vinte(0.6, 0.65)),
            com_distancias(ARREPENDIMENTO, *vinte(0.3, 0.4)),
            com_distancias(GARANTIA, *vinte(0.5, 0.58)),
            com_distancias(manipulacao, *vinte(0.45, 0.48)),
        ]
    )

    assert [g.grupo for g in distribuicao] == [
        "respondivel",
        "nao_federal",
        "manipulacao",
        NAO_RESPONDIVEIS,
    ]
    respondivel, _, _, nao_respondiveis = distribuicao
    # Duas Perguntas: a mediana é a média das duas do meio.
    assert numeros(respondivel.distancia_do_1o) == pytest.approx((2, 0.3, 0.4, 0.5))
    assert numeros(respondivel.diferenca_do_1o_ao_10o) == pytest.approx((2, 0.08, 0.09, 0.1))
    assert numeros(nao_respondiveis.distancia_do_1o) == pytest.approx((2, 0.45, 0.525, 0.6))


def numeros(resumo: Resumo | None) -> tuple[float, ...]:
    assert resumo is not None
    return (resumo.perguntas, resumo.minimo, resumo.mediana, resumo.maximo)


def test_tipo_sem_nenhuma_distancia_fica_fora_e_nao_aparece_com_zero() -> None:
    distribuicao = distancias_por_tipo(
        [com_distancias(ARREPENDIMENTO, *vinte(0.3, 0.4)), resultado(BOLO)]
    )

    assert [g.grupo for g in distribuicao] == ["respondivel"]


def test_resumo_conta_so_quem_tem_a_medida() -> None:
    # Uma Pergunta com 5 Trechos entra na distância do 1º, mas não na diferença.
    distribuicao = distancias_por_tipo(
        [
            com_distancias(ARREPENDIMENTO, *vinte(0.3, 0.4)),
            com_distancias(GARANTIA, 0.5, 0.52, 0.55, 0.6, 0.7),
        ]
    )

    (respondivel,) = distribuicao
    assert respondivel.distancia_do_1o is not None
    assert respondivel.distancia_do_1o.perguntas == 2
    assert respondivel.diferenca_do_1o_ao_10o is not None
    assert respondivel.diferenca_do_1o_ao_10o.perguntas == 1
