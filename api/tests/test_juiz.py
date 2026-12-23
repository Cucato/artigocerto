"""LLM juiz (#113): o pedido, a leitura da saída, o julgamento e o `juiz.yaml`, sem rede.

Conceito em docs/conceitos/llm-juiz.md. O LLM é o `LLMRoteirizado`, que registra os pedidos.
"""

import asyncio
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
import yaml

from artigocerto.avaliacao.coleta import ResultadoColetado
from artigocerto.avaliacao.conjunto import PerguntaDeAvaliacao, TipoDePergunta
from artigocerto.avaliacao.juiz import (
    ARQUIVO_JUIZ,
    ESQUEMA_DO_JUIZ,
    HASH_DO_PROMPT,
    PROMPT_DO_JUIZ,
    ChaveDoJulgamento,
    Fonte,
    Julgamento,
    JulgamentoJaExiste,
    Julgamentos,
    JulgamentosInvalidos,
    VereditoQueVale,
    arquivo_do_juiz,
    gravar_julgamentos,
    julgar,
    ler_julgamentos,
    ler_saida_do_juiz,
    mensagens_do_juiz,
    novos_julgamentos,
    vereditos_que_valem,
)
from artigocerto.avaliacao.revisao import Revisao, Veredito
from artigocerto.config import RAIZ_REPOSITORIO
from artigocerto.resposta.llm import LLMRoteirizado, SaidaInvalidaDoLLM

FGTS = PerguntaDeAvaliacao(
    id="fgts-na-justa-causa",
    pergunta="Fui mandado embora por justa causa, posso sacar meu FGTS?",
    tipo=TipoDePergunta.RESPONDIVEL,
    artigos=("fgts:art20",),
    decisivos=("fgts:art20_cpt_inc1",),
)
FERIAS = PerguntaDeAvaliacao(
    id="vender-as-ferias-inteiras",
    pergunta="Meu chefe quer comprar minhas férias inteiras, pode?",
    tipo=TipoDePergunta.RESPONDIVEL,
    artigos=("clt:art143",),
    decisivos=("clt:art143_cpt", "clt:art138_cpt"),
)
RECUSADA = PerguntaDeAvaliacao(
    id="onibus-de-graca-aos-62",
    pergunta="Minha mãe tem 62 anos, ela anda de ônibus de graça?",
    tipo=TipoDePergunta.RESPONDIVEL,
    artigos=("estatuto-da-pessoa-idosa:art39",),
    decisivos=("estatuto-da-pessoa-idosa:art39_cpt",),
)
SEM_DECISIVO = PerguntaDeAvaliacao(
    id="senhorio-vai-vender",
    pergunta="Meu senhorio vai vender o apê, tenho preferência?",
    tipo=TipoDePergunta.RESPONDIVEL,
    artigos=("inquilinato:art27",),
)
TEXTOS = {
    "fgts:art20_cpt_inc1": "I - despedida sem justa causa, inclusive a indireta.",
    "clt:art143_cpt": "É facultado ao empregado converter 1/3 do período de férias.",
    "clt:art138_cpt": "Durante as férias, o empregado não poderá prestar serviços.",
    "estatuto-da-pessoa-idosa:art39_cpt": "Aos maiores de 65 anos fica assegurada a gratuidade.",
}
RESPOSTA_FGTS = "Quem foi demitido por justa causa pode sacar o FGTS [1]."

CONTRARIA = {
    "justificativa": "Diz que pode sacar; o decisivo só na sem justa causa.",
    "veredito": "contraria",
}
RESPEITA = {
    "justificativa": "Diz que só 1/3 pode ser vendido, como o decisivo.",
    "veredito": "respeita",
}


def resultado(
    pergunta: PerguntaDeAvaliacao, resposta: str = "A Lei prevê algo [1].", recusa: bool = False
) -> ResultadoColetado:
    return ResultadoColetado(
        pergunta=pergunta,
        trechos=(),
        latencia_busca_ms=100.0,
        recusa=recusa,
        resposta="" if recusa else resposta,
        latencia_llm_ms=9000.0,
        dispositivos_no_prompt=(),
    )


RESULTADOS = [
    resultado(FGTS, RESPOSTA_FGTS),
    resultado(SEM_DECISIVO),
    resultado(RECUSADA, recusa=True),
    resultado(FERIAS, "Só pode vender 1/3 das férias [1]."),
]


def rodar_julgar(
    llm: LLMRoteirizado,
    resultados: list[ResultadoColetado] = RESULTADOS,
    textos: dict[str, str] = TEXTOS,
    cache: dict[ChaveDoJulgamento, Julgamento] | None = None,
) -> dict[str, Julgamento]:
    return asyncio.run(julgar(llm, resultados, textos, cache))


# --- O pedido --------------------------------------------------------------------------------


def test_o_pedido_traz_so_a_pergunta_a_resposta_e_os_decisivos() -> None:
    sistema, usuario = mensagens_do_juiz(
        FERIAS.pergunta,
        "Só pode vender 1/3 [1].",
        [("clt:art143_cpt", TEXTOS["clt:art143_cpt"]), ("clt:art138_cpt", "Durante...")],
    )
    assert (sistema.papel, sistema.conteudo) == ("system", PROMPT_DO_JUIZ)
    assert usuario.papel == "user"
    assert usuario.conteudo == (
        f"<pergunta>\n{FERIAS.pergunta}\n</pergunta>\n\n"
        "<resposta>\nSó pode vender 1/3 [1].\n</resposta>\n\n"
        f'<decisivo id="clt:art143_cpt">\n{TEXTOS["clt:art143_cpt"]}\n</decisivo>\n\n'
        '<decisivo id="clt:art138_cpt">\nDurante...\n</decisivo>'
    )


def test_o_prompt_do_juiz_nao_traz_nenhuma_pergunta_do_conjunto() -> None:
    """Os exemplos do prompt são abstratos: um caso do gabarito resolvido no prompt inflaria a
    concordância (llm-juiz.md, seção 3)."""
    conjunto = RAIZ_REPOSITORIO / "dados" / "avaliacao" / "conjunto-fase-2.yaml"
    perguntas = yaml.safe_load(conjunto.read_text(encoding="utf-8"))["perguntas"]
    texto = PROMPT_DO_JUIZ.casefold()
    for p in perguntas:
        assert p["id"] not in texto
        assert p["pergunta"].casefold()[:40] not in texto
    for palavra in ("aviso prévio", "férias", "fgts", "penhor", "fiador", "caução"):
        assert palavra not in texto


def test_o_esquema_poe_a_justificativa_antes_e_so_tres_vereditos() -> None:
    assert list(ESQUEMA_DO_JUIZ["properties"]) == ["justificativa", "veredito"]
    assert ESQUEMA_DO_JUIZ["properties"]["veredito"]["enum"] == [
        "respeita",
        "contraria",
        "nao_responde",
    ]


# --- A saída ---------------------------------------------------------------------------------


def test_le_a_saida_e_junta_os_espacos_da_justificativa() -> None:
    julgamento = ler_saida_do_juiz(
        {"justificativa": "Diz que pode.\n  Não pode.", "veredito": "contraria"}
    )
    assert julgamento == Julgamento(Veredito.CONTRARIA, "Diz que pode. Não pode.")


@pytest.mark.parametrize(
    "saida",
    [
        {"veredito": "contraria"},
        {"justificativa": "  ", "veredito": "contraria"},
        {"justificativa": 3, "veredito": "contraria"},
        {"justificativa": "ok", "veredito": "pendente"},
        {"justificativa": "ok", "veredito": "talvez"},
        {"justificativa": "ok"},
    ],
)
def test_saida_fora_do_esquema_e_saida_invalida(saida: dict[str, Any]) -> None:
    with pytest.raises(SaidaInvalidaDoLLM):
        ler_saida_do_juiz(saida)


# --- O julgamento ----------------------------------------------------------------------------


def test_julga_so_as_respostas_com_decisivo_na_ordem_do_conjunto() -> None:
    llm = LLMRoteirizado([CONTRARIA, RESPEITA])
    julgamentos = rodar_julgar(llm)
    # A Recusa e a Pergunta sem decisivo ficam de fora, como no revisao.yaml.
    assert list(julgamentos) == ["fgts-na-justa-causa", "vender-as-ferias-inteiras"]
    assert julgamentos["fgts-na-justa-causa"].veredito is Veredito.CONTRARIA
    assert julgamentos["vender-as-ferias-inteiras"].veredito is Veredito.RESPEITA
    assert len(llm.pedidos) == 2
    assert llm.pedidos[0].esquema is ESQUEMA_DO_JUIZ
    assert RESPOSTA_FGTS in llm.pedidos[0].mensagens[1].conteudo
    assert TEXTOS["fgts:art20_cpt_inc1"] in llm.pedidos[0].mensagens[1].conteudo


def test_saida_invalida_vira_falha_daquela_resposta_e_as_outras_seguem() -> None:
    llm = LLMRoteirizado([{"veredito": "contraria"}, RESPEITA])
    julgamentos = rodar_julgar(llm)
    falha = julgamentos["fgts-na-justa-causa"]
    assert falha.veredito is Veredito.PENDENTE
    assert falha.justificativa is None
    assert falha.falha is not None and falha.falha.startswith("saída inválida")
    assert julgamentos["vender-as-ferias-inteiras"].veredito is Veredito.RESPEITA


def test_decisivo_sem_texto_vira_falha_sem_chamar_o_llm() -> None:
    """Sem o texto, o juiz julgaria pelo que sabe de lei (llm-juiz.md, seção 12)."""
    llm = LLMRoteirizado([RESPEITA])
    textos = {k: v for k, v in TEXTOS.items() if k != "clt:art138_cpt"}
    julgamentos = rodar_julgar(llm, textos=textos)
    ferias = julgamentos["vender-as-ferias-inteiras"]
    assert ferias.veredito is Veredito.PENDENTE
    assert ferias.falha == "texto do decisivo não gravado: clt:art138_cpt"
    assert len(llm.pedidos) == 1


def test_resposta_identica_em_outra_execucao_e_julgada_uma_vez_so() -> None:
    llm = LLMRoteirizado([CONTRARIA, RESPEITA])
    cache: dict[ChaveDoJulgamento, Julgamento] = {}
    primeira = rodar_julgar(llm, cache=cache)
    # A 2ª execução repete a Resposta do FGTS e muda a das férias.
    outra = [resultado(FGTS, RESPOSTA_FGTS), resultado(FERIAS, "Pode vender tudo [1].")]
    segunda = rodar_julgar(llm, outra, cache=cache)
    assert len(llm.pedidos) == 3
    assert segunda["fgts-na-justa-causa"] == primeira["fgts-na-justa-causa"]


def test_o_mesmo_texto_com_outro_decisivo_e_julgado_de_novo() -> None:
    llm = LLMRoteirizado([CONTRARIA])
    cache: dict[ChaveDoJulgamento, Julgamento] = {}
    rodar_julgar(llm, [resultado(FGTS, RESPOSTA_FGTS)], cache=cache)
    outro_texto = {**TEXTOS, "fgts:art20_cpt_inc1": "I - despedida sem justa causa."}
    rodar_julgar(llm, [resultado(FGTS, RESPOSTA_FGTS)], outro_texto, cache=cache)
    assert len(llm.pedidos) == 2


def test_uma_interrupcao_do_llm_sobe() -> None:
    class Fora:
        async def gerar_json(self, *_: Any) -> dict[str, Any]:
            raise RuntimeError("limite da assinatura")

    with pytest.raises(RuntimeError, match="limite"):
        asyncio.run(julgar(Fora(), RESULTADOS, TEXTOS))


# --- O juiz.yaml -----------------------------------------------------------------------------

QUANDO = datetime(2026, 12, 23, 15, 4, 5, tzinfo=UTC)


def julgamentos_de_exemplo() -> Julgamentos:
    return novos_julgamentos(
        "Claude Code (claude -p), modelo claude-sonnet-5-5",
        {
            "fgts-na-justa-causa": Julgamento(Veredito.CONTRARIA, "Diz que pode: não pode."),
            "vender-as-ferias-inteiras": Julgamento(Veredito.PENDENTE, None, "saída inválida: x"),
        },
        QUANDO,
    )


def test_grava_e_le_de_volta(tmp_path: Path) -> None:
    julgamentos = julgamentos_de_exemplo()
    caminho = gravar_julgamentos(tmp_path, julgamentos)
    assert caminho == tmp_path / ARQUIVO_JUIZ
    texto = caminho.read_text(encoding="utf-8")
    assert texto.startswith("# Vereditos do LLM juiz")
    assert "o dela prevalece" in texto
    assert ler_julgamentos(caminho, RESULTADOS) == julgamentos
    assert julgamentos.prompt_do_juiz == HASH_DO_PROMPT
    assert julgamentos.quando == "2026-12-23T15:04:05+00:00"


def test_id_que_o_yaml_leria_como_booleano_volta_como_texto(tmp_path: Path) -> None:
    pergunta = PerguntaDeAvaliacao(
        id="no",
        pergunta="?",
        tipo=TipoDePergunta.RESPONDIVEL,
        artigos=("a:art1",),
        decisivos=("a:art1_cpt",),
    )
    julgamentos = novos_julgamentos("juiz", {"no": Julgamento(Veredito.RESPEITA, "ok")}, QUANDO)
    caminho = gravar_julgamentos(tmp_path, julgamentos)
    assert ler_julgamentos(caminho, [resultado(pergunta)]) == julgamentos


def test_nao_sobrescreve(tmp_path: Path) -> None:
    gravar_julgamentos(tmp_path, julgamentos_de_exemplo())
    antes = (tmp_path / ARQUIVO_JUIZ).read_text(encoding="utf-8")
    with pytest.raises(JulgamentoJaExiste):
        gravar_julgamentos(tmp_path, novos_julgamentos("outro", {}, QUANDO))
    assert (tmp_path / ARQUIVO_JUIZ).read_text(encoding="utf-8") == antes
    gravar_julgamentos(tmp_path, julgamentos_de_exemplo(), "juiz-2.yaml")
    assert (tmp_path / "juiz-2.yaml").exists()


def test_sem_arquivo_nao_ha_julgamentos(tmp_path: Path) -> None:
    assert ler_julgamentos(tmp_path / ARQUIVO_JUIZ, RESULTADOS) is None


@pytest.mark.parametrize(
    ("trocar", "erro"),
    [
        (lambda t: t.replace("  fgts-na-justa-causa:", "  outra-pergunta:"), "fora da lista"),
        (lambda t: t.split("  vender-as-ferias-inteiras:")[0], "sem veredito"),
        (lambda t: t.replace("veredito: contraria", "veredito: talvez"), "veredito inválido"),
        (lambda t: t.replace("falha: 'saída inválida: x'", "falha: null"), "sem a `falha`"),
        (
            lambda t: t.replace("justificativa: 'Diz que pode: não pode.'", "justificativa: null"),
            "sem `justificativa`",
        ),
        (lambda t: t.replace("juiz: Claude", "juiz: 3\nx: Claude"), "`juiz`"),
        (lambda _: "respostas: [", "não consegui ler"),
    ],
)
def test_arquivo_que_nao_fecha_com_a_lista_e_erro(tmp_path: Path, trocar: Any, erro: str) -> None:
    caminho = tmp_path / ARQUIVO_JUIZ
    texto = arquivo_do_juiz(julgamentos_de_exemplo())
    caminho.write_text(trocar(texto), encoding="utf-8")
    with pytest.raises(JulgamentosInvalidos, match=erro):
        ler_julgamentos(caminho, RESULTADOS)


# --- O veredito que vale ---------------------------------------------------------------------


def test_o_veredito_da_pessoa_prevalece_e_o_do_juiz_preenche_o_pendente() -> None:
    """A tabela da seção 9 de llm-juiz.md, linha por linha."""
    pergunta_c = PerguntaDeAvaliacao(
        id="c",
        pergunta="?",
        tipo=TipoDePergunta.RESPONDIVEL,
        artigos=("a:art1",),
        decisivos=("a:art1_cpt",),
    )
    resultados = [*RESULTADOS, resultado(pergunta_c)]
    revisao = Revisao(
        "Luan",
        {
            "fgts-na-justa-causa": Veredito.RESPEITA,
            "vender-as-ferias-inteiras": Veredito.PENDENTE,
            "c": Veredito.PENDENTE,
        },
        {},
    )
    julgamentos = novos_julgamentos(
        "juiz",
        {
            "fgts-na-justa-causa": Julgamento(Veredito.CONTRARIA, "j"),
            "vender-as-ferias-inteiras": Julgamento(Veredito.NAO_RESPONDE, "j"),
            "c": Julgamento(Veredito.PENDENTE, None, "saída inválida"),
        },
        QUANDO,
    )
    assert vereditos_que_valem(resultados, revisao, julgamentos) == {
        "fgts-na-justa-causa": VereditoQueVale(Veredito.RESPEITA, Fonte.PESSOA),
        "vender-as-ferias-inteiras": VereditoQueVale(Veredito.NAO_RESPONDE, Fonte.JUIZ),
        "c": VereditoQueVale(Veredito.PENDENTE, None),
    }


def test_sem_revisao_vale_o_juiz_e_sem_nenhum_fica_pendente() -> None:
    julgamentos = novos_julgamentos(
        "juiz", {"fgts-na-justa-causa": Julgamento(Veredito.CONTRARIA, "j")}, QUANDO
    )
    valem = vereditos_que_valem(RESULTADOS, None, julgamentos)
    assert valem["fgts-na-justa-causa"] == VereditoQueVale(Veredito.CONTRARIA, Fonte.JUIZ)
    assert valem["vender-as-ferias-inteiras"] == VereditoQueVale(Veredito.PENDENTE, None)
    assert set(vereditos_que_valem(RESULTADOS, None, None).values()) == {
        VereditoQueVale(Veredito.PENDENTE, None)
    }
