"""A página compilada do Planalto, lida para o verificador de Divergência (ADR 0003).

O HTML do Planalto é heterogêneo: sem charset declarado (quase sempre Windows-1252, mas a Lei
Maria da Penha vem em UTF-16), tags mal aninhadas, e a redação revogada continua na página,
riscada de três jeitos (`<strike>`, `<s>` e `text-decoration: line-through`). Depois da limpeza,
a página tem a forma do HTML do normas.leg.br (um `<p>` por Dispositivo, rótulo no texto, Notas
de alteração em link no fim do parágrafo), e o mesmo parser a lê.
"""

import re
import time

import httpx2
from bs4 import BeautifulSoup
from bs4.element import NavigableString, Tag

from artigocerto.normas.modelos import ResultadoParse, Situacao, TipoDispositivo
from artigocerto.normas.parser_html import Articulado, ler_html

# O Planalto derruba a conexão de quem não se apresenta como navegador (visto em 15/12/2026): o
# prefixo "Mozilla/5.0 (compatible; ...)" é o costume dos robôs que se identificam.
AGENTE = "Mozilla/5.0 (compatible; ArtigoCerto/0.1; +https://github.com/Cucato/artigocerto)"


class ClientePlanalto:
    """Baixa páginas do Planalto com pausa entre requisições e novas tentativas.

    Depois de umas 20 requisições seguidas, o Planalto passa a derrubar as conexões (#58): a
    pausa é maior que a do normas.leg.br, e uma conexão derrubada, um 429 ou um 5xx são
    tentados de novo, esperando o dobro da pausa a cada vez.
    """

    def __init__(
        self,
        pausa_segundos: float = 6.0,
        tentativas: int = 3,
        transporte: httpx2.BaseTransport | None = None,
    ) -> None:
        if tentativas < 1:
            raise ValueError("tentativas deve ser pelo menos 1")
        self._pausa = pausa_segundos
        self._tentativas = tentativas
        self._ultima_requisicao: float | None = None
        self._http = httpx2.Client(
            timeout=120.0, headers={"User-Agent": AGENTE}, transport=transporte
        )

    def baixar(self, url: str) -> bytes:
        for tentativa in range(self._tentativas):
            ultima = tentativa == self._tentativas - 1
            self._esperar(self._pausa * 2**tentativa)
            try:
                resposta = self._http.get(url)
            except httpx2.TransportError:
                if ultima:
                    raise
                continue
            finally:
                self._ultima_requisicao = time.monotonic()
            # 429 e 5xx são o servidor pedindo para esperar: vale tentar de novo.
            if not ultima and (resposta.status_code == 429 or resposta.status_code >= 500):
                continue
            resposta.raise_for_status()
            return resposta.content
        raise AssertionError("o laço sempre devolve ou levanta na última tentativa")

    def _esperar(self, pausa: float) -> None:
        if self._ultima_requisicao is not None:
            espera = pausa - (time.monotonic() - self._ultima_requisicao)
            if espera > 0:
                time.sleep(espera)

    def fechar(self) -> None:
        self._http.close()


def decodificar(bruto: bytes) -> str:
    """O Planalto não declara o charset: UTF-16 pelo BOM, senão UTF-8, senão Windows-1252."""
    if bruto.startswith((b"\xff\xfe", b"\xfe\xff")):
        # A página da Lei Maria da Penha termina com um byte a mais, que o UTF-16 não aceita.
        return bruto.decode("utf-16", errors="replace")
    try:
        return bruto.decode("utf-8-sig")
    except UnicodeDecodeError:
        return bruto.decode("cp1252", errors="replace")


# Links que o Planalto põe depois de uma Nota de alteração ("(Incluído pela Lei nº 12.010, de 2009)
# Vigência"): não são texto nem nota, e impedem o parser de achar a nota no fim do parágrafo.
_LINK_SOLTO = re.compile(
    r"^(?:vig[êe]ncia(?: encerrada)?|produ[çc][ãa]o de efeitos?|mensagem de veto|"
    # "(Reglamento)", com essa grafia, no Estatuto da Pessoa com Deficiência, art. 45.
    r"\(?reg[ul]+amento\)?)$",
    re.IGNORECASE,
)
# 'coletivo".' fecha a citação tanto quanto 'coletivo."' (CDC, art. 110), mas o parser só
# reconhece as aspas no fim: sem a troca, a citação engoliria os artigos seguintes.
_ASPAS_ANTES_DO_PONTO = re.compile(r"([\"”])([.;])")


# Começo de Dispositivo: "Art. 5º", "§ 1º", "Parágrafo único", "IV -", "a)".
_ROTULO = re.compile(r"^(?:Art\.?\s*\d|§|Par[áa]grafo|[IVXLCDM]+\s*[-–—]|[a-z]\))")


def _rubrica_em_negrito(paragrafo: Tag) -> bool:
    """Parágrafo todo em negrito e sem rótulo é rubrica ("Gorjetas", na CLT, acima do art. 457).

    O normas.leg.br centraliza as rubricas, e é assim que o parser as reconhece; o Planalto só
    as põe em negrito, e sem isso elas grudariam no texto do Dispositivo anterior.
    """
    pedacos = [t for t in paragrafo.find_all(string=True) if t.strip()]
    if not pedacos or _ROTULO.match(" ".join("".join(pedacos).split())):
        return False
    return all(t.find_parent(["b", "strong"]) is not None for t in pedacos)


def _riscado(elemento: Tag) -> bool:
    """As três marcações de texto riscado: `<strike>`, `<s>` e `text-decoration: line-through`."""
    if elemento.name in ("strike", "s", "del"):
        return True
    estilo = str(elemento.get("style", "")).replace(" ", "").lower()
    return "text-decoration:line-through" in estilo


def _ordinal_em_s(elemento: Tag) -> bool:
    """ "§ 1<s>º</s>": nas 19 páginas, todo `<s>` envolve só o "º" de um ordinal (conferido em
    15/12/2026)."""
    return elemento.name == "s" and elemento.get_text().strip() in ("º", "°", "o")


def _depois_de_numero(elemento: Tag) -> bool:
    """O texto de antes termina num algarismo: o "º" completa um número que ficou na página.

    Depois de um rótulo riscado ("<strike>§ 3</strike><s>º</s>"), o número já saiu, e o "º"
    sai junto; se ficasse, grudaria no fim do Dispositivo anterior.
    """
    for anterior in elemento.find_all_previous(string=True):
        if anterior.strip():
            return anterior.rstrip()[-1].isdigit()
    return False


def limpar(html: str) -> str:
    """O HTML sem o texto riscado (redação revogada) e só com as Notas de alteração em link.

    O parser do normas.leg.br toma texto em link como Nota de alteração. No Planalto, só é nota
    o link entre parênteses ("(Redação dada pela Lei nº 14.181, de 2021)"): a âncora `<a name>`
    e a remissão ("nos termos da <a>Lei nº 9.307, de 1996</a>") são texto do Dispositivo, e o
    link solto depois da nota ("Vigência") sai.
    """
    # O HTML do Planalto é sopa de tags: `<p>` aberto sem fechar o anterior, `</font>` que fecha
    # antes do `<p>` de dentro. O html5lib monta a árvore como um navegador; com o html.parser,
    # parte do texto ficaria duplicada ou fora de qualquer `<p>`.
    sopa = BeautifulSoup(html, "html5lib")
    riscados = sopa.find_all(_riscado)
    for elemento in riscados:
        if not elemento.decomposed and not _ordinal_em_s(elemento):
            elemento.decompose()
    # Só depois de tirar o resto do riscado se sabe se o "º" ainda completa um número.
    for elemento in riscados:
        if not elemento.decomposed and _ordinal_em_s(elemento):
            if _depois_de_numero(elemento):
                elemento.unwrap()
            else:
                elemento.decompose()
    for ancora in sopa.find_all("a"):
        texto = " ".join(ancora.get_text().split())
        if ancora.get("href") and _LINK_SOLTO.match(texto):
            ancora.decompose()
        elif not ancora.get("href") or not texto.startswith("("):
            ancora.unwrap()
    for paragrafo in sopa.find_all("p"):
        if _rubrica_em_negrito(paragrafo):
            paragrafo["align"] = "center"
    for pedaco in sopa.find_all(string=_ASPAS_ANTES_DO_PONTO):
        if isinstance(pedaco, NavigableString):
            pedaco.replace_with(_ASPAS_ANTES_DO_PONTO.sub(r"\2\1", str(pedaco)))
    return str(sopa)


def ler_planalto(bruto: bytes, articulado: Articulado = "norma") -> ResultadoParse:
    """Os Dispositivos da página compilada do Planalto, com os ids do LexML.

    Um Dispositivo que sobra só com o rótulo e a pontuação ("III - <strike>...</strike>;") teve
    o texto todo riscado: não vige.
    """
    resultado = ler_html(limpar(decodificar(bruto)), articulado)
    for dispositivo in resultado.dispositivos:
        if (
            dispositivo.tipo is not TipoDispositivo.ARTIGO
            and dispositivo.situacao is Situacao.VIGENTE
            and not any(c.isalnum() for c in dispositivo.texto_vigente)
        ):
            dispositivo.situacao = Situacao.REVOGADO
            dispositivo.texto_vigente = ""
    return resultado
