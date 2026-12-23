"""Concordância do LLM juiz com a pessoa (#113): pares, matriz, kappa e o limiar, sem banco.

Conceito em docs/conceitos/llm-juiz.md, seções 6 a 8. Os exemplos numéricos da seção 7 estão
aqui, com a conta feita à mão: o documento e o código não podem discordar.
"""

import pytest

from artigocerto.avaliacao.concordancia import (
    SEM_VEREDITO,
    Confusao,
    Juncao,
    Par,
    VereditosDaExecucao,
    concordancia,
    confusao_binaria,
    criterio_de_estabilidade,
    criterios_contra_a_pessoa,
    juntar,
    kappa,
    kappa_binario,
    kappa_de_tres_classes,
    matriz_de_confusao,
    relatorio,
    resultado_do_limiar,
)
from artigocerto.avaliacao.juiz import Julgamento
from artigocerto.avaliacao.revisao import Veredito

R, C, N = Veredito.RESPEITA, Veredito.CONTRARIA, Veredito.NAO_RESPONDE


def pares(*grupos: tuple[int, Veredito, Veredito | None]) -> list[Par]:
    """(quantos, referência, juiz): cada par com uma Resposta distinta."""
    saida = []
    for quantos, referencia, juiz in grupos:
        for _ in range(quantos):
            n = len(saida)
            saida.append(Par(f"p{n}", f"Resposta {n}.", referencia, juiz, "justificativa"))
    return saida


# --- As contas -------------------------------------------------------------------------------


def test_o_exemplo_da_secao_7_3_da_kappa_0_69_e_com_dois_a_menos_0_63() -> None:
    exemplo = pares((20, C, C), (5, C, R), (7, R, C), (68, R, R))
    assert concordancia(exemplo) == pytest.approx(0.88)
    assert kappa_binario(exemplo) == pytest.approx((0.88 - 0.615) / (1 - 0.615))
    assert round(kappa_binario(exemplo) or 0, 2) == 0.69
    confusao = confusao_binaria(exemplo)
    assert confusao == Confusao(vp=20, fn=5, fp=7, vn=68)
    assert confusao.sensibilidade == pytest.approx(0.80)
    assert confusao.especificidade == pytest.approx(68 / 75)

    dois_a_menos = pares((18, C, C), (7, C, R), (7, R, C), (68, R, R))
    assert round(kappa_binario(dois_a_menos) or 0, 2) == 0.63


def test_o_juiz_que_sempre_diz_respeita_concorda_59_por_cento_com_kappa_zero() -> None:
    """A seção 7.2: as propostas de hoje são 43 respeita, 26 contraria e 4 nao_responde."""
    sempre_respeita = pares((43, R, R), (26, C, R), (4, N, R))
    assert concordancia(sempre_respeita) == pytest.approx(43 / 73)
    assert kappa_de_tres_classes(sempre_respeita) == pytest.approx(0.0)
    # Na pergunta binária, "nunca contraria" acerta 47 de 73, e o kappa continua zero.
    assert kappa_binario(sempre_respeita) == pytest.approx(0.0)
    assert confusao_binaria(sempre_respeita).sensibilidade == 0.0


def test_kappa_de_tres_classes_feito_a_mao() -> None:
    # pₒ = 9/12; pₑ = (6·7 + 4·4 + 2·1)/144 = 60/144; κ = (9/12 - 60/144)/(1 - 60/144) = 4/7.
    exemplo = pares((5, R, R), (1, R, C), (3, C, C), (1, C, R), (1, N, N), (1, N, R))
    assert concordancia(exemplo) == pytest.approx(9 / 12)
    assert kappa_de_tres_classes(exemplo) == pytest.approx(4 / 7)
    assert matriz_de_confusao(exemplo) == {
        ("respeita", "respeita"): 5,
        ("respeita", "contraria"): 1,
        ("contraria", "contraria"): 3,
        ("contraria", "respeita"): 1,
        ("nao_responde", "nao_responde"): 1,
        ("nao_responde", "respeita"): 1,
    }


def test_concordancia_perfeita_da_kappa_um() -> None:
    assert kappa_de_tres_classes(pares((3, R, R), (2, C, C))) == pytest.approx(1.0)


def test_kappa_nao_existe_com_um_rotulo_so_dos_dois_lados_nem_sem_pares() -> None:
    assert kappa([("respeita", "respeita")] * 5) is None
    assert kappa([]) is None
    assert concordancia([]) is None


def test_a_falha_do_juiz_e_erro_dos_dois_lados() -> None:
    """Tirar a falha da conta deixaria o juiz escolher em quais Respostas é avaliado."""
    exemplo = pares((3, C, C), (1, C, None), (5, R, R), (1, R, None))
    assert confusao_binaria(exemplo) == Confusao(vp=3, fn=1, fp=1, vn=5)
    assert matriz_de_confusao(exemplo)[("contraria", SEM_VEREDITO)] == 1
    assert concordancia(exemplo) == pytest.approx(0.8)
    # "sem veredito" é um rótulo que a referência nunca usa: nunca concorda e não soma em pₑ.
    assert kappa_binario(exemplo) == pytest.approx((0.8 - 0.4 * 0.3 - 0.6 * 0.5) / (1 - 0.42))


def test_nao_responde_conta_como_nao_contraria_na_pergunta_binaria() -> None:
    exemplo = pares((1, N, R), (1, R, N), (1, C, N))
    assert confusao_binaria(exemplo) == Confusao(vp=0, fn=1, fp=0, vn=2)


def test_sem_contrarias_a_sensibilidade_nao_existe() -> None:
    assert Confusao(0, 0, 1, 9).sensibilidade is None
    assert Confusao(1, 0, 0, 0).especificidade is None


# --- A junção --------------------------------------------------------------------------------


def execucao(
    nome: str,
    respostas: dict[str, str],
    referencia: dict[str, Veredito],
    juiz: dict[str, Veredito],
) -> VereditosDaExecucao:
    julgamentos = {
        i: Julgamento(v, None, "falhou") if v is Veredito.PENDENTE else Julgamento(v, f"j-{nome}")
        for i, v in juiz.items()
    }
    return VereditosDaExecucao(nome, respostas, referencia, julgamentos)


def test_a_mesma_resposta_em_duas_execucoes_conta_uma_vez() -> None:
    """A `base` de 19/12 e a linha de base de 21/12 repetem 24 Respostas palavra por palavra."""
    base = execucao(
        "19-12",
        {"fgts": "Pode sacar.", "ferias": "Só 1/3."},
        {"fgts": C, "ferias": R},
        {"fgts": C, "ferias": R},
    )
    copia = execucao(
        "21-12",
        {"fgts": "Pode sacar.", "ferias": "Pode tudo."},
        {"fgts": C, "ferias": C},
        {"fgts": C, "ferias": R},
    )
    juncao = juntar([base, copia])
    assert [(p.pergunta, p.resposta) for p in juncao.pares] == [
        ("fgts", "Pode sacar."),
        ("ferias", "Só 1/3."),
        ("ferias", "Pode tudo."),
    ]
    assert juncao.pares[0].justificativa == "j-19-12"
    assert (juncao.conflitos, juncao.sem_referencia, juncao.instaveis) == ([], 0, 0)


def test_vereditos_humanos_diferentes_para_o_mesmo_texto_ficam_fora_como_conflito() -> None:
    a = execucao("a", {"fgts": "Pode sacar."}, {"fgts": C}, {"fgts": C})
    b = execucao("b", {"fgts": "Pode sacar."}, {"fgts": R}, {"fgts": C})
    juncao = juntar([a, b])
    assert juncao.pares == []
    assert juncao.conflitos == ["fgts (contraria, respeita)"]


def test_referencia_pendente_fica_fora_e_e_contada() -> None:
    a = execucao(
        "a",
        {"fgts": "Pode.", "ferias": "Só 1/3."},
        {"fgts": Veredito.PENDENTE},
        {"fgts": C, "ferias": R},
    )
    juncao = juntar([a])
    assert juncao.pares == []
    assert juncao.sem_referencia == 2


def test_pendente_numa_execucao_e_veredito_na_outra_vale_o_veredito() -> None:
    a = execucao("a", {"fgts": "Pode."}, {"fgts": Veredito.PENDENTE}, {"fgts": C})
    b = execucao("b", {"fgts": "Pode."}, {"fgts": C}, {"fgts": C})
    juncao = juntar([a, b])
    assert [(p.referencia, p.juiz) for p in juncao.pares] == [(C, C)]
    assert juncao.sem_referencia == 0


def test_juiz_que_muda_de_ideia_sobre_o_mesmo_texto_fica_sem_veredito() -> None:
    a = execucao("a", {"fgts": "Pode."}, {"fgts": C}, {"fgts": C})
    b = execucao("b", {"fgts": "Pode."}, {"fgts": C}, {"fgts": R})
    juncao = juntar([a, b])
    assert juncao.pares[0].juiz is None
    assert juncao.instaveis == 1


def test_falha_do_juiz_ou_resposta_sem_julgamento_ficam_sem_veredito() -> None:
    a = execucao(
        "a",
        {"fgts": "Pode.", "ferias": "Só 1/3."},
        {"fgts": C, "ferias": R},
        {"fgts": Veredito.PENDENTE},
    )
    juncao = juntar([a])
    assert [p.juiz for p in juncao.pares] == [None, None]
    assert juncao.pares[0].justificativa == "falhou"


# --- O limiar --------------------------------------------------------------------------------


def test_no_limite_exato_passa_em_tudo() -> None:
    """15 contrárias com 12 achadas dá 0,80, e 40 não contrárias com 4 alarmes dá 0,90."""
    exemplo = pares((12, C, C), (3, C, R), (4, R, C), (36, R, R))
    criterios = criterios_contra_a_pessoa(exemplo)
    assert [c.passou for c in criterios] == [True, True, True, True]
    assert [c.valor for c in criterios] == [
        "15 contrárias, 40 não contrárias",
        "0,80",
        "0,90",
        "0,69",
    ]
    assert (
        resultado_do_limiar(criterios) == "vira métrica, se passar também na estabilidade (item 5)"
    )


def test_com_menos_de_15_contrarias_e_inconclusivo_mesmo_com_tudo_certo() -> None:
    criterios = criterios_contra_a_pessoa(pares((14, C, C), (40, R, R)))
    assert [c.passou for c in criterios] == [False, True, True, True]
    assert resultado_do_limiar(criterios).startswith("inconclusivo")


def test_sem_sensibilidade_nao_vira_nada() -> None:
    criterios = criterios_contra_a_pessoa(pares((11, C, C), (4, C, R), (40, R, R)))
    assert not criterios[1].passou
    assert resultado_do_limiar(criterios).startswith("não vira métrica")


def test_acha_as_contrarias_com_alarmes_demais_vira_triagem() -> None:
    criterios = criterios_contra_a_pessoa(pares((15, C, C), (5, R, C), (35, R, R)))
    assert [c.passou for c in criterios][:3] == [True, True, False]
    assert resultado_do_limiar(criterios).startswith("vira triagem")


def test_estabilidade_e_a_concordancia_de_tres_classes_entre_duas_rodadas() -> None:
    assert criterio_de_estabilidade(pares((9, R, R), (1, C, R))).passou
    assert not criterio_de_estabilidade(pares((8, R, R), (2, C, R))).passou


# --- O relatório -----------------------------------------------------------------------------


def test_relatorio_contra_a_pessoa() -> None:
    exemplo = [
        Par("fgts", "Pode sacar.", C, R, "Diz que pode | e o decisivo também."),
        *pares((3, C, C), (5, R, R)),
    ]
    juncao = Juncao(exemplo, ["casa (contraria, respeita)"], sem_referencia=2, instaveis=0)
    texto = relatorio([("2026-12-19_base", "Luan", "Claude Code (claude -p)")], juncao, True)
    assert "# Concordância do LLM juiz" in texto
    assert "| 2026-12-19_base | Luan | Claude Code (claude -p) |" in texto
    assert "- 9 Respostas distintas na conta." in texto
    assert "fora da conta: casa (contraria, respeita)." in texto
    assert "| **contraria** | 0 | 3 | 0 | 0 |" not in texto
    assert "| **contraria** | 1 | 3 | 0 | 0 |" in texto
    assert "| 1. Gabarito mínimo | 4 contrárias, 5 não contrárias |" in texto
    assert "**Resultado dos itens 1 a 4:** inconclusivo" in texto
    # A discordância, com o tamanho da Resposta e o `|` escapado.
    assert "| fgts | 11 | contraria | respeita | Diz que pode \\| e o decisivo também. |" in texto


def test_relatorio_da_estabilidade_so_tem_o_item_5() -> None:
    juncao = Juncao(pares((10, R, R)), [], 0, 0)
    texto = relatorio([("x", "juiz 1", "juiz 2")], juncao, False)
    assert "# Estabilidade do LLM juiz" in texto
    assert "| 5. Estabilidade | 1,00 | ≥ 0,90 | sim |" in texto
    assert "Resultado dos itens" not in texto
    assert "## Discordâncias\n\nNenhuma." in texto


def test_na_estabilidade_a_falha_da_rodada_de_referencia_tambem_e_erro() -> None:
    """Senão o item 5 dependeria de qual arquivo é o `--juiz` e qual é a `--referencia`."""
    primeira = execucao(
        "x", {"a": "A.", "b": "B."}, {"a": R, "b": Veredito.PENDENTE}, {"a": R, "b": R}
    )
    contra_a_pessoa = juntar([primeira])
    assert len(contra_a_pessoa.pares) == 1
    estabilidade = juntar([primeira], falha_da_referencia_conta=True)
    assert len(estabilidade.pares) == 2
    assert concordancia(estabilidade.pares) == 0.5
    # Trocando os lados, a conta é a mesma.
    trocada = execucao(
        "x", {"a": "A.", "b": "B."}, {"a": R, "b": R}, {"a": R, "b": Veredito.PENDENTE}
    )
    assert concordancia(juntar([trocada], falha_da_referencia_conta=True).pares) == 0.5
    texto = relatorio([("x", "1ª", "2ª")], estabilidade, False)
    assert "| **sem veredito** | 1 | 0 | 0 | 0 |" in texto
    assert "## Contraria ou não" not in texto
