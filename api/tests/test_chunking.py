"""Chunking v1: artigos do Acervo → Trechos, com `contar_tokens` contando palavras."""

from itertools import count

from artigocerto.busca.chunking import ArtigoParaChunking, TrechoNovo, dividir_em_trechos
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
