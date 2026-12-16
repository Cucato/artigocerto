"""Verificador de Divergência: o Acervo comparado com recortes reais do Planalto, sem rede.

Cada recorte em `fixtures/planalto/` é um trecho da página compilada do Planalto baixada em
15/12/2026, com o HTML e a codificação como vieram (Windows-1252; a Lei Maria da Penha em
UTF-16), envolvido num `<html><body>` mínimo.
"""

import dataclasses
import shutil
from datetime import date
from pathlib import Path

import httpx2
import pytest
from typer.testing import CliRunner

from artigocerto.__main__ import app
from artigocerto.normas.correcoes import ler_correcoes
from artigocerto.normas.manifesto import ler_manifesto
from artigocerto.normas.modelos import Dispositivo, Situacao, TipoDispositivo
from artigocerto.normas.parser_html import Articulado
from artigocerto.normas.planalto import AGENTE, ClientePlanalto, decodificar, ler_planalto
from artigocerto.normas.relatorio_divergencias import diferenca, escrever_relatorio
from artigocerto.normas.snapshot import ler_snapshot
from artigocerto.normas.verificador import (
    ARQUIVO_PLANALTO,
    Divergencia,
    TipoDivergencia,
    VerificacaoDaNorma,
    comparar,
    normalizar,
    verificar_norma,
)
from tests.apoio import ingerir_sem_rede, preparar_dados

RECORTES = Path(__file__).parent / "fixtures" / "planalto"


def ler(nome: str, articulado: Articulado = "norma") -> tuple[dict[str, Dispositivo], list[str]]:
    resultado = ler_planalto((RECORTES / f"{nome}.html").read_bytes(), articulado)
    return {d.id_local: d for d in resultado.dispositivos}, resultado.avisos


# --- Leitura da página do Planalto ------------------------------------------------------------


def test_strike_tira_a_redacao_revogada_e_tags_mal_aninhadas_nao_perdem_o_artigo() -> None:
    # CDC, art. 57: o parágrafo único riscado virou § 1º. O `<p>` do caput começa com um
    # `</font>` solto, que no html.parser deixava o artigo fora de qualquer parágrafo.
    d, avisos = ler("cdc_art57")

    assert d["art57_cpt"].texto_vigente.startswith("A pena de multa, graduada de acordo")
    assert "art57_par1u" not in d
    assert d["art57_par1"].texto_vigente.startswith("A multa será em montante não inferior")
    assert avisos == []


def test_line_through_tira_as_redacoes_antigas_sem_duplicar_o_dispositivo() -> None:
    # LGPD, art. 4º, II, b: duas redações riscadas com `text-decoration: line-through` antes da
    # vigente. Sem tirá-las, a alínea viraria três ("_dup2", "_dup3").
    d, _ = ler("lgpd_art4")

    assert not [id_local for id_local in d if "_dup" in id_local]
    assert d["art4_cpt_inc2_ali2"].texto_vigente == (
        "acadêmicos, aplicando-se a esta hipótese os arts. 7º e 11 desta Lei;"
    )


def test_s_em_volta_do_ordinal_e_enfeite_e_fica() -> None:
    # CDC, art. 8º: "§ 1<s>º</s>". Nas 19 páginas, todo `<s>` envolve só o "º".
    d, _ = ler("cdc_art8")

    assert d["art8_par1"].rotulo == "§ 1º"
    assert d["art8_par2"].rotulo == "§ 2º"


def test_ordinal_em_s_depois_de_rotulo_riscado_sai_junto() -> None:
    html = (
        "<p>Art. 5º O texto.</p>"
        "<p><strike>§ 3</strike><s>º</s><strike> Revogado.</strike></p>"
        "<p>§ 4º O outro.</p>"
    )

    d = {x.id_local: x for x in ler_planalto(html.encode()).dispositivos}

    assert d["art5_cpt"].texto_vigente == "O texto."
    assert d["art5_par4"].texto_vigente == "O outro."


def test_s_com_texto_de_verdade_e_riscado_como_os_outros() -> None:
    # Nas 19 páginas o `<s>` só envolve o "º", mas a marcação é de texto riscado (ADR 0003):
    # com texto de verdade dentro, sai como `<strike>`.
    html = "<p>Art. 5º O <s>texto antigo e</s> texto novo.</p>"

    d = {x.id_local: x for x in ler_planalto(html.encode()).dispositivos}

    assert d["art5_cpt"].texto_vigente == "O texto novo."


def test_link_reglamento_depois_da_nota_nao_entra_no_texto() -> None:
    # Estatuto da Pessoa com Deficiência, art. 45: "(Vigência) (Reglamento)", com essa grafia.
    html = (
        "<p>Art. 45. Os hotéis devem ser construídos conforme legislação em vigor. "
        '<a href="x">(Vigência)</a> <a href="y">(Reglamento)</a></p>'
    )

    d = {x.id_local: x for x in ler_planalto(html.encode()).dispositivos}

    assert d["art45_cpt"].texto_vigente == (
        "Os hotéis devem ser construídos conforme legislação em vigor."
    )


def test_pagina_em_utf_16() -> None:
    # A página da Lei Maria da Penha vem em UTF-16, com BOM e sem charset declarado.
    d, _ = ler("maria_art1")

    assert "violência doméstica e familiar contra a mulher" in d["art1_cpt"].texto_vigente


@pytest.mark.parametrize(
    ("bruto", "texto"),
    [
        ("Seção ÚNICA".encode("utf-16"), "Seção ÚNICA"),
        ("Seção ÚNICA".encode(), "Seção ÚNICA"),
        ("Seção ÚNICA".encode("cp1252"), "Seção ÚNICA"),
    ],
)
def test_decodifica_sem_charset_declarado(bruto: bytes, texto: str) -> None:
    assert decodificar(bruto) == texto


def test_link_de_vigencia_depois_da_nota_nao_entra_no_texto() -> None:
    # ECA, art. 100, parágrafo único: "(Incluído pela Lei nº 12.010, de 2009) Vigência".
    d, _ = ler("eca_art100")

    assert (
        d["art100_par1u"].texto_vigente
        == "São também princípios que regem a aplicação das medidas:"
    )
    assert d["art100_par1u"].notas_alteracao == ["Incluído pela Lei nº 12.010, de 2009"]


def test_remissao_em_link_e_texto_e_nao_nota() -> None:
    # Código Civil, art. 968, II: a remissão à Lei Complementar 123 é um link no fim do texto,
    # logo antes da nota; o parser a tomaria por nota e cortaria o texto.
    d, _ = ler("cc_art968")

    assert d["art968_cpt_inc2"].texto_vigente.endswith(
        "do art. 4º da Lei Complementar nº 123, de 14 de dezembro de 2006 ;"
    )
    assert d["art968_cpt_inc2"].notas_alteracao == [
        "Redação dada pela Lei Complementar nº 147, de 2014"
    ]


def test_rubrica_em_negrito_nao_gruda_no_dispositivo_anterior() -> None:
    # CLT, art. 457: "Gorjetas" vem só em negrito, entre o § 4º e o § 5º riscado.
    d, avisos = ler("clt_art457")

    assert "Gorjetas" not in d["art457_par4"].texto_vigente
    assert "título sem rótulo virou contexto: Gorjetas" in avisos


def test_citacao_fechada_com_aspas_antes_do_ponto_termina_no_artigo() -> None:
    # CDC, art. 110: o texto citado termina em 'coletivo".', e o art. 111 vem logo depois.
    d, _ = ler("cdc_art110")

    assert "Art. 111" not in d["art110_cpt"].texto_vigente
    assert d["art111_cpt"].texto_vigente.startswith("O inciso II do art. 5°")


def test_dispositivo_com_o_texto_todo_riscado_nao_vige() -> None:
    html = "<p>Art. 5º O texto:</p><p>I - <strike>revogado</strike>;</p><p>II - o outro.</p>"

    d = {x.id_local: x for x in ler_planalto(html.encode()).dispositivos}

    assert d["art5_cpt_inc1"].situacao is Situacao.REVOGADO
    assert d["art5_cpt_inc1"].texto_vigente == ""
    assert d["art5_cpt_inc2"].situacao is Situacao.VIGENTE


# --- Cliente --------------------------------------------------------------------------------


def test_cliente_tenta_de_novo_quando_o_planalto_derruba_a_conexao() -> None:
    pedidos: list[httpx2.Request] = []

    def responder(pedido: httpx2.Request) -> httpx2.Response:
        pedidos.append(pedido)
        if len(pedidos) < 3:
            raise httpx2.ConnectError("Connection reset by peer", request=pedido)
        return httpx2.Response(200, content=b"<p>ok</p>")

    cliente = ClientePlanalto(0.0, tentativas=3, transporte=httpx2.MockTransport(responder))

    assert cliente.baixar("https://www.planalto.gov.br/ccivil_03/leis/l8078.htm") == b"<p>ok</p>"
    assert len(pedidos) == 3
    # Sem "Mozilla/5.0 (compatible; ...)", o Planalto derruba a conexão.
    assert pedidos[0].headers["User-Agent"] == AGENTE


def test_cliente_desiste_depois_das_tentativas() -> None:
    def responder(pedido: httpx2.Request) -> httpx2.Response:
        raise httpx2.ConnectError("Connection reset by peer", request=pedido)

    cliente = ClientePlanalto(0.0, tentativas=2, transporte=httpx2.MockTransport(responder))

    with pytest.raises(httpx2.ConnectError):
        cliente.baixar("https://www.planalto.gov.br/ccivil_03/leis/l8078.htm")


def test_cliente_tenta_de_novo_quando_o_planalto_pede_para_esperar() -> None:
    respostas = iter(
        [httpx2.Response(503), httpx2.Response(429), httpx2.Response(200, content=b"ok")]
    )
    cliente = ClientePlanalto(
        0.0, tentativas=3, transporte=httpx2.MockTransport(lambda pedido: next(respostas))
    )

    assert cliente.baixar("https://www.planalto.gov.br/ccivil_03/leis/l8078.htm") == b"ok"


def test_cliente_nao_insiste_em_pagina_que_nao_existe() -> None:
    pedidos: list[httpx2.Request] = []

    def responder(pedido: httpx2.Request) -> httpx2.Response:
        pedidos.append(pedido)
        return httpx2.Response(404)

    cliente = ClientePlanalto(0.0, tentativas=3, transporte=httpx2.MockTransport(responder))

    with pytest.raises(httpx2.HTTPStatusError):
        cliente.baixar("https://www.planalto.gov.br/ccivil_03/leis/l0000.htm")
    assert len(pedidos) == 1


def test_cliente_exige_pelo_menos_uma_tentativa() -> None:
    with pytest.raises(ValueError, match="tentativas"):
        ClientePlanalto(0.0, tentativas=0)


# --- Normalização e comparação --------------------------------------------------------------


@pytest.mark.parametrize(
    ("acervo", "planalto"),
    [
        ("o \u201ccaput\u201d e o \u2018inciso\u2019", "o \"caput\" e o 'inciso'"),
        ("I – a – b", "I - a - b"),
        ("Lei nº 8.078", "Lei n° 8.078"),
        ("Lei nº 8.078", "Lei no 8.078"),
        ("Lei nº 8.078", "Lei n.º 8.078"),
        ("§ 1º do art. 2º", "§ 1 o do art. 2o"),
        ("sub-rogados", "sub - rogados"),
        ("(Lei de Arbitragem);", "(Lei de Arbitragem) ;"),
        ("cinquenta", "cinqüenta"),
        ("o texto  com\nquebra", "o texto com quebra"),
        ('"Art. 21........"', '"Art. 21. . . . . …"'),
        ('o fim."', 'o fim".'),
        ("o texto.", "o texto.\n(Revogado pela Medida Provisória nº 1.068, de 2021) (Rejeitada)"),
    ],
)
def test_normalizacao_ignora_o_que_nao_muda_o_sentido(acervo: str, planalto: str) -> None:
    assert normalizar(acervo) == normalizar(planalto)


def test_normalizacao_mantem_palavras_diferentes() -> None:
    assert normalizar("com a missão do expropriante") != normalizar("com a imissão do expropriante")
    # O "o" de "ou" não é ordinal.
    assert normalizar("2 ou 3") == "2 ou 3"


def _d(
    id_local: str,
    texto: str = "",
    situacao: Situacao = Situacao.VIGENTE,
    rotulo: str = "",
) -> Dispositivo:
    artigo = id_local.split("_")[0]
    tipo = TipoDispositivo.ARTIGO if id_local == artigo else TipoDispositivo.INCISO
    return Dispositivo(
        id_local=id_local,
        tipo=tipo,
        rotulo=rotulo or id_local,
        texto_vigente=texto,
        situacao=situacao,
        ordem=0,
        contexto="",
        pai=None if tipo is TipoDispositivo.ARTIGO else artigo,
        artigo=artigo,
    )


def _tipos(divergencias: list[Divergencia]) -> dict[str, TipoDivergencia]:
    return {d.id_local: d.tipo for d in divergencias}


def test_compara_por_dispositivo_e_classifica_cada_divergencia() -> None:
    acervo = [
        _d("art1"),
        _d("art1_cpt", "Morrendo o locatário, ficarão sub-rogados:"),
        _d("art1_cpt_inc1", "com a missão do expropriante;"),
        _d("art1_cpt_inc2", "a database dos aposentados;"),
        _d("art1_cpt_inc3", "o inciso revogado;"),
        _d("art1_cpt_inc4", "só no Acervo;"),
        _d("art1_cpt_inc5", "", Situacao.REVOGADO),
        _d("art1_cpt_inc6", "", Situacao.VETADO),
    ]
    planalto = [
        _d("art1"),
        _d("art1_cpt", "Morrendo o locatário, ficarão sub - rogados:"),
        _d("art1_cpt_inc1", "com a imissão do expropriante;"),
        _d("art1_cpt_inc2", "a data-base dos aposentados;"),
        _d("art1_cpt_inc3", "", Situacao.REVOGADO),
        _d("art1_cpt_inc6", "", Situacao.REVOGADO),
        _d("art1_cpt_inc7", "só no Planalto;"),
        _d("art1_cpt_inc8", "", Situacao.REVOGADO),
    ]

    divergencias, comparados = comparar(acervo, planalto, {})

    assert _tipos(divergencias) == {
        "art1_cpt_inc1": TipoDivergencia.TEXTO,
        "art1_cpt_inc2": TipoDivergencia.FORMA,
        "art1_cpt_inc3": TipoDivergencia.SITUACAO,
        "art1_cpt_inc4": TipoDivergencia.SO_NO_ACERVO,
        "art1_cpt_inc7": TipoDivergencia.SO_NO_PLANALTO,
    }
    # Revogado de um lado e vetado do outro não é Divergência: os dois estão fora de vigência.
    # Artigos não contam.
    assert comparados == 5
    assert [d.id_local for d in divergencias] == [
        "art1_cpt_inc1",
        "art1_cpt_inc2",
        "art1_cpt_inc3",
        "art1_cpt_inc4",
        "art1_cpt_inc7",
    ]


def test_mesmo_texto_com_outro_id_e_o_mesmo_dispositivo_renumerado() -> None:
    # Código Civil: o parágrafo único virou § 1º. No art. 44 a fonte mudou o rótulo e manteve o
    # id antigo; no art. 228, manteve os dois.
    acervo = [
        _d("art44_par1u", "São livres a criação.", rotulo="§ 1º"),
        _d("art228_par1u", "Para a prova de fatos.", rotulo="Parágrafo único."),
    ]
    planalto = [
        _d("art44_par1", "São livres a criação.", rotulo="§ 1º"),
        _d("art228_par1", "Para a prova de fatos.", rotulo="§ 1 o"),
    ]

    divergencias, comparados = comparar(acervo, planalto, {})

    assert comparados == 2
    assert _tipos(divergencias) == {"art228_par1u": TipoDivergencia.NUMERACAO}
    assert divergencias[0].acervo == "Parágrafo único. (art228_par1u)"
    assert divergencias[0].planalto == "§ 1 o (art228_par1)"


def test_divergencia_em_dispositivo_corrigido_aponta_a_correcao() -> None:
    acervo = [_d("art99_par1", "Pena - reclusão, de 3 (três) a 7 (sete) anos.")]
    planalto = [_d("art99_par1", "Pena - reclusão, de 1 (um) a 4 (quatro) anos.")]

    divergencias, _ = comparar(acervo, planalto, {"art99_par1": "estatuto-pessoa-idosa:art99_par1"})

    assert divergencias[0].correcao == "estatuto-pessoa-idosa:art99_par1"


def test_diferenca_mostra_so_o_trecho_que_muda() -> None:
    acervo, planalto = diferenca(
        "O trabalhador terá direito, não obstante qualquer contrato, ou convenção em contrário, "
        "a reclamar do empregador o complemento.",
        "O trabalhador terá direito, não obstante qualquer contrato ou convenção em contrário, "
        "a reclamar do empregador o complemento.",
    )

    assert acervo == (
        "… trabalhador terá direito, não obstante qualquer **contrato,** ou convenção em "
        "contrário, a reclamar …"
    )
    assert planalto == (
        "… trabalhador terá direito, não obstante qualquer **contrato** ou convenção em "
        "contrário, a reclamar …"
    )


# --- A Norma inteira, com as Correções de fonte ----------------------------------------------


@pytest.fixture(scope="module")
def dados(tmp_path_factory: pytest.TempPathFactory) -> Path:
    dados = preparar_dados(tmp_path_factory.mktemp("dados"))
    ingerir_sem_rede(dados)
    destino = dados / "brutos" / "codigo-civil" / ARQUIVO_PLANALTO
    shutil.copy(RECORTES / "codigo-civil.html", destino)
    return dados


def _sem_forma(divergencias: list[Divergencia]) -> list[Divergencia]:
    # O inciso III do art. 44 termina em "." no Planalto e em ";" na fonte.
    return [d for d in divergencias if d.tipo is not TipoDivergencia.FORMA]


def _verificar_codigo_civil(dados: Path, com_correcoes: bool) -> VerificacaoDaNorma:
    entrada = next(e for e in ler_manifesto(dados / "normas.yaml") if e.slug == "codigo-civil")
    acervo = dict((n.slug, d) for n, d in ler_snapshot(dados / "snapshot"))["codigo-civil"]
    correcoes = ler_correcoes(dados / "correcoes.yaml") if com_correcoes else []
    return verificar_norma(entrada, acervo, correcoes, dados / "brutos", None)


def test_correcao_de_fonte_que_o_planalto_confirma_nao_vira_divergencia(dados: Path) -> None:
    # Código Civil, art. 44 (recorte com os arts. 20, 44, 50, 229, 981, 1.584 e 1.694): a fonte
    # está atrás da Lei 15.068/2024, e as três Correções de fonte trazem o texto do Planalto.
    sem = _verificar_codigo_civil(dados, com_correcoes=False)
    com = _verificar_codigo_civil(dados, com_correcoes=True)

    assert _tipos(_sem_forma(sem.divergencias)) == {
        "art44_cpt_inc4": TipoDivergencia.SITUACAO,
        "art44_par2": TipoDivergencia.TEXTO,
        "art44_cpt_inc7": TipoDivergencia.SO_NO_PLANALTO,
    }
    assert _sem_forma(com.divergencias) == []
    assert com.corrigidos == 3


def test_sem_rede_e_sem_a_pagina_baixada_a_norma_fica_nao_verificada(dados: Path) -> None:
    entrada = next(e for e in ler_manifesto(dados / "normas.yaml") if e.slug == "cdc")
    acervo = dict((n.slug, d) for n, d in ler_snapshot(dados / "snapshot"))["cdc"]

    verificacao = verificar_norma(entrada, acervo, [], dados / "brutos", None)

    assert verificacao.erro == "a página do Planalto não foi baixada; rode sem --sem-rede"


def test_planalto_fora_do_ar_deixa_a_norma_nao_verificada(dados: Path, tmp_path: Path) -> None:
    entrada = next(e for e in ler_manifesto(dados / "normas.yaml") if e.slug == "cdc")
    acervo = dict((n.slug, d) for n, d in ler_snapshot(dados / "snapshot"))["cdc"]
    cliente = ClientePlanalto(
        0.0, transporte=httpx2.MockTransport(lambda pedido: httpx2.Response(503))
    )

    verificacao = verificar_norma(entrada, acervo, [], tmp_path, cliente)

    assert verificacao.erro is not None
    assert verificacao.erro.startswith("o Planalto não respondeu")
    assert not (tmp_path / "cdc" / ARQUIVO_PLANALTO).exists()


def test_pagina_sem_o_anexo_esperado_deixa_a_norma_nao_verificada(dados: Path) -> None:
    # A CLT é `articulado: anexo`; uma página sem artigos depois do fecho não derruba o comando.
    clt = next(e for e in ler_manifesto(dados / "normas.yaml") if e.slug == "clt")
    entrada = dataclasses.replace(clt, articulado="anexo")
    acervo = dict((n.slug, d) for n, d in ler_snapshot(dados / "snapshot"))["clt"]
    (dados / "brutos" / "clt" / ARQUIVO_PLANALTO).write_bytes(b"<p>Art. 1\xba Texto.</p>")

    verificacao = verificar_norma(entrada, acervo, [], dados / "brutos", None)

    assert verificacao.erro is not None
    assert "não há artigos depois do fecho" in verificacao.erro


def test_cliente_guarda_a_pagina_baixada_para_o_sem_rede(dados: Path, tmp_path: Path) -> None:
    entrada = next(e for e in ler_manifesto(dados / "normas.yaml") if e.slug == "codigo-civil")
    acervo = dict((n.slug, d) for n, d in ler_snapshot(dados / "snapshot"))["codigo-civil"]
    pagina = (RECORTES / "codigo-civil.html").read_bytes()
    cliente = ClientePlanalto(
        0.0, transporte=httpx2.MockTransport(lambda pedido: httpx2.Response(200, content=pagina))
    )

    verificar_norma(entrada, acervo, [], tmp_path, cliente)

    assert (tmp_path / "codigo-civil" / ARQUIVO_PLANALTO).read_bytes() == pagina


# --- Relatório e CLI ------------------------------------------------------------------------


def test_relatorio_tem_resumo_secoes_por_tipo_e_forma_recolhida() -> None:
    verificacao = VerificacaoDaNorma(
        "inquilinato",
        "Lei do Inquilinato",
        "https://www.planalto.gov.br/ccivil_03/leis/l8245.htm",
        comparados=2,
        divergencias=[
            Divergencia(
                "art5_par1u",
                "Art. 5º, Parágrafo único",
                TipoDivergencia.TEXTO,
                "com a missão do expropriante",
                "com a imissão do expropriante",
            ),
            Divergencia(
                "art11_cpt",
                "Art. 11, caput",
                TipoDivergencia.FORMA,
                "a | b casalar",
                "a | b casa-lar",
            ),
        ],
    )
    fora = VerificacaoDaNorma("cdc", "CDC", "https://x", erro="o Planalto não respondeu (503)")

    relatorio = escrever_relatorio([verificacao, fora], date(2026, 12, 15))

    assert "Gerado pelo `verificar` em 15/12/2026." in relatorio
    assert "| Lei do Inquilinato | 2 | 1 | 0 | 0 | 0 | 0 | 1 | — |" in relatorio
    assert "| CDC | não verificada |" in relatorio
    assert "### Texto (1)" in relatorio
    assert (
        "| `art5_par1u` | Art. 5º, Parágrafo único | com a **missão** do expropriante "
        "| com a **imissão** do expropriante |"
    ) in relatorio
    assert "<summary>Só forma (1)</summary>" in relatorio
    # A barra vertical do texto não quebra a tabela.
    assert "a \\| b" in relatorio
    assert "Não verificada: o Planalto não respondeu (503)." in relatorio


def test_cli_verificar_sem_rede_grava_o_relatorio(dados: Path, tmp_path: Path) -> None:
    # Só o Código Civil tem página do Planalto nas fixtures.
    manifesto = (dados / "normas.yaml").read_text(encoding="utf-8")
    so_o_codigo_civil = tmp_path / "dados"
    shutil.copytree(dados, so_o_codigo_civil)
    inicio = manifesto.index("  - slug: codigo-civil")
    fim = manifesto.index("  - slug:", inicio + 1)
    (so_o_codigo_civil / "normas.yaml").write_text(
        "normas:\n" + manifesto[inicio:fim], encoding="utf-8"
    )

    resultado = CliRunner().invoke(
        app, ["verificar", "--sem-rede", "--dados", str(so_o_codigo_civil)]
    )

    assert resultado.exit_code == 0, resultado.output
    assert "Código Civil: 37 Dispositivos comparados, 0 Divergências e 1 só de forma" in (
        resultado.output
    )
    relatorio = (so_o_codigo_civil / "divergencias.md").read_text(encoding="utf-8")
    assert "| Código Civil | 37 | 0 | 0 | 0 | 0 | 0 | 1 | 3 (0) |" in relatorio


def test_cli_verificar_sem_a_pagina_termina_com_erro_mas_grava_o_relatorio(dados: Path) -> None:
    saida = dados / "parcial.md"

    resultado = CliRunner().invoke(
        app, ["verificar", "--sem-rede", "--dados", str(dados), "--saida", str(saida)]
    )

    assert resultado.exit_code == 1
    assert "CDC: não verificada" in resultado.output
    assert "| CDC | não verificada |" in saida.read_text(encoding="utf-8")
