"""Chunking: artigos do Acervo → Trechos, com `contar_tokens` contando palavras (v1, #70)."""

import re
from itertools import count

import pytest

from artigocerto.busca.chunking import (
    ESTRATEGIAS,
    ArtigoParaChunking,
    ChunkingIngenuo,
    ChunkingPorArtigo,
    TrechoNovo,
    dividir_em_janelas,
    dividir_em_trechos,
)
from artigocerto.normas.modelos import Dispositivo, Situacao, TipoDispositivo

NOME_OFICIAL = "Lei nº 8.078, de 11 de setembro de 1990"
CONTEXTO = "TÍTULO I - DOS DIREITOS DO CONSUMIDOR › CAPÍTULO V - DAS PRÁTICAS COMERCIAIS"

CAPUT_39 = "É vedado ao fornecedor de produtos ou serviços, dentre outras práticas abusivas:"
INCISOS_39 = [
    "condicionar o fornecimento de produto ou de serviço ao fornecimento de outro produto ou "
    "serviço, bem como, sem justa causa, a limites quantitativos;",
    "recusar atendimento às demandas dos consumidores, na exata medida de suas "
    "disponibilidades de estoque, e, ainda, de conformidade com os usos e costumes;",
    "enviar ou entregar ao consumidor, sem solicitação prévia, qualquer produto, ou fornecer "
    "qualquer serviço;",
    "prevalecer-se da fraqueza ou ignorância do consumidor, tendo em vista sua idade, saúde, "
    "conhecimento ou condição social, para impingir-lhe seus produtos ou serviços;",
    "exigir do consumidor vantagem manifestamente excessiva;",
    "executar serviços sem a prévia elaboração de orçamento e autorização expressa do "
    "consumidor, ressalvadas as decorrentes de práticas anteriores entre as partes;",
]
ROTULOS = ["I -", "II -", "III -", "IV -", "V -", "VI -", "VII -", "VIII -"]


def palavras(texto: str) -> int:
    return len(texto.split())


class Montador:
    """Monta um artigo do CDC como o `indexar` entrega: vigente, em ordem, começando pelo caput."""

    def __init__(self, artigo: str, rotulo: str, contexto: str = CONTEXTO) -> None:
        self._artigo = artigo
        self._contexto = contexto
        self._ordem = count(1)
        self.artigo = self._novo(artigo, TipoDispositivo.ARTIGO, rotulo, "", None)
        self.dispositivos: list[Dispositivo] = []

    def _novo(
        self,
        id_local: str,
        tipo: TipoDispositivo,
        rotulo: str,
        texto: str,
        pai: str | None,
        notas: list[str] | None = None,
    ) -> Dispositivo:
        return Dispositivo(
            id_local=id_local,
            tipo=tipo,
            rotulo=rotulo,
            texto_vigente=texto,
            situacao=Situacao.VIGENTE,
            ordem=next(self._ordem),
            contexto=self._contexto,
            pai=pai,
            artigo=self._artigo,
            notas_alteracao=notas or [],
        )

    def add(
        self,
        sufixo: str,
        tipo: TipoDispositivo,
        rotulo: str,
        texto: str,
        pai: str,
        notas: list[str] | None = None,
    ) -> str:
        id_local = f"{self._artigo}_{sufixo}"
        self.dispositivos.append(self._novo(id_local, tipo, rotulo, texto, pai, notas))
        return id_local

    def caput(self, texto: str) -> str:
        return self.add("cpt", TipoDispositivo.CAPUT, "caput", texto, self._artigo)

    def inciso(self, n: int, texto: str) -> str:
        pai = f"{self._artigo}_cpt"
        return self.add(f"cpt_inc{n}", TipoDispositivo.INCISO, ROTULOS[n - 1], texto, pai)

    def alinea(self, inciso: int, n: int, texto: str) -> str:
        pai = f"{self._artigo}_cpt_inc{inciso}"
        return self.add(
            f"cpt_inc{inciso}_ali{n}", TipoDispositivo.ALINEA, f"{'abcdefgh'[n - 1]})", texto, pai
        )

    def pronto(self) -> ArtigoParaChunking:
        return ArtigoParaChunking(NOME_OFICIAL, "CDC", self.artigo, tuple(self.dispositivos))


def art39(caput: str = CAPUT_39) -> Montador:
    m = Montador("art39", "Art. 39.")
    m.caput(caput)
    for n, texto in enumerate(INCISOS_39, start=1):
        m.inciso(n, texto)
    return m


def ids(trechos: list[TrechoNovo]) -> list[list[str]]:
    return [list(t.dispositivos) for t in trechos]


def test_artigo_curto_vira_um_trecho_com_todos_os_dispositivos() -> None:
    m = Montador("art49", "Art. 49.")
    caput = m.caput(
        "O consumidor pode desistir do contrato, no prazo de 7 dias a contar de sua assinatura "
        "ou do ato de recebimento do produto ou serviço, sempre que a contratação de "
        "fornecimento de produtos e serviços ocorrer fora do estabelecimento comercial, "
        "especialmente por telefone ou a domicílio."
    )
    paragrafo = m.add(
        "par1u",
        TipoDispositivo.PARAGRAFO,
        "Parágrafo único.",
        "Se o consumidor exercitar o direito de arrependimento previsto neste artigo, os "
        "valores eventualmente pagos, a qualquer título, durante o prazo de reflexão, serão "
        "devolvidos, de imediato, monetariamente atualizados.",
        "art49",
    )

    (trecho,) = dividir_em_trechos(m.pronto(), palavras)

    assert trecho.dispositivos == (caput, paragrafo)
    assert "desistir do contrato, no prazo de 7 dias" in trecho.texto
    assert "Parágrafo único. Se o consumidor exercitar o direito de arrependimento" in trecho.texto


def test_artigo_so_com_caput_vira_um_trecho() -> None:
    m = Montador("art119", "Art. 119.")
    caput = m.caput("Revogam-se as disposições em contrário.")

    assert ids(dividir_em_trechos(m.pronto(), palavras)) == [[caput]]


def test_cabecalho_traz_norma_hierarquia_e_artigo_antes_do_texto() -> None:
    (trecho,) = dividir_em_trechos(art39().pronto(), palavras)

    cabecalho, primeira_linha = trecho.texto.splitlines()[:2]
    assert cabecalho == (
        "Lei nº 8.078, de 11 de setembro de 1990 (CDC) › TÍTULO I - DOS DIREITOS DO CONSUMIDOR"
        " › CAPÍTULO V - DAS PRÁTICAS COMERCIAIS › Art. 39."
    )
    assert primeira_linha == CAPUT_39


def test_cabecalho_sem_hierarquia_vai_da_norma_direto_ao_artigo() -> None:
    m = Montador("art1", "Art. 1º", contexto="")
    m.caput("Este Decreto regulamenta a Lei nº 8.078, de 11 de setembro de 1990.")

    (trecho,) = dividir_em_trechos(m.pronto(), palavras)

    assert trecho.texto.splitlines()[0] == (
        "Lei nº 8.078, de 11 de setembro de 1990 (CDC) › Art. 1º"
    )


def test_notas_de_alteracao_ficam_fora_do_texto() -> None:
    m = Montador("art6", "Art. 6º")
    m.caput("São direitos básicos do consumidor:")
    m.add(
        "cpt_inc11",
        TipoDispositivo.INCISO,
        "XI -",
        "a garantia de práticas de crédito responsável, de educação financeira e de prevenção "
        "e tratamento de situações de superendividamento;",
        "art6_cpt",
        notas=["(Incluído pela Lei nº 14.181, de 2021)"],
    )

    (trecho,) = dividir_em_trechos(m.pronto(), palavras)

    assert "superendividamento" in trecho.texto
    assert "Incluído pela" not in trecho.texto
    assert "14.181" not in trecho.texto


def test_artigo_acima_do_limite_vira_janelas_que_comecam_pelo_caput() -> None:
    m = art39()

    trechos = dividir_em_trechos(m.pronto(), palavras, limite_artigo=100, tamanho_janela=80)

    assert len(trechos) > 1
    for trecho in trechos:
        assert trecho.dispositivos[0] == "art39_cpt"
        assert trecho.texto.splitlines()[1] == CAPUT_39
        assert len(trecho.dispositivos) > 1


def test_janelas_respeitam_o_tamanho_quando_os_dispositivos_cabem() -> None:
    trechos = dividir_em_trechos(art39().pronto(), palavras, limite_artigo=100, tamanho_janela=80)

    assert all(palavras(t.texto) <= 80 for t in trechos)


def test_uniao_das_janelas_cobre_cada_dispositivo_uma_vez_e_em_ordem() -> None:
    m = art39()

    trechos = dividir_em_trechos(m.pronto(), palavras, limite_artigo=100, tamanho_janela=80)

    sem_caput = [id_local for t in trechos for id_local in t.dispositivos[1:]]
    assert sem_caput == [d.id_local for d in m.dispositivos[1:]]
    texto_das_janelas = "\n".join(t.texto for t in trechos)
    assert all(d.texto_vigente in texto_das_janelas for d in m.dispositivos)


def test_inciso_com_alineas_maior_que_a_janela_fica_inteiro_numa_janela() -> None:
    m = Montador("art4", "Art. 4º")
    m.caput("A Política Nacional das Relações de Consumo atende aos seguintes princípios:")
    m.inciso(1, "reconhecimento da vulnerabilidade do consumidor no mercado de consumo;")
    inciso = m.inciso(2, "ação governamental no sentido de proteger efetivamente o consumidor:")
    alineas = [
        m.alinea(2, 1, "por iniciativa direta;"),
        m.alinea(
            2, 2, "por incentivos à criação e desenvolvimento de associações representativas;"
        ),
        m.alinea(2, 3, "pela presença do Estado no mercado de consumo;"),
        m.alinea(
            2,
            4,
            "pela garantia dos produtos e serviços com padrões adequados de qualidade, "
            "segurança, durabilidade e desempenho.",
        ),
    ]
    m.inciso(3, "harmonização dos interesses dos participantes das relações de consumo;")

    trechos = dividir_em_trechos(m.pronto(), palavras, limite_artigo=60, tamanho_janela=40)

    com_o_inciso = [t for t in trechos if inciso in t.dispositivos]
    assert len(com_o_inciso) == 1
    assert com_o_inciso[0].dispositivos == ("art4_cpt", inciso, *alineas)
    assert all(not set(alineas) & set(t.dispositivos) for t in trechos if t not in com_o_inciso)


def test_alineas_de_paragrafo_ficam_com_o_paragrafo() -> None:
    m = Montador("art79", "Art. 79.")
    m.caput(
        "O valor da fiança, nas infrações de que trata este código, será fixado pelo juiz, ou "
        "pela autoridade que presidir o inquérito, entre cem e duzentas mil vezes o valor do "
        "Bônus do Tesouro Nacional (BTN), ou índice equivalente que venha a substituí-lo."
    )
    paragrafo = m.add(
        "par1u",
        TipoDispositivo.PARAGRAFO,
        "Parágrafo único.",
        "Se assim recomendar a situação econômica do indiciado ou réu, a fiança poderá ser:",
        "art79",
    )
    a = m.add("par1u_ali1", TipoDispositivo.ALINEA, "a)", "reduzida até a metade;", paragrafo)
    b = m.add("par1u_ali2", TipoDispositivo.ALINEA, "b)", "aumentada pelo juiz.", paragrafo)

    trechos = dividir_em_trechos(m.pronto(), palavras, limite_artigo=20, tamanho_janela=10)

    assert ids(trechos) == [["art79_cpt", paragrafo, a, b]]


def test_incisos_de_paragrafo_ficam_com_o_paragrafo_que_os_introduz() -> None:
    m = Montador("art18", "Art. 18.")
    m.caput(
        "Os fornecedores de produtos de consumo duráveis ou não duráveis respondem "
        "solidariamente pelos vícios de qualidade ou quantidade que os tornem impróprios."
    )
    par1 = m.add(
        "par1",
        TipoDispositivo.PARAGRAFO,
        "§ 1º",
        "Não sendo o vício sanado no prazo máximo de trinta dias, pode o consumidor exigir, "
        "alternativamente e à sua escolha:",
        "art18",
    )
    incisos = [
        m.add(f"par1_inc{n}", TipoDispositivo.INCISO, ROTULOS[n - 1], texto, par1)
        for n, texto in enumerate(
            [
                "a substituição do produto por outro da mesma espécie, em perfeitas condições "
                "de uso;",
                "a restituição imediata da quantia paga, monetariamente atualizada, sem prejuízo "
                "de eventuais perdas e danos;",
                "o abatimento proporcional do preço.",
            ],
            start=1,
        )
    ]
    par2 = m.add(
        "par2",
        TipoDispositivo.PARAGRAFO,
        "§ 2º",
        "Poderão as partes convencionar a redução ou ampliação do prazo previsto no parágrafo "
        "anterior, não podendo ser inferior a sete nem superior a cento e oitenta dias.",
        "art18",
    )

    trechos = dividir_em_trechos(m.pronto(), palavras, limite_artigo=60, tamanho_janela=50)

    assert ids(trechos) == [["art18_cpt", par1, *incisos], ["art18_cpt", par2]]


def test_alineas_ligadas_direto_ao_caput_nao_se_repetem_em_toda_janela() -> None:
    m = Montador("art10", "Art. 10.")
    caput = m.caput("O fornecedor deverá, conforme o caso:")
    a = m.add(
        "cpt_ali1",
        TipoDispositivo.ALINEA,
        "a)",
        "comunicar o fato imediatamente às autoridades competentes e aos consumidores, "
        "mediante anúncios publicitários;",
        caput,
    )
    b = m.add(
        "cpt_ali2",
        TipoDispositivo.ALINEA,
        "b)",
        "retirar o produto do mercado de consumo, às suas expensas, e indenizar os "
        "consumidores pelos danos causados;",
        caput,
    )

    trechos = dividir_em_trechos(m.pronto(), palavras, limite_artigo=30, tamanho_janela=20)

    assert ids(trechos) == [[caput, a], [caput, b]]


def test_itens_ficam_com_a_alinea_e_o_inciso() -> None:
    m = Montador("art7", "Art. 7º")
    m.caput("São deveres do locador:")
    m.inciso(1, "entregar o imóvel em estado de servir ao uso a que se destina;")
    inciso = m.inciso(2, "pagar as despesas extraordinárias, entendidas como:")
    alinea = m.alinea(2, 1, "obras de reforma ou acréscimos que interessem à estrutura:")
    itens = [
        m.add(f"cpt_inc2_ali1_ite{n}", TipoDispositivo.ITEM, f"{n}.", texto, alinea)
        for n, texto in enumerate(
            ["do telhado;", "das fachadas;", "das esquadrias externas."], start=1
        )
    ]

    trechos = dividir_em_trechos(m.pronto(), palavras, limite_artigo=30, tamanho_janela=20)

    assert ids(trechos)[-1] == ["art7_cpt", inciso, alinea, *itens]


def test_caput_maior_que_a_janela_gera_uma_janela_por_unidade_sem_janela_vazia() -> None:
    caput_enorme = " ".join([CAPUT_39] * 10)
    m = art39(caput=caput_enorme)

    trechos = dividir_em_trechos(m.pronto(), palavras, limite_artigo=100, tamanho_janela=80)

    assert ids(trechos) == [["art39_cpt", d.id_local] for d in m.dispositivos[1:]]
    assert all(caput_enorme in t.texto for t in trechos)


def test_limites_padrao_mantem_um_artigo_do_tamanho_do_cdc_num_trecho_so() -> None:
    m = art39()

    assert len(dividir_em_trechos(m.pronto(), palavras)) == 1


# v1 sem cabeçalho (#70): o mesmo chunking, sem a primeira linha


def test_sem_cabecalho_o_texto_comeca_pelo_caput_e_o_resto_e_o_do_v1() -> None:
    com = dividir_em_trechos(art39().pronto(), palavras)
    sem = dividir_em_trechos(art39().pronto(), palavras, cabecalho=False)

    assert [t.dispositivos for t in sem] == [t.dispositivos for t in com]
    assert sem[0].texto.splitlines()[0] == CAPUT_39
    assert sem[0].texto.splitlines() == com[0].texto.splitlines()[1:]


def test_sem_cabecalho_os_limites_contam_so_o_texto_que_o_modelo_le() -> None:
    # O texto do art. 39 tem 134 palavras; com as 28 do cabeçalho, passa de 150.
    com = dividir_em_trechos(art39().pronto(), palavras, limite_artigo=150, tamanho_janela=80)
    sem = dividir_em_trechos(
        art39().pronto(), palavras, limite_artigo=150, tamanho_janela=80, cabecalho=False
    )

    assert len(com) > 1
    assert len(sem) == 1


def test_sem_cabecalho_as_janelas_continuam_comecando_pelo_caput() -> None:
    trechos = dividir_em_trechos(
        art39().pronto(), palavras, limite_artigo=40, tamanho_janela=40, cabecalho=False
    )

    assert len(trechos) > 1
    assert all(t.texto.startswith(CAPUT_39) for t in trechos)
    assert all(t.artigo is None for t in trechos)


# Ingênuo (#70): janelas fixas de tokens sobre o texto corrido da Norma


def por_palavra(texto: str) -> list[tuple[int, int]]:
    """Uma palavra por token, com onde ela começa e termina, como o `palavras` conta."""
    return [m.span() for m in re.finditer(r"\S+", texto)]


def norma_curta() -> list[ArtigoParaChunking]:
    """18 palavras: art. 1º (5), art. 2º (4 do caput e 5 do parágrafo) e art. 3º (4)."""
    art1 = Montador("art1", "Art. 1º")
    art1.caput("alfa beta gama")
    art2 = Montador("art2", "Art. 2º")
    art2.caput("delta épsilon")
    art2.add("par1u", TipoDispositivo.PARAGRAFO, "Parágrafo único.", "zeta eta teta", "art2")
    art3 = Montador("art3", "Art. 3º")
    art3.caput("iota capa")
    return [art1.pronto(), art2.pronto(), art3.pronto()]


def test_texto_corrido_tem_o_rotulo_do_artigo_e_um_dispositivo_por_linha() -> None:
    (janela,) = dividir_em_janelas(norma_curta(), por_palavra, tamanho_janela=100)

    assert janela.texto == (
        "Art. 1º alfa beta gama\n"
        "Art. 2º delta épsilon\n"
        "Parágrafo único. zeta eta teta\n"
        "Art. 3º iota capa"
    )
    assert janela.dispositivos == ("art1_cpt", "art2_cpt", "art2_par1u", "art3_cpt")
    assert janela.artigo == "art2"


def test_janelas_andam_o_tamanho_menos_a_sobreposicao_e_cortam_dispositivos() -> None:
    janelas = dividir_em_janelas(norma_curta(), por_palavra, tamanho_janela=6, sobreposicao=2)

    assert [j.texto for j in janelas] == [
        "Art. 1º alfa beta gama\nArt.",
        "gama\nArt. 2º delta épsilon\nParágrafo",
        "épsilon\nParágrafo único. zeta eta teta",
        "eta teta\nArt. 3º iota capa",
    ]
    # A 1ª termina no rótulo "Art." do 2º: o rótulo não é do caput, e ela não cobre o art. 2º.
    assert [j.dispositivos for j in janelas] == [
        ("art1_cpt",),
        ("art1_cpt", "art2_cpt", "art2_par1u"),
        ("art2_cpt", "art2_par1u"),
        ("art2_par1u", "art3_cpt"),
    ]


def test_artigo_da_janela_e_o_de_que_ela_mostra_mais_texto() -> None:
    janelas = dividir_em_janelas(norma_curta(), por_palavra, tamanho_janela=6, sobreposicao=2)

    # A 2ª mostra "gama" do 1º e 22 letras do 2º; a última, "eta teta" do 2º e "iota capa".
    assert [j.artigo for j in janelas] == ["art1", "art2", "art2", "art3"]


def test_no_empate_o_artigo_da_janela_e_o_primeiro() -> None:
    art1 = Montador("art1", "A")
    art1.caput("bb")
    art2 = Montador("art2", "C")
    art2.caput("dd")

    (janela,) = dividir_em_janelas([art1.pronto(), art2.pronto()], por_palavra, 10, 0)

    assert janela.texto == "A bb\nC dd"
    assert janela.artigo == "art1"


def test_ultima_janela_termina_no_fim_e_nao_cabe_na_anterior() -> None:
    janelas = dividir_em_janelas(norma_curta(), por_palavra, tamanho_janela=8, sobreposicao=3)

    # Começos nas palavras 0, 5 e 10; a de 10 já chega ao fim (18 palavras) e é a última.
    assert len(janelas) == 3
    assert janelas[-1].texto.endswith("iota capa")
    assert palavras(janelas[-1].texto) == 8
    assert palavras(janelas[-2].texto) == 8


def test_sem_sobreposicao_cada_palavra_fica_em_uma_janela_so() -> None:
    janelas = dividir_em_janelas(norma_curta(), por_palavra, tamanho_janela=5, sobreposicao=0)

    assert sum(palavras(j.texto) for j in janelas) == 18
    assert palavras(janelas[-1].texto) == 3


def test_norma_menor_que_uma_janela_vira_uma_janela_so() -> None:
    (art1, *_) = norma_curta()

    (janela,) = dividir_em_janelas([art1], por_palavra)

    assert janela.texto == "Art. 1º alfa beta gama"
    assert janela.dispositivos == ("art1_cpt",)
    assert janela.artigo == "art1"


def test_toda_janela_cobre_dispositivos_em_ordem_e_juntas_cobrem_todos() -> None:
    artigos = [art39().pronto()]

    janelas = dividir_em_janelas(artigos, por_palavra, tamanho_janela=20, sobreposicao=5)

    ordem = [d.id_local for d in artigos[0].dispositivos]
    for j in janelas:
        assert list(j.dispositivos) == sorted(j.dispositivos, key=ordem.index)
    assert {d for j in janelas for d in j.dispositivos} == set(ordem)
    assert not any(CONTEXTO in j.texto or NOME_OFICIAL in j.texto for j in janelas)


def test_janela_so_com_a_quebra_de_linha_ou_o_rotulo_do_artigo_nao_vira_trecho() -> None:
    def com_quebras(texto: str) -> list[tuple[int, int]]:
        """Como o tokenizer do EmbeddingGemma: a quebra de linha é um token próprio."""
        return [m.span() for m in re.finditer(r"\S+|\n", texto)]

    art1 = Montador("art1", "A")
    art1.caput("bb")
    art2 = Montador("art2", "C")
    art2.caput("dd")

    janelas = dividir_em_janelas([art1.pronto(), art2.pronto()], com_quebras, 1, 0)

    # As janelas "A" e "C" (rótulos) e a da quebra de linha não têm texto de Dispositivo.
    assert [j.texto for j in janelas] == ["bb", "dd"]
    assert [j.dispositivos for j in janelas] == [("art1_cpt",), ("art2_cpt",)]


def test_artigo_sem_caput_leva_o_rotulo_na_primeira_linha() -> None:
    m = Montador("art5", "Art. 5º")
    m.add("par1", TipoDispositivo.PARAGRAFO, "§ 1º", "texto do parágrafo", "art5")

    (janela,) = dividir_em_janelas([m.pronto()], por_palavra)

    assert janela.texto == "Art. 5º § 1º texto do parágrafo"


@pytest.mark.parametrize(("tamanho", "sobreposicao"), [(10, 10), (10, 12), (0, 0), (10, -1)])
def test_sobreposicao_que_nao_deixa_a_janela_andar_e_erro(tamanho: int, sobreposicao: int) -> None:
    with pytest.raises(ValueError, match="sobreposição"):
        dividir_em_janelas(norma_curta(), por_palavra, tamanho, sobreposicao)


def test_estrategias_registram_nome_e_parametros() -> None:
    assert {nome: c.parametros for nome, c in ESTRATEGIAS.items()} == {
        "v1": {"limite_artigo": 800, "tamanho_janela": 400},
        "v1-sem-cabecalho": {"limite_artigo": 800, "tamanho_janela": 400},
        "ingenuo": {"tamanho_janela": 200, "sobreposicao": 50},
    }
    assert ChunkingPorArtigo(cabecalho=False).estrategia == "v1-sem-cabecalho"
    assert ChunkingIngenuo(100, 20).estrategia == "ingenuo"
