"""Correções de fonte (ADR 0003, docs/conceitos/correcoes-de-fonte.md).

Três partes: a aplicação sobre Dispositivos montados à mão, um caso por Correção real contra o
snapshot versionado, e a carga no banco com o recorte do Código Civil.
"""

from dataclasses import replace
from datetime import date
from pathlib import Path
from typing import Any

import psycopg
import pytest

from artigocerto.busca.indexacao import indexar
from artigocerto.normas.carga import carregar_acervo
from artigocerto.normas.correcoes import (
    Correcao,
    CorrecaoInvalida,
    aplicar_correcoes,
    ja_na_fonte,
    ler_correcoes,
)
from artigocerto.normas.modelos import Dispositivo, Situacao, TipoDispositivo
from artigocerto.normas.snapshot import ler_snapshot
from tests.apoio import (
    VetorizadorFalso,
    carregar,
    ingerir_sem_rede,
    preparar_dados,
    um_trecho_por_artigo,
)

DADOS = Path(__file__).resolve().parents[2] / "dados"

ARTIGO = TipoDispositivo.ARTIGO
CAPUT = TipoDispositivo.CAPUT
INCISO = TipoDispositivo.INCISO
ALINEA = TipoDispositivo.ALINEA
PARAGRAFO = TipoDispositivo.PARAGRAFO
VIGENTE = Situacao.VIGENTE
REVOGADO = Situacao.REVOGADO
VETADO = Situacao.VETADO


def norma_de_teste() -> list[Dispositivo]:
    """Arts. 10 a 12, o 11 com incisos e alíneas, como o snapshot os traz (pai antes dos filhos)."""
    linhas: list[tuple[str, TipoDispositivo, str, str, str | None]] = [
        ("art10", ARTIGO, "Art. 10.", "", None),
        ("art10_cpt", CAPUT, "caput", "Texto do 10.", "art10"),
        ("art11", ARTIGO, "Art. 11.", "", None),
        ("art11_cpt", CAPUT, "caput", "São deveres:", "art11"),
        ("art11_cpt_inc1", INCISO, "I -", "o primeiro;", "art11_cpt"),
        ("art11_cpt_inc2", INCISO, "II -", "o segundo; e", "art11_cpt"),
        # Dois incisos "II" na fonte, como no ECA, art. 260-E.
        ("art11_cpt_inc2_dup2", INCISO, "II -", "o terceiro:", "art11_cpt"),
        ("art11_cpt_inc2_dup2_ali1", ALINEA, "a)", "primeira alínea;", "art11_cpt_inc2_dup2"),
        ("art11_cpt_inc2_dup2_ali2", ALINEA, "b)", "segunda alínea.", "art11_cpt_inc2_dup2"),
        ("art11_par1u", PARAGRAFO, "Parágrafo único.", "Pena - detenção.", "art11"),
        ("art12", ARTIGO, "Art. 12.", "", None),
        ("art12_cpt", CAPUT, "caput", "Texto do 12.", "art12"),
    ]
    dispositivos = []
    for ordem, (id_local, tipo, rotulo, texto, pai) in enumerate(linhas, start=1):
        artigo = id_local.split("_")[0]
        dispositivos.append(
            Dispositivo(
                id_local=id_local,
                tipo=tipo,
                rotulo=rotulo,
                texto_vigente=texto,
                situacao=VIGENTE,
                ordem=ordem,
                contexto=f"contexto do {artigo}",
                pai=pai,
                artigo=artigo,
                notas_alteracao=["nota da fonte"] if id_local == "art11_par1u" else [],
            )
        )
    return dispositivos


def correcao(dispositivo: str, **campos: Any) -> Correcao:
    return Correcao(
        norma="teste",
        dispositivo=dispositivo,
        causa="Lei nº 1, de 1º de janeiro de 2026",
        nota="Nota da Correção",
        referencia="https://www.planalto.gov.br/",
        conferida_em=date(2026, 12, 11),
        **campos,
    )


def por_id(dispositivos: list[Dispositivo]) -> dict[str, Dispositivo]:
    return {d.id_local: d for d in dispositivos}


# Aplicação


def test_texto_corrigido_troca_o_texto_e_mantem_as_notas_da_fonte() -> None:
    fonte = norma_de_teste()

    resultado = aplicar_correcoes(fonte, [correcao("art11_par1u", texto="Pena - reclusão.")])

    corrigido = por_id(resultado.dispositivos)["art11_par1u"]
    assert corrigido.texto_vigente == "Pena - reclusão."
    assert corrigido.notas_alteracao == ["nota da fonte"]
    assert resultado.referencias == {"art11_par1u": "teste:art11_par1u"}
    assert por_id(fonte)["art11_par1u"].texto_vigente == "Pena - detenção."


def test_texto_corrigido_deixa_vigente_o_que_a_fonte_dava_como_revogado() -> None:
    fonte = norma_de_teste()
    por_id(fonte)["art11_cpt_inc1"].situacao = REVOGADO
    por_id(fonte)["art11_cpt_inc1"].texto_vigente = ""

    resultado = aplicar_correcoes(fonte, [correcao("art11_cpt_inc1", texto="o primeiro;")])

    inciso = por_id(resultado.dispositivos)["art11_cpt_inc1"]
    assert (inciso.situacao, inciso.texto_vigente) == (VIGENTE, "o primeiro;")


def test_revogacao_leva_junto_tudo_o_que_esta_dentro_e_apaga_o_texto() -> None:
    resultado = aplicar_correcoes(
        norma_de_teste(), [correcao("art11_cpt_inc2_dup2", situacao=REVOGADO)]
    )

    d = por_id(resultado.dispositivos)
    revogados = ["art11_cpt_inc2_dup2", "art11_cpt_inc2_dup2_ali1", "art11_cpt_inc2_dup2_ali2"]
    assert all(d[i].situacao is REVOGADO and d[i].texto_vigente == "" for i in revogados)
    assert d["art11_cpt_inc2"].situacao is VIGENTE
    assert d["art11"].situacao is VIGENTE
    assert resultado.referencias == dict.fromkeys(revogados, "teste:art11_cpt_inc2_dup2")


def test_faixa_revoga_os_artigos_entre_os_dois_e_tudo_dentro_deles() -> None:
    resultado = aplicar_correcoes(
        norma_de_teste(), [correcao("art11", ate="art12", situacao=REVOGADO)]
    )

    situacoes = {d.id_local: d.situacao for d in resultado.dispositivos}
    assert situacoes["art10"] is VIGENTE
    assert situacoes["art10_cpt"] is VIGENTE
    assert all(s is REVOGADO for i, s in situacoes.items() if not i.startswith("art10"))
    assert set(resultado.referencias) == {i for i in situacoes if not i.startswith("art10")}


def test_inclusao_entra_depois_do_indicado_e_empurra_a_ordem_dos_seguintes() -> None:
    resultado = aplicar_correcoes(
        norma_de_teste(),
        [
            correcao(
                "art10_par1u",
                incluir_depois_de="art10_cpt",
                tipo=PARAGRAFO,
                rotulo="Parágrafo único.",
                texto="Parágrafo novo.",
            )
        ],
    )

    ids = [d.id_local for d in resultado.dispositivos]
    assert ids[:4] == ["art10", "art10_cpt", "art10_par1u", "art11"]
    assert [d.ordem for d in resultado.dispositivos] == list(range(1, 14))
    novo = por_id(resultado.dispositivos)["art10_par1u"]
    assert (novo.pai, novo.artigo, novo.contexto) == ("art10", "art10", "contexto do art10")
    assert (novo.situacao, novo.texto_vigente, novo.notas_alteracao) == (
        VIGENTE,
        "Parágrafo novo.",
        [],
    )
    assert resultado.referencias == {"art10_par1u": "teste:art10_par1u"}


def test_renumeracao_troca_o_id_dos_de_dentro_e_o_rotulo_so_do_renumerado() -> None:
    resultado = aplicar_correcoes(
        norma_de_teste(),
        [correcao("art11_cpt_inc2_dup2", id_novo="art11_cpt_inc3", rotulo="III -")],
    )

    d = por_id(resultado.dispositivos)
    assert "art11_cpt_inc2_dup2" not in d
    assert (d["art11_cpt_inc3"].rotulo, d["art11_cpt_inc3"].pai) == ("III -", "art11_cpt")
    assert (d["art11_cpt_inc3_ali1"].rotulo, d["art11_cpt_inc3_ali1"].pai) == (
        "a)",
        "art11_cpt_inc3",
    )
    assert d["art11_cpt_inc3_ali2"].pai == "art11_cpt_inc3"
    assert resultado.referencias == {"art11_cpt_inc3": "teste:art11_cpt_inc2_dup2"}


def test_artigo_com_todos_os_dispositivos_revogados_fica_revogado() -> None:
    resultado = aplicar_correcoes(norma_de_teste(), [correcao("art10_cpt", situacao=REVOGADO)])

    assert por_id(resultado.dispositivos)["art10"].situacao is REVOGADO


def test_correcao_que_a_fonte_ja_traz_e_pulada_com_aviso() -> None:
    ja_corrigida = correcao("art10_cpt", texto="Texto do 10.")

    resultado = aplicar_correcoes(norma_de_teste(), [ja_corrigida])

    assert resultado.aplicadas == []
    assert resultado.referencias == {}
    assert resultado.avisos == [
        "teste:art10_cpt: a fonte já traz o que a Correção corrige; tire-a do arquivo"
    ]


def test_correcao_sobreposta_a_outra_nao_e_tomada_como_ja_na_fonte() -> None:
    faixa = correcao("art11", ate="art12", situacao=REVOGADO)
    dentro_da_faixa = correcao("art12_cpt", situacao=REVOGADO)

    resultado = aplicar_correcoes(norma_de_teste(), [faixa, dentro_da_faixa])

    assert resultado.avisos == []
    assert resultado.aplicadas == [faixa, dentro_da_faixa]
    assert resultado.referencias["art12_cpt"] == "teste:art12_cpt"


@pytest.mark.parametrize(
    ("fonte", "campos", "esperado"),
    [
        pytest.param({}, {"texto": "Outro texto."}, False, id="texto diferente"),
        pytest.param({}, {"texto": "Texto do 10."}, True, id="texto igual"),
        pytest.param({}, {"situacao": REVOGADO}, False, id="ainda vigente"),
        pytest.param({"situacao": REVOGADO}, {"situacao": REVOGADO}, True, id="já revogado"),
    ],
)
def test_ja_na_fonte_compara_cada_campo_corrigido(
    fonte: dict[str, Any], campos: dict[str, Any], esperado: bool
) -> None:
    dispositivos = norma_de_teste()
    for campo, valor in fonte.items():
        setattr(por_id(dispositivos)["art10_cpt"], campo, valor)

    assert ja_na_fonte(correcao("art10_cpt", **campos), dispositivos) is esperado


def test_ja_na_fonte_na_inclusao_e_na_renumeracao() -> None:
    dispositivos = norma_de_teste()
    incluir = correcao(
        "art11_cpt_inc1", incluir_depois_de="art11_cpt", tipo=INCISO, rotulo="I -", texto="x"
    )
    renumerar = correcao("art11_cpt_inc2_dup2", id_novo="art11_cpt_inc3")
    ja_renumerado = correcao("art11_cpt_inc0", id_novo="art11_cpt_inc1")

    assert ja_na_fonte(incluir, dispositivos)
    assert not ja_na_fonte(renumerar, dispositivos)
    assert ja_na_fonte(ja_renumerado, dispositivos)


@pytest.mark.parametrize(
    ("campos", "mensagem"),
    [
        pytest.param({"dispositivo": "art99_cpt"}, "art99_cpt não está na fonte", id="ausente"),
        pytest.param(
            {"dispositivo": "art12", "ate": "art10"}, "faixa invertida", id="faixa invertida"
        ),
        pytest.param(
            {"dispositivo": "art11_cpt", "ate": "art12"},
            "de um artigo a outro",
            id="faixa sem artigo",
        ),
        pytest.param(
            {
                "dispositivo": "art11_par2",
                "incluir_depois_de": "art10_cpt",
                "tipo": PARAGRAFO,
                "rotulo": "§ 2º",
                "texto": "x",
            },
            "art10_cpt é de outro artigo",
            id="inclusão em outro artigo",
        ),
        pytest.param(
            {"dispositivo": "art11_cpt_inc2_dup2", "id_novo": "art11_cpt_inc2"},
            "o id art11_cpt_inc2 já existe",
            id="renumeração para id em uso",
        ),
    ],
)
def test_correcao_que_nao_casa_com_a_fonte_e_erro(campos: dict[str, Any], mensagem: str) -> None:
    dispositivo = campos.pop("dispositivo")
    situacao = {} if {"incluir_depois_de", "id_novo"} & set(campos) else {"situacao": REVOGADO}

    with pytest.raises(CorrecaoInvalida, match=mensagem):
        aplicar_correcoes(norma_de_teste(), [correcao(dispositivo, **situacao, **campos)])


@pytest.mark.parametrize(
    ("campos", "mensagem"),
    [
        pytest.param({}, "diga o que muda", id="sem mudança"),
        pytest.param(
            {"situacao": REVOGADO, "texto": "x"}, "não tem texto vigente", id="revogado com texto"
        ),
        pytest.param({"ate": "art12", "texto": "x"}, "só vale para revogar", id="faixa com texto"),
        pytest.param(
            {"incluir_depois_de": "art10_cpt", "texto": "x"}, "tipo, rotulo e texto", id="inclusão"
        ),
        pytest.param({"tipo": INCISO, "texto": "x"}, "só vale na inclusão", id="tipo sem inclusão"),
        pytest.param(
            {"id_novo": "art10_cpt2", "texto": "x"}, "só troca o id e o rótulo", id="renumeração"
        ),
        pytest.param(
            {"dispositivo": "art10", "id_novo": "art13"}, "artigo inteiro", id="renumerar artigo"
        ),
    ],
)
def test_correcao_mal_escrita_e_recusada_ao_ler(campos: dict[str, Any], mensagem: str) -> None:
    dispositivo = campos.pop("dispositivo", "art10_cpt")

    with pytest.raises(CorrecaoInvalida, match=mensagem):
        correcao(dispositivo, **campos)


def test_ler_correcoes_converte_campos_e_recusa_repetida_e_ausente(tmp_path: Path) -> None:
    arquivo = tmp_path / "correcoes.yaml"
    entrada = """
  - norma: eca
    dispositivo: art1_cpt
    situacao: revogado
    causa: Lei nº 1
    nota: Revogado
    referencia: https://www.planalto.gov.br/
    conferida_em: 2026-12-11
"""
    arquivo.write_text("correcoes:" + entrada, encoding="utf-8")
    assert ler_correcoes(arquivo)[0].situacao is REVOGADO
    with pytest.raises(CorrecaoInvalida, match=r"nao-existe\.yaml não existe"):
        ler_correcoes(tmp_path / "nao-existe.yaml")

    arquivo.write_text("correcoes:" + entrada + entrada, encoding="utf-8")
    with pytest.raises(CorrecaoInvalida, match="eca:art1_cpt: Correção repetida"):
        ler_correcoes(arquivo)

    arquivo.write_text("correcoes:" + entrada.replace("revogado", "sumido"), encoding="utf-8")
    with pytest.raises(CorrecaoInvalida, match="eca:art1_cpt"):
        ler_correcoes(arquivo)


# Um caso por Correção real: falha quando a fonte passar a trazer o que ela corrige.

CORRECOES_REAIS = ler_correcoes(DADOS / "correcoes.yaml")


@pytest.fixture(scope="module")
def snapshot_real() -> dict[str, list[Dispositivo]]:
    return {norma.slug: dispositivos for norma, dispositivos in ler_snapshot(DADOS / "snapshot")}


@pytest.mark.parametrize("real", CORRECOES_REAIS, ids=[c.id for c in CORRECOES_REAIS])
def test_correcao_real_ainda_e_necessaria(
    real: Correcao, snapshot_real: dict[str, list[Dispositivo]]
) -> None:
    assert real.norma in snapshot_real, f"{real.norma} não está no snapshot"
    assert not ja_na_fonte(real, snapshot_real[real.norma]), (
        f"a fonte já traz o que {real.id} corrige: tire a Correção de dados/correcoes.yaml"
    )


def test_correcoes_das_fixtures_sao_copia_das_reais(tmp_path: Path) -> None:
    # A observação é só comentário: a cópia não precisa dela.
    reais = [replace(c, observacao="") for c in CORRECOES_REAIS]
    das_fixtures = ler_correcoes(preparar_dados(tmp_path) / "correcoes.yaml")

    assert das_fixtures
    assert all(c in reais for c in das_fixtures)


def test_correcoes_reais_cobrem_os_casos_conhecidos() -> None:
    ids = {c.id for c in CORRECOES_REAIS}
    assert {
        "codigo-civil:art757",
        "codigo-civil:art206_par1_inc2",
        "estatuto-pessoa-idosa:art94_cpt",
        "estatuto-pessoa-idosa:art94_par1u",
        "estatuto-pessoa-idosa:art99_cpt",
        "estatuto-pessoa-idosa:art99_par1",
        "estatuto-pessoa-idosa:art99_par2",
    } <= ids
    faixa = next(c for c in CORRECOES_REAIS if c.id == "codigo-civil:art757")
    assert (faixa.ate, faixa.situacao) == ("art802", REVOGADO)


def test_correcoes_reais_cobrem_as_candidatas_conferidas_do_verificar() -> None:
    # As candidatas da #62 que a conferência da #89 confirmou: lei nova, Situação, ADI e rótulo.
    # Os erros de texto são muitos para listar aqui; o caso por Correção acima cobre cada um.
    por_id = {c.id: c for c in CORRECOES_REAIS}
    assert {
        "planos-de-saude:art10-1_cpt",
        "planos-de-saude:art10-1_par1",
        "estatuto-pessoa-deficiencia:art18_par4_inc5",
        "codigo-de-transito:art40_par1",
        "codigo-de-transito:art144_par1u",
        "eca:art247_par2",
        "eca:art254_cpt",
    } <= por_id.keys()
    vetados = [
        "lgpd:art23_cpt_inc2",
        *(f"codigo-de-transito:art13_par4_inc{i}" for i in range(1, 5)),
    ]
    assert all(por_id[i].situacao is VETADO for i in vetados)
    assert por_id["codigo-civil:art228_par1u"].rotulo == "§ 1º"
    assert por_id["codigo-civil:art1550_par1u"].rotulo == "§ 1º"


def test_falsos_positivos_conferidos_nao_viram_correcao() -> None:
    # Candidatas em que o texto oficial deu razão à fonte, e não ao Planalto (#89 e #95; seção
    # 10.2 do conceito). Corrigir pelo Planalto trocaria o texto oficial por um errado.
    falsos_positivos = {
        "previdencia:art126_cpt_inc1",
        "fgts:art7_cpt_inc9",
        "cdc:art54_par2",
        "eca:art196_cpt",
    }
    assert falsos_positivos.isdisjoint(c.id for c in CORRECOES_REAIS)


# Carga no banco, com o recorte do Código Civil e as Correções do art. 44 (tests/apoio.py).


@pytest.fixture
def dados(tmp_path: Path) -> Path:
    dados = preparar_dados(tmp_path)
    ingerir_sem_rede(dados)
    return dados


def test_carga_aplica_as_correcoes_e_aponta_a_coluna_para_elas(url_banco: str, dados: Path) -> None:
    with psycopg.connect(url_banco, autocommit=True) as conexao:
        relatorios = carregar(conexao, dados)
        incisos = conexao.execute(
            """
            SELECT d.id_local, d.rotulo, d.situacao, d.texto_vigente, d.correcao_ref
            FROM dispositivo d JOIN norma n ON n.id = d.norma_id
            WHERE n.slug = 'codigo-civil' AND d.pai = 'art44_cpt' ORDER BY d.ordem
            """
        ).fetchall()
        correcao_do_inc7 = conexao.execute(
            "SELECT nota, causa, referencia, conferida_em FROM correcao"
            " WHERE id = 'codigo-civil:art44_cpt_inc7'"
        ).fetchone()

    civil = next(r for r in relatorios if r.apelido == "Código Civil")
    assert (civil.correcoes, civil.avisos) == (3, [])
    assert incisos[3] == (
        "art44_cpt_inc4",
        "IV –",
        "vigente",
        "as organizações religiosas;",
        "codigo-civil:art44_cpt_inc4",
    )
    assert incisos[6] == (
        "art44_cpt_inc7",
        "VII –",
        "vigente",
        "os empreendimentos de economia solidária.",
        "codigo-civil:art44_cpt_inc7",
    )
    assert incisos[5][2:] == ("revogado", "", None)
    assert correcao_do_inc7 == (
        "Incluído pela Lei nº 15.068 de 23/12/2024",
        "Lei nº 15.068, de 23 de dezembro de 2024",
        "https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2024/lei/l15068.htm",
        date(2026, 12, 11),
    )


def test_correcao_retirada_do_arquivo_sai_do_banco_e_volta_o_texto_da_fonte(
    url_banco: str, dados: Path
) -> None:
    with psycopg.connect(url_banco, autocommit=True) as conexao:
        carregar(conexao, dados)
        (dados / "correcoes.yaml").write_text("correcoes: []\n", encoding="utf-8")
        recarga = carregar(conexao, dados)
        inciso = conexao.execute(
            "SELECT d.situacao, d.correcao_ref FROM dispositivo d JOIN norma n"
            " ON n.id = d.norma_id WHERE n.slug = 'codigo-civil' AND d.id_local = 'art44_cpt_inc4'"
        ).fetchone()
        restantes = conexao.execute("SELECT count(*) FROM correcao").fetchone()

    assert inciso == ("revogado", None)
    assert restantes == (0,)
    civil = next(r for r in recarga if r.apelido == "Código Civil")
    assert (civil.alterados, civil.removidos) == (2, 1)


def test_revogado_por_correcao_sai_da_indexacao(url_banco: str, dados: Path) -> None:
    revogacao = Correcao(
        norma="codigo-civil",
        dispositivo="art229",
        ate="art981",
        situacao=REVOGADO,
        causa="Lei de teste",
        nota="Revogado pela Lei de teste",
        referencia="https://www.planalto.gov.br/",
        conferida_em=date(2026, 12, 11),
    )
    with psycopg.connect(url_banco, autocommit=True) as conexao:
        carregar_acervo(conexao, dados / "snapshot", [revogacao])
        relatorio = indexar(conexao, VetorizadorFalso(), um_trecho_por_artigo)
        artigos = conexao.execute(
            """
            SELECT a.id_local FROM trecho t
            JOIN dispositivo a ON a.id = t.artigo_id JOIN norma n ON n.id = a.norma_id
            WHERE t.indexacao_id = %s AND n.slug = 'codigo-civil' ORDER BY a.ordem
            """,
            (relatorio.indexacao_id,),
        ).fetchall()

    assert [a for (a,) in artigos] == ["art20", "art44", "art50", "art1584", "art1694"]


def test_correcao_invalida_nao_carrega_nada(url_banco: str, dados: Path) -> None:
    fora = Correcao(
        norma="estatuto-pessoa-idosa",
        dispositivo="art99_cpt",
        texto="x",
        causa="Lei",
        nota="Nota",
        referencia="https://www.planalto.gov.br/",
        conferida_em=date(2026, 12, 11),
    )
    ausente = Correcao(**{**vars(fora), "norma": "codigo-civil"})
    # O CDC vem antes do Código Civil no snapshot: numa carga pela metade, o texto novo entraria.
    arquivo = dados / "snapshot" / "cdc.dispositivos.jsonl"
    arquivo.write_text(
        arquivo.read_text("utf-8").replace("no prazo de 7 dias", "no prazo de 14 dias"),
        encoding="utf-8",
    )
    with psycopg.connect(url_banco, autocommit=True) as conexao:
        with pytest.raises(CorrecaoInvalida, match="Norma fora do snapshot"):
            carregar_acervo(conexao, dados / "snapshot", [fora])
        with pytest.raises(CorrecaoInvalida, match="art99_cpt não está na fonte"):
            carregar_acervo(conexao, dados / "snapshot", [ausente])
        alterado = conexao.execute(
            "SELECT count(*) FROM dispositivo WHERE texto_vigente LIKE '%no prazo de 14 dias%'"
        ).fetchone()

    assert alterado == (0,)
