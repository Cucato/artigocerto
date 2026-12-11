"""Costura B: `ingerir --sem-rede` lê respostas brutas reais (recortes) e gera o snapshot."""

import hashlib
import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from artigocerto.__main__ import app
from artigocerto.normas.metadados import VersaoDoTextoAusente, url_do_texto
from tests.apoio import FIXTURES, MANIFESTO, ingerir_sem_rede, ler, preparar_dados


@pytest.fixture(scope="module")
def dados(tmp_path_factory: pytest.TempPathFactory) -> Path:
    dados = preparar_dados(tmp_path_factory.mktemp("dados"))
    ingerir_sem_rede(dados)
    return dados


def test_snapshot_traz_os_metadados_da_norma(dados: Path) -> None:
    norma, _ = ler(dados, "cdc")

    assert norma == {
        "urn": "urn:lex:br:federal:lei:1990-09-11;8078",
        "slug": "cdc",
        "tipo": "lei",
        "nome_oficial": "Lei nº 8.078, de 11 de setembro de 1990",
        "apelido": "CDC",
        "ementa": "Dispõe sobre a proteção do consumidor e dá outras providências.",
        "data_assinatura": "1990-09-11",
        "estruturada": False,
        "planalto_url": "https://www.planalto.gov.br/ccivil_03/leis/l8078.htm",
        "consultada_em": "2026-12-03",
        "hash_resposta_bruta": hashlib.sha256(
            (FIXTURES / "cdc" / "norma.json").read_bytes()
            + (FIXTURES / "cdc" / "texto-vigente.html").read_bytes()
        ).hexdigest(),
    }


def test_art_49_com_paragrafo_unico_e_contexto(dados: Path) -> None:
    _, d = ler(dados, "cdc")

    assert d["art49"]["tipo"] == "artigo"
    assert d["art49"]["rotulo"] == "Art. 49."
    assert d["art49_cpt"]["pai"] == "art49"
    assert d["art49_cpt"]["texto_vigente"].startswith("O consumidor pode desistir do contrato")
    assert d["art49_par1u"]["rotulo"] == "Parágrafo único."
    assert d["art49_par1u"]["texto_vigente"].startswith("Se o consumidor exercitar o direito")
    assert d["art49_par1u"]["artigo"] == "art49"
    assert d["art49_par1u"]["contexto"] == (
        "TÍTULO I - DOS DIREITOS DO CONSUMIDOR › CAPÍTULO VI - DA PROTEÇÃO CONTRATUAL"
        " › Seção I - Disposições Gerais"
    )


def test_inciso_acrescido_tem_nota_separada_do_texto(dados: Path) -> None:
    _, d = ler(dados, "cdc")
    inciso = d["art4_cpt_inc9"]

    assert inciso["rotulo"] == "IX -"
    assert inciso["situacao"] == "vigente"
    assert inciso["texto_vigente"] == (
        "fomento de ações direcionadas à educação financeira e ambiental dos consumidores;"
    )
    assert inciso["notas_alteracao"] == ["Inciso acrescido pela Lei nº 14.181, de 1º/7/2021"]


def test_alinea_pendura_no_inciso_e_inciso_no_caput(dados: Path) -> None:
    _, d = ler(dados, "cdc")

    assert d["art4_cpt_inc2"]["pai"] == "art4_cpt"
    assert d["art4_cpt_inc2_ali1"]["rotulo"] == "a)"
    assert d["art4_cpt_inc2_ali1"]["pai"] == "art4_cpt_inc2"


def test_dispositivos_vetados(dados: Path) -> None:
    _, d = ler(dados, "cdc")

    assert d["art5_par1"]["situacao"] == "vetado"
    assert d["art5_par1"]["texto_vigente"] == ""
    assert d["art5_par1"]["notas_alteracao"] == ["VETADO"]
    assert d["art6_cpt_inc9"]["situacao"] == "vetado"
    assert d["art108"]["situacao"] == "vetado"
    assert d["art6"]["situacao"] == "vigente"


def test_veto_seguido_de_pontuacao_vira_nota(dados: Path) -> None:
    _, d = ler(dados, "cdc")

    for id_local in ("art54-3_cpt_inc1", "art54-3_par1u"):
        assert d[id_local]["situacao"] == "vetado"
        assert d[id_local]["texto_vigente"] == ""
        assert d[id_local]["notas_alteracao"] == ["VETADO na Lei nº 14.181, de 1º/7/2021"]


def test_nota_em_italico_sem_parenteses_e_reconhecida_pela_marcacao(dados: Path) -> None:
    _, d = ler(dados, "cdc")
    inciso = d["art39_cpt_inc11"]

    assert inciso["texto_vigente"] == ""
    assert inciso["situacao"] == "revogado"
    assert inciso["notas_alteracao"][0].startswith(
        "Dispositivo acrescido pela Medida Provisória nº 1.890-67"
    )
    assert "transformado em inciso XIII" in inciso["notas_alteracao"][0]


def test_italico_no_meio_do_texto_nao_vira_nota(dados: Path) -> None:
    _, d = ler(dados, "cdc")

    assert "constituir o caput , com a seguinte redação:" in d["art115_cpt"]["texto_vigente"]


def test_nota_no_texto_citado_entre_aspas_e_separada(dados: Path) -> None:
    _, d = ler(dados, "cdc")

    assert "Retificado" not in d["art115_cpt"]["texto_vigente"]
    assert d["art115_cpt"]["notas_alteracao"] == ["Retificado no DOU de 10/1/2007"]


def test_texto_de_outra_lei_entre_aspas_nao_vira_dispositivo(dados: Path) -> None:
    _, d = ler(dados, "cdc")

    assert "art15" not in d
    assert "art113_par4" not in d
    assert '"Art. 15. Decorridos sessenta dias' in d["art114_cpt"]["texto_vigente"]


def test_articulado_termina_antes_das_assinaturas(dados: Path) -> None:
    _, d = ler(dados, "cdc")

    assert d["art119_cpt"]["texto_vigente"] == "Revogam-se as disposições em contrário."


def test_nota_de_artigo_acrescido_fica_no_artigo(dados: Path) -> None:
    _, d = ler(dados, "cdc")

    assert d["art104-1"]["notas_alteracao"] == ["Artigo acrescido pela Lei nº 14.181, de 1º/7/2021"]
    assert d["art104-1_par5"]["notas_alteracao"] == []
    assert not any(nota.startswith("Capítulo") for x in d.values() for nota in x["notas_alteracao"])


def test_incisos_revogados_ficam_com_situacao_revogado(dados: Path) -> None:
    _, d = ler(dados, "clt")

    assert d["art11_cpt_inc1"]["situacao"] == "revogado"
    assert d["art11_cpt_inc1"]["texto_vigente"] == ""
    assert "revogado pela Lei nº 13.467" in d["art11_cpt_inc1"]["notas_alteracao"][0]
    assert d["art11_par1"]["situacao"] == "vigente"


def test_sem_rede_e_sem_resposta_bruta_falha_com_mensagem_clara(tmp_path: Path) -> None:
    (tmp_path / "normas.yaml").write_text(MANIFESTO, encoding="utf-8")

    resultado = CliRunner().invoke(app, ["ingerir", "--sem-rede", "--dados", str(tmp_path)])

    assert resultado.exit_code == 1
    assert "erro: cdc: rode a ingestão com rede primeiro" in resultado.output


def test_decreto_com_texto_original(dados: Path) -> None:
    norma, d = ler(dados, "comercio-eletronico")

    assert norma["tipo"] == "decreto"
    assert norma["nome_oficial"] == "Decreto nº 7.962, de 15 de março de 2013"
    assert [x for x in d if d[x]["tipo"] == "artigo"] == [f"art{n}" for n in range(1, 10)]
    assert d["art1"]["rotulo"] == "Art. 1°"
    assert d["art1_cpt"]["texto_vigente"].startswith("Este Decreto regulamenta a Lei n° 8.078")
    assert d["art1_cpt_inc1"]["texto_vigente"] == (
        "informações claras a respeito do produto, serviço e do fornecedor;"
    )
    assert d["art9_cpt"]["texto_vigente"] == (
        "Este Decreto entra em vigor sessenta dias após a data de sua publicação."
    )


def test_decreto_com_encoding_objeto_e_texto_original(dados: Path) -> None:
    # Decreto 13.135/2026 (SAC): a única versão na fonte vem como objeto em `encoding`, não como
    # lista de um elemento.
    norma, d = ler(dados, "sac")

    assert norma["tipo"] == "decreto"
    assert norma["nome_oficial"] == "Decreto nº 13.135, de 09 de outubro de 2026"
    assert [x for x in d if d[x]["tipo"] == "artigo"] == ["art1", "art2", "art3"]
    assert d["art1_cpt"]["texto_vigente"].startswith("Este Decreto regulamenta a Lei nº 8.078")


def test_norma_sem_idioma_informado_e_nota_de_alteracao(dados: Path) -> None:
    # Lei 8.009/1990: a fonte não traz `inLanguage` na versão vigente.
    norma, d = ler(dados, "bem-de-familia")

    assert norma["nome_oficial"].startswith("Lei nº 8.009")
    assert d["art3_cpt_inc7"]["texto_vigente"] == (
        "por obrigação decorrente de fiança concedida em contrato de locação."
    )
    assert d["art3_cpt_inc7"]["notas_alteracao"] == [
        "Inciso acrescido pela Lei nº 8.245 de 18/10/1991"
    ]
    assert d["art3_cpt_inc1"]["situacao"] == "revogado"


def test_inquilinato_alineas_itens_e_bom(dados: Path) -> None:
    norma, d = ler(dados, "inquilinato")

    assert norma["tipo"] == "lei"
    assert d["art1"]["rotulo"] == "Art. 1º"
    assert d["art1_par1u_ali1"]["texto_vigente"] == "as locações:"
    assert d["art1_par1u_ali1_ite3"]["rotulo"] == "3."
    assert d["art1_par1u_ali1_ite3"]["pai"] == "art1_par1u_ali1"
    assert d["art1_par1u"]["contexto"].startswith("TÍTULO I - DA LOCAÇÃO › CAPÍTULO I")


def test_inquilinato_notas_da_lei_12744(dados: Path) -> None:
    _, d = ler(dados, "inquilinato")

    assert d["art4_cpt"]["notas_alteracao"] == [
        '"Caput" do artigo com redação dada pela Lei nº 12.744, de 19/12/2012'
    ]
    assert d["art54-1"]["notas_alteracao"] == ["Artigo acrescido pela Lei nº 12.744, de 19/12/2012"]
    assert d["art54-1_par3"]["situacao"] == "vetado"
    assert d["art54-1_par3"]["texto_vigente"] == ""


def test_lgpd_estruturada_le_a_arvore_com_ids_lexml(dados: Path) -> None:
    norma, d = ler(dados, "lgpd")

    assert norma["estruturada"] is True
    assert d["art1"]["rotulo"] == "Art. 1º"
    assert d["art1_cpt"]["texto_vigente"].startswith("Esta Lei dispõe sobre o tratamento")
    assert d["art1_par1u"]["id_original"] == "art1_par1u,lei-13853-2019-07-08"
    assert d["art1_par1u"]["notas_alteracao"] == ["Incluído pela Lei nº 13.853 de 08/07/2019"]
    assert d["art4_cpt_inc2_ali2"]["pai"] == "art4_cpt_inc2"
    assert d["art4_cpt_inc2_ali2"]["contexto"].startswith("CAPÍTULO I - DISPOSIÇÕES PRELIMINARES")


def test_lgpd_marcacao_lexml_sai_do_texto(dados: Path) -> None:
    _, d = ler(dados, "lgpd")

    assert not any("<" in x["texto_vigente"] for x in d.values())


def test_lgpd_duplicado_de_mp_suprimida_fica_com_a_versao_vigente(dados: Path) -> None:
    _, d = ler(dados, "lgpd")

    assert d["art55-1"]["rotulo"] == "Art. 55-A."
    assert d["art55-1"]["situacao"] == "vigente"
    assert d["art55-1"]["id_original"] == "art55-1,lei-13853-2019-07-08"
    assert d["art55-1_cpt"]["texto_vigente"].startswith("Fica criada a Agência Nacional")
    assert d["art11_par4_inc1"]["situacao"] == "vigente"


def test_lgpd_versoes_viram_situacao_e_notas(dados: Path) -> None:
    _, d = ler(dados, "lgpd")

    assert d["art20_par3"]["situacao"] == "vetado"
    assert d["art20_par3"]["texto_vigente"] == ""
    assert d["art52_cpt_inc10"]["situacao"] == "vigente"
    assert d["art52_cpt_inc10"]["notas_alteracao"][-1].startswith("Veto rejeitado:")
    assert d["art4_cpt_inc2_ali2"]["notas_alteracao"][1] == (
        "Redação restabelecida pela Lei nº 13.853 de 08/07/2019"
    )
    assert "Reincluído pela Lei nº 13.853 de 08/07/2019" in d["art4_par4"]["notas_alteracao"]


def test_lgpd_ementa_e_texto_de_outra_lei_ficam_de_fora(dados: Path) -> None:
    _, d = ler(dados, "lgpd")

    assert "ementa" not in d
    assert not any("_alt" in id_local or "!" in id_local for id_local in d)
    assert d["art60_cpt"]["texto_vigente"].startswith("A Lei nº 12.965, de 23 de abril de 2014")


def test_lgpd_inciso_restaurado_por_veto_rejeitado_tem_id_canonico(dados: Path) -> None:
    _, d = ler(dados, "lgpd")

    inciso = d["art52_par6_inc1"]
    assert inciso["pai"] == "art52_par6"
    assert inciso["artigo"] == "art52"
    assert inciso["id_original"].endswith("art2_cpt_alt1_art52_par6_inc1")


def test_lgpd_empate_entre_copias_nao_vigentes_fica_com_a_mais_recente(dados: Path) -> None:
    _, d = ler(dados, "lgpd")

    # 55-B: a cópia da MP 869 (suprimida) e a da Lei 13.853 (revogada pela Lei 14.460).
    assert d["art55-2"]["id_original"] == "art55-2,lei-13853-2019-07-08"
    assert d["art55-2"]["notas_alteracao"][-1] == "Revogado pela Lei nº 14.460 de 25/10/2022"


def test_lgpd_empate_entre_copias_vigentes_fica_com_a_lei_de_conversao(dados: Path) -> None:
    _, d = ler(dados, "lgpd")

    # 55-C, V-B: inserido pela MP 1.317/2025 e de novo pela Lei 15.352/2026, que a converteu.
    assert d["art55-3_cpt_inc5-2"]["id_original"] == "art55-3_cpt_inc5-2,lei-15352-2026-02-25"
    assert d["art55-3_cpt_inc5-2"]["notas_alteracao"] == [
        "Incluído pela Lei nº 15.352 de 25/02/2026"
    ]


def test_lgpd_ordem_de_leitura_segue_a_copia_escolhida(dados: Path) -> None:
    linhas = (dados / "snapshot" / "lgpd.dispositivos.jsonl").read_text("utf-8").splitlines()
    ordem = [json.loads(linha)["id_local"] for linha in linhas]
    posicao = {id_local: i for i, id_local in enumerate(ordem)}
    pais = {json.loads(linha)["id_local"]: json.loads(linha)["pai"] for linha in linhas}

    incisos_55c = [i for i in ordem if pais[i] == "art55-3_cpt"]
    assert incisos_55c[-4:] == [
        "art55-3_cpt_inc5",
        "art55-3_cpt_inc5-1",
        "art55-3_cpt_inc5-2",
        "art55-3_cpt_inc6",
    ]
    # O parágrafo único que só existiu na MP vem depois dos parágrafos vigentes.
    assert [i for i in ordem if pais[i] == "art55-7"][-1] == "art55-7_par1u"
    assert all(pai is None or posicao[pai] < posicao[i] for i, pai in pais.items())


def test_lgpd_notas_trazem_o_historico_ate_a_versao_vigente(dados: Path) -> None:
    _, d = ler(dados, "lgpd")

    assert d["art55-1_cpt"]["notas_alteracao"][0] == "Incluído pela Lei nº 13.853 de 08/07/2019"
    assert (
        d["art55-1_cpt"]["notas_alteracao"][-1] == "Redação dada pela Lei nº 15.352 de 25/02/2026"
    )


def test_encoding_ausente_ou_nulo_e_erro_do_dominio() -> None:
    for encoding in (None, "texto"):
        dados = {
            "legislationIdentifier": "urn:lex:br:federal:lei:2000-01-01;1",
            "encoding": encoding,
        }
        with pytest.raises(VersaoDoTextoAusente):
            url_do_texto(dados)
