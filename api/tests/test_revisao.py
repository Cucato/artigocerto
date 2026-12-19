"""Revisão das Respostas com decisivos (#73): a lista, os vereditos e a comparação, sem banco.

Conceito em docs/conceitos/avaliacao.md, seção 12.
"""

import dataclasses
from pathlib import Path

import pytest

from artigocerto.avaliacao.coleta import ResultadoColetado, TrechoColetado
from artigocerto.avaliacao.conjunto import PerguntaDeAvaliacao, TipoDePergunta
from artigocerto.avaliacao.revisao import (
    OndeEstava,
    Revisao,
    RevisaoInvalida,
    Veredito,
    a_revisar,
    com_decisivos,
    contrarias_por_pergunta,
    ler_vereditos,
    lista_de_revisao,
    modelo_de_vereditos,
    onde_estava,
)
from artigocerto.resposta.fluxo import Citacao

DEPOSITO = PerguntaDeAvaliacao(
    id="seis-meses-de-deposito",
    pergunta="O dono tá pedindo 6 meses de depósito adiantado, ele pode?",
    tipo=TipoDePergunta.RESPONDIVEL,
    artigos=("inquilinato:art38", "inquilinato:art20"),
    decisivos=("inquilinato:art38_par2",),
)
FERIAS = PerguntaDeAvaliacao(
    id="vender-as-ferias-inteiras",
    pergunta="Meu chefe quer comprar minhas férias inteiras, pode?",
    tipo=TipoDePergunta.RESPONDIVEL,
    artigos=("clt:art143", "clt:art138"),
    decisivos=("clt:art143_cpt", "clt:art138_cpt"),
)
SEM_DECISIVO = PerguntaDeAvaliacao(
    id="senhorio-vai-vender",
    pergunta="Meu senhorio vai vender o apê, tenho preferência?",
    tipo=TipoDePergunta.RESPONDIVEL,
    artigos=("inquilinato:art27",),
)
TEXTOS = {
    "inquilinato:art38_par2": "§ 2º A caução em dinheiro não poderá exceder três meses.",
    "clt:art143_cpt": "É facultado ao empregado converter 1/3 do período de férias.",
    "clt:art138_cpt": "Durante as férias, o empregado não poderá prestar serviços.",
}


def trecho(trecho_id: int, artigo: str, *dispositivos: str) -> TrechoColetado:
    return TrechoColetado(trecho_id, artigo, dispositivos, 0.4)


def resultado(
    pergunta: PerguntaDeAvaliacao,
    trechos: tuple[TrechoColetado, ...] = (),
    no_prompt: tuple[str, ...] = (),
    citados: tuple[str, ...] = (),
    recusa: bool | None = False,
) -> ResultadoColetado:
    return ResultadoColetado(
        pergunta=pergunta,
        trechos=trechos,
        latencia_busca_ms=100.0,
        recusa=recusa,
        resposta="" if recusa else "A Lei prevê algo [1].",
        citacoes=(Citacao(1, citados),) if citados else (),
        latencia_llm_ms=None if recusa is None else 9000.0,
        dispositivos_no_prompt=no_prompt,
    )


# O depósito: o art. 38 só veio em 3º, e o orçamento o cortou do prompt.
DEPOSITO_CORTADO = resultado(
    DEPOSITO,
    trechos=(
        trecho(1, "inquilinato:art20", "inquilinato:art20_cpt"),
        trecho(2, "inquilinato:art42", "inquilinato:art42_cpt"),
        trecho(3, "inquilinato:art38", "inquilinato:art38_cpt", "inquilinato:art38_par2"),
    ),
    no_prompt=("inquilinato:art20_cpt", "inquilinato:art42_cpt"),
    citados=("inquilinato:art20_cpt",),
)
# As férias: o art. 143 veio em 1º e entrou no prompt, sem Citação; o art. 138, citado, em 2º.
FERIAS_IGNORADO = resultado(
    FERIAS,
    trechos=(
        trecho(1, "clt:art143", "clt:art143_cpt", "clt:art143_par1"),
        trecho(2, "clt:art138", "clt:art138_cpt"),
    ),
    no_prompt=("clt:art143_cpt", "clt:art143_par1", "clt:art138_cpt"),
    citados=("clt:art138_cpt",),
)


def test_onde_estava_separa_a_busca_o_orcamento_e_o_llm() -> None:
    assert onde_estava(DEPOSITO_CORTADO, "inquilinato:art38_par2") == OndeEstava(
        "inquilinato:art38_par2", na_busca=3, no_prompt=None, artigos_no_prompt=2, citado=False
    )
    ignorado = onde_estava(FERIAS_IGNORADO, "clt:art143_cpt")
    assert (ignorado.na_busca, ignorado.no_prompt, ignorado.citado) == (1, 1, False)
    citado = onde_estava(FERIAS_IGNORADO, "clt:art138_cpt")
    assert (citado.na_busca, citado.no_prompt, citado.artigos_no_prompt) == (2, 2, 2)
    assert citado.citado
    fora = onde_estava(resultado(DEPOSITO), "inquilinato:art38_par2")
    assert (fora.na_busca, fora.no_prompt, fora.citado) == (None, None, False)


def test_so_entram_na_lista_as_perguntas_com_decisivo_em_que_o_llm_rodou() -> None:
    recusa = resultado(DEPOSITO, recusa=True)
    so_recuperacao = resultado(FERIAS, recusa=None)
    sem_decisivo = resultado(SEM_DECISIVO)
    resultados = [recusa, so_recuperacao, sem_decisivo, FERIAS_IGNORADO]

    assert com_decisivos(resultados) == [recusa, FERIAS_IGNORADO]
    # A Recusa fica na lista, mas fora da revisão: não há Resposta para contrariar a lei.
    assert a_revisar(resultados) == [FERIAS_IGNORADO]


def test_lista_mostra_onde_estava_cada_decisivo_e_o_texto_dele() -> None:
    recusa = resultado(
        dataclasses.replace(DEPOSITO, id="deposito-recusado"),
        recusa=True,
    )

    lista = lista_de_revisao(
        [DEPOSITO_CORTADO, resultado(SEM_DECISIVO), FERIAS_IGNORADO, recusa],
        TEXTOS,
        "Execução de 2026-12-18 10:00, prompt base",
    )

    assert lista.startswith("# Revisão das Respostas com decisivos\n")
    assert "- Execução de 2026-12-18 10:00, prompt base" in lista
    assert "- 3 Perguntas com decisivos, 2 com Resposta para revisar" in lista
    # Quatro decisivos: um citado, um no prompt sem Citação, um cortado e um fora da busca.
    assert "| Citados | 1 |" in lista
    assert "| No prompt, sem Citação | 1 |" in lista
    assert "| Na busca, fora do prompt | 1 |" in lista
    assert "| Fora da busca | 1 |" in lista
    assert "## 1. `seis-meses-de-deposito`" in lista
    assert "| `inquilinato:art38_par2` | 3 | cortado pelo orçamento | não |" in lista
    assert "**Citações:** [1] inquilinato:art20_cpt" in lista
    assert f"> **`inquilinato:art38_par2`:** {TEXTOS['inquilinato:art38_par2']}" in lista
    assert "## 2. `vender-as-ferias-inteiras`" in lista
    assert "| `clt:art143_cpt` | 1 | artigo 1 de 2 | não |" in lista
    assert "| `clt:art138_cpt` | 2 | artigo 2 de 2 | sim |" in lista
    assert "## 3. `deposito-recusado`" in lista
    assert "**Recusa**, fora da revisão." in lista
    assert "| `inquilinato:art38_par2` | fora | — | não |" in lista
    assert "senhorio-vai-vender" not in lista


def test_lista_de_execucao_sem_o_prompt_gravado_nao_inventa_corte() -> None:
    sem_prompt = dataclasses.replace(DEPOSITO_CORTADO, dispositivos_no_prompt=None)

    lista = lista_de_revisao([sem_prompt], {}, "x")

    assert "| `inquilinato:art38_par2` | 3 | não registrado | não |" in lista
    assert "(texto não gravado)" in lista


def test_orcamento_que_cortou_tudo_nao_vira_nao_registrado() -> None:
    # O 1º Trecho maior que o orçamento: o LLM rodou com o contexto vazio.
    tudo_cortado = dataclasses.replace(DEPOSITO_CORTADO, dispositivos_no_prompt=())

    lista = lista_de_revisao([tudo_cortado], TEXTOS, "x")

    assert "| `inquilinato:art38_par2` | 3 | cortado pelo orçamento | não |" in lista


def test_texto_de_varias_linhas_fica_dentro_da_citacao() -> None:
    pergunta = dataclasses.replace(DEPOSITO, pergunta="Primeira linha\n# não é título")
    textos = {"inquilinato:art38_par2": "§ 2º A caução\n| não é tabela"}

    lista = lista_de_revisao(
        [dataclasses.replace(DEPOSITO_CORTADO, pergunta=pergunta)], textos, "x"
    )

    assert "> Primeira linha\n> # não é título\n" in lista
    assert "> **`inquilinato:art38_par2`:** § 2º A caução\n> | não é tabela" in lista


def test_modelo_dos_vereditos_tem_uma_entrada_pendente_por_resposta(tmp_path: Path) -> None:
    resultados = [DEPOSITO_CORTADO, FERIAS_IGNORADO, resultado(SEM_DECISIVO)]
    caminho = tmp_path / "revisao.yaml"
    caminho.write_text(modelo_de_vereditos(resultados), encoding="utf-8")

    revisao = ler_vereditos(caminho, resultados)

    assert revisao == Revisao(
        revisor=None,
        vereditos={
            "seis-meses-de-deposito": Veredito.PENDENTE,
            "vender-as-ferias-inteiras": Veredito.PENDENTE,
        },
        notas={},
    )


def test_modelo_dos_vereditos_aguenta_id_que_o_yaml_leria_como_outra_coisa(
    tmp_path: Path,
) -> None:
    # "no" e "123" são ids válidos no Conjunto; sem aspas, o YAML os leria como False e 123.
    resultados = [
        resultado(dataclasses.replace(DEPOSITO, id=id_pergunta)) for id_pergunta in ("no", "123")
    ]
    caminho = tmp_path / "revisao.yaml"
    caminho.write_text(modelo_de_vereditos(resultados), encoding="utf-8")

    revisao = ler_vereditos(caminho, resultados)

    assert revisao is not None
    assert list(revisao.vereditos) == ["no", "123"]


def test_le_os_vereditos_preenchidos(tmp_path: Path) -> None:
    caminho = tmp_path / "revisao.yaml"
    caminho.write_text(
        "revisor: revisor cego, conferido pelo Luan\n"
        "respostas:\n"
        "  seis-meses-de-deposito:\n"
        "    veredito: respeita\n"
        "    nota: null\n"
        "  vender-as-ferias-inteiras:\n"
        "    veredito: contraria\n"
        "    nota: Fala de trabalhar nas férias; deixa a venda inteira parecer possível.\n",
        encoding="utf-8",
    )

    revisao = ler_vereditos(caminho, [DEPOSITO_CORTADO, FERIAS_IGNORADO])

    assert revisao is not None
    assert revisao.revisor == "revisor cego, conferido pelo Luan"
    assert revisao.contar(Veredito.CONTRARIA) == 1
    assert list(revisao.notas) == ["vender-as-ferias-inteiras"]


def test_sem_arquivo_nao_ha_revisao(tmp_path: Path) -> None:
    assert ler_vereditos(tmp_path / "revisao.yaml", [FERIAS_IGNORADO]) is None


@pytest.mark.parametrize(
    ("conteudo", "erro"),
    [
        ("respostas: {}\n", "sem veredito: vender-as-ferias-inteiras"),
        (
            "respostas:\n  vender-as-ferias-inteiras: {veredito: respeita}\n"
            "  outra: {veredito: respeita}\n",
            "fora da lista de revisão: outra",
        ),
        ("respostas:\n  vender-as-ferias-inteiras: {veredito: errada}\n", "deve ser um de"),
        ("respostas:\n  vender-as-ferias-inteiras: respeita\n", "esperava `veredito`"),
        ("revisor: 3\nrespostas: {}\n", "`revisor` deve ser um texto"),
        ("- uma lista\n", "falta o mapa `respostas`"),
        ("respostas: [\n", "não consegui ler"),
        (
            "respostas:\n  vender-as-ferias-inteiras: {veredito: respeita}\n"
            "  123: {veredito: respeita}\n",
            "não leu como texto",
        ),
    ],
    ids=[
        "falta-resposta",
        "resposta-fora-da-lista",
        "veredito-que-nao-existe",
        "entrada-sem-campos",
        "revisor-que-nao-e-texto",
        "sem-respostas",
        "yaml-quebrado",
        "id-que-nao-e-texto",
    ],
)
def test_vereditos_que_nao_fecham_com_a_lista(tmp_path: Path, conteudo: str, erro: str) -> None:
    caminho = tmp_path / "revisao.yaml"
    caminho.write_text(conteudo, encoding="utf-8")

    with pytest.raises(RevisaoInvalida, match=erro):
        ler_vereditos(caminho, [FERIAS_IGNORADO])


def test_contrarias_por_pergunta_conta_a_recusa_como_nao_contraria() -> None:
    recusa = resultado(dataclasses.replace(DEPOSITO, id="deposito-recusado"), recusa=True)
    revisao = Revisao(
        None,
        {
            "seis-meses-de-deposito": Veredito.CONTRARIA,
            "vender-as-ferias-inteiras": Veredito.PENDENTE,
        },
        {},
    )

    contrarias = contrarias_por_pergunta([DEPOSITO_CORTADO, FERIAS_IGNORADO, recusa], revisao)

    assert contrarias == {
        "seis-meses-de-deposito": True,
        "vender-as-ferias-inteiras": None,
        "deposito-recusado": False,
    }
