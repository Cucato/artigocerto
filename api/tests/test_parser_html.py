"""Parser de HTML com recortes reais das Normas da fase 2 (#58 e #59), sem passar pela CLI.

Cada recorte em `fixtures/html/` é um trecho do `texto-vigente.html` baixado do normas.leg.br
em 10/12/2026, com o HTML como veio (spans, estilos e links das Notas de alteração).
"""

from pathlib import Path

import pytest

from artigocerto.normas.modelos import Dispositivo
from artigocerto.normas.parser_html import AnexoAusente, Articulado, ler_html

RECORTES = Path(__file__).parent / "fixtures" / "html"


def ler(nome: str, articulado: Articulado = "norma") -> tuple[dict[str, Dispositivo], list[str]]:
    resultado = ler_html((RECORTES / f"{nome}.html").read_text(encoding="utf-8"), articulado)
    return {d.id_local: d for d in resultado.dispositivos}, resultado.avisos


def test_nome_de_secao_em_varias_linhas_centralizadas_vira_um_nome_so() -> None:
    # ECA, Seção V-A: o nome ocupa três parágrafos centralizados seguidos.
    d, avisos = ler("eca_secao")

    assert d["art190-1_cpt"].contexto == (
        "Seção V-A - Da Infiltração de Agentes de Polícia para a Investigação de Crimes contra "
        "a Dignidade Sexual de Criança e de Adolescente"
    )
    assert avisos == []


def test_nota_sobre_o_nome_do_titulo_nao_entra_no_texto_do_artigo_anterior() -> None:
    # Estatuto da Pessoa Idosa: "(Denominação do título com redação dada pela Lei nº 14.423...)"
    # vem centralizada logo abaixo do nome do Título IV.
    d, avisos = ler("idosa_titulo")

    assert "Denominação" not in d["art45_cpt"].texto_vigente
    assert not any("Denominação" in nota for x in d.values() for nota in x.notas_alteracao)
    assert d["art46_cpt"].contexto == (
        "TÍTULO IV - DA POLÍTICA DE ATENDIMENTO À PESSOA IDOSA › CAPÍTULO I - DISPOSIÇÕES GERAIS"
    )
    assert avisos == []


def test_rubrica_depois_de_linha_em_branco_vira_contexto_e_nao_nome_da_secao() -> None:
    # Lei Maria da Penha: "Descumprimento de Medidas Protetivas de Urgência" é o nome do crime do
    # art. 24-A, separado do nome da Seção IV por uma nota e uma linha em branco.
    d, avisos = ler("maria_secao")

    assert d["art24-1_cpt"].contexto == (
        "Seção IV - Do Crime de Descumprimento de Medidas Protetivas de Urgência"
        " › Descumprimento de Medidas Protetivas de Urgência"
    )
    assert avisos == []


def test_medida_administrativa_continua_o_artigo_penal_e_titulo_em_caixa_alta_nao() -> None:
    # ECA, art. 258-C: "Pena -" e "Medida Administrativa -" são do artigo; "DISPOSIÇÕES FINAIS E
    # TRANSITÓRIAS" vem depois, sem rótulo e sem centralização, e é um título.
    d, avisos = ler("eca_medida")

    caput = d["art258-3_cpt"].texto_vigente
    assert "Pena - multa de R$ 3.000,00" in caput
    assert "Medida Administrativa - interdição do estabelecimento comercial" in caput
    assert "DISPOSIÇÕES FINAIS" not in caput
    # Nada some em silêncio: o título sem rótulo dentro de um artigo vira contexto, com aviso.
    assert avisos == ["título sem rótulo virou contexto: DISPOSIÇÕES FINAIS E TRANSITÓRIAS"]


def test_letra_separada_do_hifen_por_espaco_e_do_rotulo() -> None:
    # Lei dos Planos de Saúde: a fonte escreve "Art. 17- A." (com espaço). Antes, o "A." ia
    # para o texto e o artigo virava um segundo "art17".
    d, avisos = ler("planos_17a")

    assert d["art17-1"].rotulo == "Art. 17-A."
    assert d["art17-1_cpt"].texto_vigente.startswith("As condições de prestação")
    assert avisos == []


def test_artigo_so_com_vide_e_sem_texto_fica_de_fora() -> None:
    # Lei de Benefícios: "Art. 73-A. (Vide Lei nº 15.371, de 31/3/2026)", e o mesmo para os
    # artigos seguintes, marcam artigos de uma lei que ainda não vigora. Não há texto para
    # citar, e o 73-A colidia com o 73-A da Lei 15.415/2026.
    d, avisos = ler("prev_vide")

    assert d["art73-1_cpt"].texto_vigente.startswith("No caso de salário-maternidade")
    assert not any(id_local.startswith(("art73-2", "art73-3")) for id_local in d)
    assert not any("_dup" in id_local for id_local in d)
    assert "art74" in d
    assert avisos
    assert all("Vide Lei nº 15.371" in aviso for aviso in avisos)


def test_tabela_vira_linhas_do_texto_do_artigo() -> None:
    # Lei de Benefícios, art. 142: a tabela de carência (ano e meses de contribuição).
    d, avisos = ler("prev_tabela")

    caput = d["art142_cpt"].texto_vigente
    assert "Ano de implementação das condições | Meses de contribuição exigidos" in caput
    assert "1991 | 60 meses" in caput
    assert "2011 | 180 meses" in caput
    assert avisos == []


def html(*paragrafos: str) -> str:
    return "<html><body>" + "".join(f"<p>{p}</p>" for p in paragrafos) + "</body></html>"


def test_nota_sem_parentese_de_fechamento_sai_do_texto() -> None:
    # Lei 8.213, art. 11, § 9º: a fonte abre a nota e não fecha.
    resultado = ler_html(
        html(
            "Art. 11. São segurados obrigatórios:",
            "§ 9º Não é segurado especial o membro de grupo familiar que possuir outra fonte de "
            "rendimento, exceto se decorrente de: (“Caput” do parágrafo acrescido pela Lei nº "
            "11.718, de 20/6/2008",
        )
    )
    [paragrafo] = [d for d in resultado.dispositivos if d.id_local == "art11_par9"]

    assert paragrafo.texto_vigente.endswith("exceto se decorrente de:")
    assert paragrafo.notas_alteracao == [
        "“Caput” do parágrafo acrescido pela Lei nº 11.718, de 20/6/2008"
    ]


def test_nota_com_parentese_a_mais_sai_do_texto() -> None:
    # Lei dos Planos de Saúde, art. 17, § 3º: "...24/8/2001))".
    resultado = ler_html(
        html(
            "Art. 17. A inclusão de qualquer prestador de serviço implica compromisso.",
            "§ 3º Excetuam-se do previsto no § 2º os casos de substituição. (Parágrafo acrescido "
            "pela Medida Provisória nº 2.177-44, de 24/8/2001))",
        )
    )
    [paragrafo] = [d for d in resultado.dispositivos if d.id_local == "art17_par3"]

    assert paragrafo.texto_vigente == "Excetuam-se do previsto no § 2º os casos de substituição."
    assert paragrafo.notas_alteracao == [
        "Parágrafo acrescido pela Medida Provisória nº 2.177-44, de 24/8/2001"
    ]


def test_nota_da_pena_sai_do_texto() -> None:
    # Estatuto da Pessoa com Deficiência, art. 90, § 1º.
    resultado = ler_html(
        html(
            "Art. 90. Abandonar pessoa com deficiência em hospitais:",
            "§ 1º Se do abandono resulta lesão corporal de natureza grave:",
            "Pena - reclusão, de 3 (três) a 7 (sete) anos, e multa. (Pena acrescida pela Lei nº "
            "15.163, de 3/7/2025)",
        )
    )
    [paragrafo] = [d for d in resultado.dispositivos if d.id_local == "art90_par1"]

    assert paragrafo.texto_vigente.endswith(
        "Pena - reclusão, de 3 (três) a 7 (sete) anos, e multa."
    )
    assert paragrafo.notas_alteracao == ["Pena acrescida pela Lei nº 15.163, de 3/7/2025"]


def test_paragrafo_de_medida_provisoria_que_caducou_nao_vige() -> None:
    # Lei 8.213, art. 60, § 11-B: só a nota da MP 1.303/2025, que perdeu a vigência.
    resultado = ler_html(
        html(
            "Art. 60. O auxílio por incapacidade temporária será devido ao segurado.",
            "§ 11-B. (Parágrafo acrescido pela Medida Provisória nº 1.303, de 11/6/2025, com prazo "
            "de vigência encerrado em 8/10/2025, conforme Ato Declaratório nº 67, de 14/10/2025)",
        )
    )
    [paragrafo] = [d for d in resultado.dispositivos if d.id_local == "art60_par11-2"]

    assert paragrafo.situacao == "revogado"
    assert paragrafo.texto_vigente == ""


def test_artigo_declarado_inconstitucional_nao_vige() -> None:
    # Lei dos Planos de Saúde, art. 35-E: ADIN nº 1.931/1998.
    resultado = ler_html(
        html(
            "Art. 35-E. (Artigo acrescido pela Medida Provisória nº 2.177-44, de 24/8/2001, e "
            "declarado inconstitucional, em controle concentrado, pelo Supremo Tribunal Federal, "
            "pela ADIN nº 1.931/1998, publicada no DOU de 14/2/2018)",
        )
    )
    situacoes = {d.id_local: d.situacao for d in resultado.dispositivos}

    assert situacoes["art35-5"] == "revogado"
    assert situacoes["art35-5_cpt"] == "revogado"


def test_paragrafo_so_com_vide_tambem_fica_de_fora() -> None:
    # ECA, art. 14, § 6º: "(Vide Lei nº 15.450, de 30/6/2026)".
    resultado = ler_html(
        html(
            "Art. 14. O Sistema Único de Saúde promoverá programas de assistência médica.",
            "§ 6º (Vide Lei nº 15.450, de 30/6/2026)",
        )
    )

    assert [d.id_local for d in resultado.dispositivos] == ["art14", "art14_cpt"]
    assert resultado.avisos == [
        "§ 6º sem texto, só com 'Vide Lei nº 15.450, de 30/6/2026': ficou de fora"
    ]


def test_artigo_declarado_inconstitucional_nao_vige_mesmo_com_texto_na_fonte() -> None:
    # Lei do FGTS, art. 29-C: a fonte mantém o texto e avisa da ADIN numa nota.
    resultado = ler_html(
        html(
            "Art. 29-C. Nas ações entre o FGTS e os titulares de contas vinculadas, não haverá "
            "condenação em honorários advocatícios. (Artigo acrescido pela Medida Provisória nº "
            "2.164-41, de 24/8/2001) (Artigo declarado inconstitucional, em controle concentrado, "
            "pelo Supremo Tribunal Federal, pela ADIN nº 2.736, publicada no DOU de 17/9/2010)",
        )
    )
    d = {d.id_local: d for d in resultado.dispositivos}

    assert d["art29-3_cpt"].situacao == "revogado"
    assert d["art29-3_cpt"].texto_vigente == ""
    # Notas que começam com "Artigo" ficam no artigo, não no caput.
    assert len(d["art29-3"].notas_alteracao) == 2


def test_expressao_declarada_inconstitucional_nao_tira_o_dispositivo_de_vigencia() -> None:
    resultado = ler_html(
        html(
            "Art. 5º O locador poderá reaver o imóvel. (Expressão “sem justa causa” declarada "
            "inconstitucional pelo Supremo Tribunal Federal, pela ADIN nº 1.000)",
        )
    )
    caput = {d.id_local: d for d in resultado.dispositivos}["art5_cpt"]

    assert caput.situacao == "vigente"
    assert caput.texto_vigente == "O locador poderá reaver o imóvel."


def test_paragrafo_de_medida_provisoria_nao_mantido_na_conversao_nao_vige() -> None:
    # Lei 8.213, art. 60, § 12.
    resultado = ler_html(
        html(
            "Art. 60. O auxílio por incapacidade temporária será devido ao segurado.",
            "§ 12. (Parágrafo acrescido pela Medida Provisória nº 767, de 6/1/2017, e não mantido "
            "na Lei nº 13.457, de 26/6/2017, na qual foi convertida a referida Medida Provisória)",
        )
    )

    assert {d.id_local: d for d in resultado.dispositivos}["art60_par12"].situacao == "revogado"


def test_nota_de_vigencia_sai_do_texto() -> None:
    # Lei 8.213, art. 77, § 2º, IV.
    resultado = ler_html(
        html(
            "Art. 77. A pensão por morte será rateada entre todos em parte iguais.",
            "§ 2º O direito à percepção da cota individual cessará:",
            "IV - pelo decurso do prazo de recebimento de pensão pelo cônjuge. (Inciso com "
            "redação dada pela Lei nº 13.135, de 17/6/2015) (Para vigência, vide art. 6º, I e II, "
            "da Lei 13.135, de 17/6/2015)",
        )
    )
    inciso = {d.id_local: d for d in resultado.dispositivos}["art77_par2_inc4"]

    assert inciso.texto_vigente == "pelo decurso do prazo de recebimento de pensão pelo cônjuge."
    assert (
        inciso.notas_alteracao[-1]
        == "Para vigência, vide art. 6º, I e II, da Lei 13.135, de 17/6/2015"
    )


def centralizado(texto: str) -> str:
    return f'<p style="text-align:center">{texto}</p>'


def test_nota_do_artigo_no_ultimo_paragrafo_tira_o_artigo_inteiro_de_vigencia() -> None:
    # A fonte põe as notas do artigo no fim do último parágrafo (ex.: FGTS, art. 29-D).
    resultado = ler_html(
        html(
            "Art. 29-C. Nas ações entre o FGTS e os titulares de contas vinculadas:",
            "§ 1º Primeiro parágrafo.",
            "§ 2º Segundo parágrafo. (Artigo acrescido pela Medida Provisória nº 2.164-41, de "
            "24/8/2001, e declarado inconstitucional pelo Supremo Tribunal Federal, pela ADIN nº "
            "2.736)",
        )
    )

    assert {d.id_local: d.situacao for d in resultado.dispositivos} == {
        "art29-3": "revogado",
        "art29-3_cpt": "revogado",
        "art29-3_par1": "revogado",
        "art29-3_par2": "revogado",
    }
    assert all(d.texto_vigente == "" for d in resultado.dispositivos)


def test_redacao_de_medida_provisoria_nao_mantida_deixa_o_texto_anterior_vigente() -> None:
    resultado = ler_html(
        html(
            "Art. 26. Independe de carência a concessão das prestações.",
            "§ 1º Texto anterior à medida provisória. (Parágrafo com redação dada pela Medida "
            "Provisória nº 871, de 18/1/2019, não mantida pela Lei nº 13.846, de 18/6/2019)",
        )
    )
    paragrafo = {d.id_local: d for d in resultado.dispositivos}["art26_par1"]

    assert paragrafo.situacao == "vigente"
    assert paragrafo.texto_vigente == "Texto anterior à medida provisória."


def test_marcador_ignorado_antes_do_fecho_nao_desliga_o_fecho() -> None:
    resultado = ler_html(
        html(
            "Art. 1º Esta Lei entra em vigor na data de sua publicação.",
            "Art. 2º (Vide Lei nº 15.999, de 1/12/2026)",
            "Brasília, 11 de maio de 1990; 169º da Independência e 102º da República.",
            "Art. 1º Artigo do anexo, depois da assinatura.",
        )
    )

    assert [d.id_local for d in resultado.dispositivos] == ["art1", "art1_cpt"]
    assert any("depois do fecho" in aviso for aviso in resultado.avisos)


def test_filhos_de_um_marcador_ignorado_tambem_ficam_de_fora() -> None:
    resultado = ler_html(
        html(
            "Art. 14. O Sistema Único de Saúde promoverá programas de assistência.",
            "§ 2º Parágrafo vigente.",
            "I - inciso do § 2º;",
            "§ 3º (Vide Lei nº 15.999, de 1/12/2026)",
            "I - inciso que a lei nova acrescenta ao § 3º;",
            "II - outro inciso dele.",
            "§ 4º Parágrafo vigente depois do marcador.",
        )
    )
    ids = [d.id_local for d in resultado.dispositivos]

    assert ids == ["art14", "art14_cpt", "art14_par2", "art14_par2_inc1", "art14_par4"]
    assert not any("_dup" in id_local for id_local in ids)


def test_titulo_colado_no_nome_do_capitulo_que_abre_outro_titulo() -> None:
    # Lei dos Juizados Especiais: "CAPÍTULO III / DOS JUIZADOS ESPECIAIS CRIMINAIS /
    # DISPOSIÇÕES GERAIS", sem linha em branco entre os três.
    resultado = ler_html(
        "<html><body>"
        + centralizado("CAPÍTULO III")
        + centralizado("DOS JUIZADOS ESPECIAIS CRIMINAIS")
        + centralizado("DISPOSIÇÕES GERAIS")
        + "<p>Art. 60. O Juizado Especial Criminal tem competência para a conciliação.</p>"
        + "</body></html>"
    )
    caput = {d.id_local: d for d in resultado.dispositivos}["art60_cpt"]

    assert caput.contexto == "CAPÍTULO III - DOS JUIZADOS ESPECIAIS CRIMINAIS › DISPOSIÇÕES GERAIS"


def test_rubrica_em_letras_normais_vale_so_para_o_artigo_seguinte() -> None:
    # O nome do crime acima de um artigo penal não é contexto dos artigos seguintes; um título em
    # caixa alta, como "DISPOSIÇÕES FINAIS", continua valendo.
    resultado = ler_html(
        "<html><body>"
        + centralizado("Seção IV")
        + centralizado("Dos Crimes")
        + "<p> </p>"
        + centralizado("Descumprimento de Medidas Protetivas de Urgência")
        + "<p>Art. 24-A. Descumprir decisão judicial que defere medidas protetivas.</p>"
        + "<p>Art. 24-B. Outro artigo da mesma seção.</p>"
        + "<p> </p>"
        + "<p>DISPOSIÇÕES FINAIS</p>"
        + "<p>Art. 25. Primeiro artigo das disposições finais.</p>"
        + "<p>Art. 26. Segundo artigo das disposições finais.</p>"
        + "</body></html>"
    )
    contexto = {d.id_local: d.contexto for d in resultado.dispositivos}

    assert contexto["art24-1_cpt"] == (
        "Seção IV - Dos Crimes › Descumprimento de Medidas Protetivas de Urgência"
    )
    assert contexto["art24-2_cpt"] == "Seção IV - Dos Crimes"
    assert contexto["art25_cpt"] == "Seção IV - Dos Crimes › DISPOSIÇÕES FINAIS"
    assert contexto["art26_cpt"] == "Seção IV - Dos Crimes › DISPOSIÇÕES FINAIS"


def test_fecho_numa_tabela_encerra_o_articulado() -> None:
    resultado = ler_html(
        "<html><body>"
        "<p>Art. 1º Esta Lei entra em vigor na data de sua publicação.</p>"
        "<table><tr><td><p>Brasília, 11 de maio de 1990; 169º da Independência.</p></td></tr>"
        "</table>"
        "<p>Art. 1º Artigo do anexo.</p>"
        "</body></html>"
    )

    assert [d.id_local for d in resultado.dispositivos] == ["art1", "art1_cpt"]


def test_tabela_aninhada_nao_repete_as_linhas() -> None:
    resultado = ler_html(
        "<html><body>"
        "<p>Art. 142. A carência obedecerá à seguinte tabela:</p>"
        "<table><tr><td><table><tr><td><p>1991</p></td><td><p>60 meses</p></td></tr></table>"
        "</td></tr>"
        "</table>"
        "</body></html>"
    )
    caput = {d.id_local: d for d in resultado.dispositivos}["art142_cpt"]

    assert caput.texto_vigente.count("1991 | 60 meses") == 1


def test_parentese_sem_fechar_sem_citar_norma_fica_no_texto() -> None:
    resultado = ler_html(
        html("Art. 5º O infrator fica sujeito às sanções desta Lei (pena de multa com redação")
    )
    caput = {d.id_local: d for d in resultado.dispositivos}["art5_cpt"]

    assert caput.texto_vigente.endswith("(pena de multa com redação")
    assert caput.notas_alteracao == []


# --- CLT e Código de Trânsito (#59) ---


def test_clt_le_o_anexo_e_deixa_de_fora_o_articulado_do_decreto_lei() -> None:
    # Decreto-Lei 5.452: "Art. 1º Fica aprovada a Consolidação..." e "Art. 2º ... entrará em
    # vigor", a assinatura, e só então a CLT, com outro art. 1º.
    d, avisos = ler("clt_anexo", "anexo")

    assert d["art1_cpt"].texto_vigente.startswith("Esta Consolidação estatui as normas")
    assert d["art2_cpt"].texto_vigente.startswith("Considera-se empregador")
    assert d["art1_cpt"].contexto == "TÍTULO I - INTRODUÇÃO"
    assert not any("_dup" in id_local for id_local in d)
    assert avisos == ["articulado da própria Norma (2 artigos) ignorado: lido o anexo"]


def test_sem_anexo_depois_do_fecho_a_norma_marcada_anexo_e_erro() -> None:
    with pytest.raises(AnexoAusente):
        ler_html(
            html(
                "Art. 1º Esta Lei entra em vigor na data de sua publicação.",
                "Brasília, 11 de maio de 1990; 169º da Independência e 102º da República.",
            ),
            "anexo",
        )


def test_intervalo_de_artigos_revogados_vira_um_artigo_por_numero() -> None:
    # CLT: "Arts. 22 a 24. (Revogados pelo Decreto-Lei nº 926, de 10/10/1969)". Antes, a linha
    # ia para o texto do art. 21.
    d, avisos = ler("clt_intervalo")

    for numero in (22, 23, 24):
        assert d[f"art{numero}"].rotulo == f"Art. {numero}."
        assert d[f"art{numero}"].situacao == "revogado"
        assert d[f"art{numero}_cpt"].notas_alteracao == [
            "Revogados pelo Decreto-Lei nº 926, de 10/10/1969"
        ]
    assert d["art21_cpt"].texto_vigente == ""
    assert avisos == []


def test_nome_da_secao_continua_numa_linha_sem_destaque() -> None:
    # CLT, Seção IV do Capítulo IV do Título III: o nome ocupa duas linhas em letras normais, sem
    # centralização ("Dos Deveres ... dos Empregadores." + "Da Aprendizagem"). Antes, "Da
    # Aprendizagem" ia para o fim do art. 423.
    d, avisos = ler("clt_aprendizagem")

    assert d["art423_cpt"].texto_vigente.endswith("férias e saída.")
    assert d["art424_cpt"].contexto == (
        "Seção IV - Dos Deveres dos Responsáveis Legais de Menores e dos Empregadores. "
        "Da Aprendizagem"
    )
    assert avisos == []


def test_hifen_invisivel_antes_do_rotulo_nao_esconde_o_inciso() -> None:
    # CLT, art. 168, I: três U+00AD antes de "I - na admissão".
    d, avisos = ler("clt_168")

    assert d["art168_cpt_inc1"].texto_vigente == "na admissão;"
    assert d["art168_cpt_inc1"].notas_alteracao == [
        "Inciso acrescido pela Lei nº 7.855, de 24/10/1989"
    ]
    assert avisos == []


def test_clt_artigo_com_letra() -> None:
    d, avisos = ler("clt_477a")

    assert d["art477-1"].rotulo == "Art. 477-A."
    assert d["art477-1_cpt"].texto_vigente.startswith("As dispensas imotivadas individuais")
    assert d["art477-1"].notas_alteracao == [
        "Artigo acrescido pela Lei nº 13.467, de 13/7/2017, publicada no DOU de 14/7/2017, em "
        "vigor 120 dias após a publicação"
    ]
    assert avisos == []


def test_paragrafo_nao_recepcionado_pela_constituicao_nao_vige() -> None:
    # CLT, art. 636, § 1º: "declarado não recepcionado pela Constituição Federal de 1988 ... pela
    # ADPF nº 156". Como a inconstitucionalidade, tira o Dispositivo de vigência.
    d, avisos = ler("clt_636")

    assert d["art636_par1"].situacao == "revogado"
    assert d["art636_par1"].texto_vigente == ""
    assert "ADPF nº 156" in d["art636_par1"].notas_alteracao[0]
    assert d["art636_cpt"].situacao == "vigente"
    assert avisos == []


def test_letra_l_no_lugar_do_algarismo_1_no_paragrafo() -> None:
    # CLT, art. 682: a fonte escreve "§ lº" (letra l). Antes, o parágrafo ia para o texto do
    # inciso XIV.
    d, avisos = ler("clt_682")

    assert d["art682_par1"].rotulo == "§ 1º"
    assert d["art682_par1"].texto_vigente.startswith("Na falta ou impedimento do presidente")
    assert d["art682_cpt_inc14"].texto_vigente == (
        "assinar as folhas de pagamento dos vogais e servidores do Tribunal."
    )
    assert avisos == []


def test_nota_de_alteracao_longa_sai_inteira_do_texto() -> None:
    # CLT, art. 670: a nota "“Caput” do artigo atualizado em conformidade com as seguintes
    # leis: ..." tem mais de mil caracteres e cita uma lei por Região.
    d, avisos = ler("clt_670")

    caput = d["art670_cpt"]
    assert caput.texto_vigente.startswith("Os Tribunais Regionais compor-se-ão:")
    assert "atualizado em conformidade" not in caput.texto_vigente
    assert len(caput.notas_alteracao) == 1
    assert caput.notas_alteracao[0].startswith("“Caput” do artigo atualizado em conformidade")
    assert len(caput.notas_alteracao[0]) > 1000
    assert avisos == []


def test_frase_partida_em_dois_paragrafos_vira_uma_so() -> None:
    # CLT, art. 791-A: "...o máximo de 15% (quinze por" + "cento) sobre o valor...".
    d, avisos = ler("clt_791a")

    caput = d["art791-1_cpt"].texto_vigente
    assert "15% (quinze por cento) sobre o valor que resultar" in caput
    assert "\n" not in caput
    assert avisos == []


def test_itens_com_hifen_penduram_na_alinea() -> None:
    # Código de Trânsito, art. 96: "a) de passageiros:" seguido de "1 - bicicleta:", "2 -
    # ciclomotor;"... Antes, cada item ia para o texto da alínea, com aviso.
    d, avisos = ler("ctb_096")

    assert d["art96_cpt_inc2_ali1"].texto_vigente == "de passageiros:"
    assert d["art96_cpt_inc2_ali1_ite1"].rotulo == "1 -"
    assert d["art96_cpt_inc2_ali1_ite1"].texto_vigente == "bicicleta:"
    assert d["art96_cpt_inc2_ali1_ite12"].texto_vigente == "charrete;"
    assert d["art96_cpt_inc2_ali2_ite9"].texto_vigente == "carro-de-mão;"
    assert d["art96_cpt_inc1_ali2"].situacao == "revogado"
    assert avisos == []


def test_infracao_penalidade_e_medida_administrativa_continuam_o_dispositivo() -> None:
    # Código de Trânsito, art. 162: cada inciso é uma infração, com a gravidade, a penalidade e
    # a medida administrativa em linhas sem rótulo.
    d, avisos = ler("ctb_162")

    inciso = d["art162_cpt_inc1"].texto_vigente
    assert inciso.startswith("sem possuir Carteira Nacional de Habilitação")
    assert "\nInfração - gravíssima;" in inciso
    assert "\nPenalidade - multa (três vezes);" in inciso
    assert "\nMedida administrativa - retenção do veículo" in inciso
    assert avisos == []


def test_nota_sobre_a_infracao_sai_do_texto() -> None:
    # Código de Trânsito: "Infração - gravíssima; (Infração com redação dada pela Lei nº 13.855,
    # de 8/7/2019)" e "(Graduação da infração acrescida pela Lei nº 11.334...)".
    resultado = ler_html(
        html(
            "Art. 218. Transitar em velocidade superior à máxima permitida:",
            "III - quando a velocidade for superior à máxima em mais de 50%:",
            "Infração - gravíssima; (Infração com redação dada pela Lei nº 13.855, de 8/7/2019)",
            "Penalidade - multa (três vezes);"
            " (Graduação da infração acrescida pela Lei nº 11.334, de 25/7/2006)",
        )
    )
    inciso = {d.id_local: d for d in resultado.dispositivos}["art218_cpt_inc3"]

    assert inciso.texto_vigente.endswith(
        "\nInfração - gravíssima;\nPenalidade - multa (três vezes);"
    )
    assert inciso.notas_alteracao == [
        "Infração com redação dada pela Lei nº 13.855, de 8/7/2019",
        "Graduação da infração acrescida pela Lei nº 11.334, de 25/7/2006",
    ]
    assert resultado.avisos == []


def test_inciso_vetado_em_lei_posterior() -> None:
    # Código de Trânsito, art. 148-A, § 5º, I: "(VETADO na Lei nº 14.599, de 19/6/2023); e".
    d, avisos = ler("ctb_148a")

    inciso = d["art148-1_par5_inc1"]
    assert inciso.situacao == "vetado"
    assert inciso.texto_vigente == ""
    assert inciso.notas_alteracao == ["VETADO na Lei nº 14.599, de 19/6/2023"]
    # "vetado pelo Presidente da República, mantido pelo Congresso Nacional": o veto caiu e o
    # parágrafo vige.
    assert d["art148-1_par10"].situacao == "vigente"
    assert avisos == []


def test_dispositivo_vigente_sem_texto_na_fonte_gera_aviso() -> None:
    # Código de Trânsito, art. 159, § 11: a fonte só traz a nota; o Planalto traz o texto.
    d, avisos = ler("ctb_159")

    assert d["art159_par11"].texto_vigente == ""
    assert avisos == ["§ 11. (art159_par11) vigente e sem texto na fonte"]


def test_ctb_inciso_revogado() -> None:
    # Código de Trânsito, art. 40, IV: "(Revogado pela Lei nº ...)", sem texto.
    d, avisos = ler("ctb_040")

    inciso = d["art40_cpt_inc4"]
    assert inciso.situacao == "revogado"
    assert inciso.texto_vigente == ""
    assert inciso.notas_alteracao and inciso.notas_alteracao[0].startswith("Revogado")
    assert d["art40_cpt_inc3"].situacao == "vigente"
    assert avisos == []


@pytest.mark.parametrize(
    ("recorte", "id_local", "fim_do_texto", "nota"),
    [
        (
            "prev_caput",
            "art57_par7",
            "sujeito às condições especiais referidas no caput.",
            "Parágrafo acrescido pela Lei nº 9.732, de 11/12/1998",
        ),
        (
            "prev_caput",
            "art67_par1u",
            "apenas a certidão de nascimento referida no caput.",
            "Parágrafo único acrescido pela Lei Complementar nº 150, de 1/6/2015",
        ),
        (
            "prev_caput",
            "art128_par2",
            "complementar ou suplementar do valor pago na forma do caput.",
            "Parágrafo acrescido pela Lei nº 10.099, de 19/12/2000",
        ),
        (
            "ctb_caput",
            "art253-1_par1",
            "aos organizadores da conduta prevista no caput.",
            "Parágrafo acrescido pela Medida Provisória nº 699, de 10/11/2015, com redação dada "
            "pela Lei nº 13.281, de 4/5/2016",
        ),
        (
            "ctb_caput",
            "art306_par4",
            "INMETRO - para se determinar o previsto no caput.",
            "Parágrafo acrescido pela Lei nº 13.840, de 5/6/2019",
        ),
        (
            "eca_caput",
            "art260_par5",
            "a dedução de que trata o inciso I do caput:",
            "Parágrafo com redação dada pela Lei nº 12.594, de 18/1/2012, publicada no DOU de "
            "19/1/2012, em vigor 90 dias após a publicação",
        ),
    ],
    ids=["prev-57-p7", "prev-67-pu", "prev-128-p2", "ctb-253A-p1", "ctb-306-p4", "eca-260-p5"],
)
def test_caput_em_italico_logo_antes_da_nota_fica_no_texto(
    recorte: str, id_local: str, fim_do_texto: str, nota: str
) -> None:
    # Os 6 Dispositivos da #90: "...referidas no <i>caput</i>. <a><i>(Parágrafo acrescido...)
    # </i></a>". O itálico de "caput" encosta no da nota, separado só pelo ponto. A região marcada
    # "caput. (Parágrafo acrescido...)" começa com "caput" e cita "acrescido", e passava por uma
    # nota só sem parênteses, cortando o Texto vigente.
    d, avisos = ler(recorte)

    assert d[id_local].texto_vigente.endswith(fim_do_texto)
    assert d[id_local].notas_alteracao == [nota]
    assert avisos == []


def test_expressao_latina_em_italico_logo_antes_da_nota_fica_no_texto() -> None:
    # CLT, art. 878-A: "...na execução <i>ex officio</i>. <a><i>(Artigo acrescido...)</i></a>". É a
    # mesma forma do "caput", mas "ex" não abre nota, e o recorte já saía certo antes da #90.
    d, avisos = ler("clt_ex_officio")

    assert d["art878-1_cpt"].texto_vigente.endswith("encontradas na execução ex officio.")
    assert d["art878-1"].notas_alteracao == ["Artigo acrescido pela Lei nº 10.035, de 25/10/2000"]
    assert avisos == []


def test_nota_partida_em_dois_links_continua_uma_nota_so() -> None:
    # Lei de Benefícios, art. 43, § 4º: "(Parágrafo acrescido pela Medida Provisória nº 767, de
    # 6/1/2017," e "convertida na Lei nº 13.457, de 26/6/2017)" são dois links, com um espaço sem
    # itálico entre eles. A região marcada é julgada inteira, e a nota não se parte em duas.
    d, avisos = ler("prev_nota_partida")

    paragrafo = d["art43_par4"]
    assert paragrafo.texto_vigente.endswith("observado o disposto no art. 101 desta Lei.")
    assert paragrafo.notas_alteracao == [
        "Parágrafo acrescido pela Medida Provisória nº 767, de 6/1/2017, convertida na Lei nº "
        "13.457, de 26/6/2017"
    ]
    assert avisos == []


def _italico(texto: str) -> str:
    return f'<span style="font-style:italic">{texto}</span>'


def test_caput_e_ponto_no_mesmo_italico_da_nota_ficam_no_texto() -> None:
    # Variante sem recorte real: o ponto também em itálico, colado no link da nota. Não há
    # pedaço sem marcação entre "caput" e a nota, e a região marcada ainda é "caput. (...)".
    resultado = ler_html(
        "<html><body><p>Art. 57. A aposentadoria especial será devida.</p>"
        "<p>§ 7º O acréscimo incide sobre a remuneração do segurado referida no "
        + _italico("caput. ")
        + "<a href='#'>"
        + _italico("(Parágrafo acrescido pela Lei nº 9.732, de 11/12/1998)")
        + "</a></p></body></html>"
    )
    [paragrafo] = [d for d in resultado.dispositivos if d.id_local == "art57_par7"]

    assert paragrafo.texto_vigente.endswith("referida no caput.")
    assert paragrafo.notas_alteracao == ["Parágrafo acrescido pela Lei nº 9.732, de 11/12/1998"]


def test_nota_partida_com_o_primeiro_link_sem_palavra_de_nota_continua_uma_nota_so() -> None:
    # Variante sem recorte real: "(“Caput” do artigo com" não cita "redação" nem "acrescido";
    # quem cita é o segundo link. A região é julgada inteira e vira uma nota só.
    resultado = ler_html(
        "<html><body><p>Art. 58. A relação dos agentes nocivos será definida pelo Poder Executivo. "
        + "<a href='#'>"
        + _italico("(“Caput” do artigo com")
        + "</a><span> </span><a href='#'>"
        + _italico("redação dada pela Lei nº 9.528, de 10/12/1997)")
        + "</a></p></body></html>"
    )
    [caput] = [d for d in resultado.dispositivos if d.id_local == "art58_cpt"]

    assert caput.texto_vigente.endswith("definida pelo Poder Executivo.")
    assert caput.notas_alteracao == [
        "“Caput” do artigo com redação dada pela Lei nº 9.528, de 10/12/1997"
    ]
