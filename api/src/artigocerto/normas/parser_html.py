"""Lê o texto vigente em HTML de uma Norma não estruturada do normas.leg.br.

O HTML é um documento Word convertido (Aspose): um `<p>` por Dispositivo, sem ids, e o tipo
de cada parágrafo só aparece no rótulo do próprio texto ("Art. 49.", "Parágrafo único.",
"IX -", "a)"). Títulos, capítulos e seções viram contexto, não Dispositivos.
"""

import re
from dataclasses import dataclass, field

from bs4 import BeautifulSoup

from artigocerto.normas.modelos import Dispositivo, Situacao, TipoDispositivo

_ORDINAL = r"[º°o]"
_ARTIGO = re.compile(
    rf"^(?P<rot>Art\.?\s*(?P<num>\d+(?:\.\d{{3}})*)(?P<letra_colada>[A-Z])?(?![a-z])\s*"
    rf"{_ORDINAL}?(?:\s*-\s*(?P<letra>[A-Z])\b)?\s*(?:[.\-–]\s*)?)(?P<resto>.*)$"
)
_PARAGRAFO_UNICO = re.compile(r"^(?P<rot>Par[áa]grafo\s+[úu]nico\.?\s*[-–]?\s*)(?P<resto>.*)$")
_PARAGRAFO = re.compile(
    rf"^(?P<rot>§\s*(?P<num>\d+)\s*{_ORDINAL}?(?:\s*-\s*(?P<letra>[A-Z])\b)?\.?\s*[-–]?\s*)"
    r"(?P<resto>.*)$"
)
_INCISO = re.compile(
    r"^(?P<rot>(?P<num>[IVXLCDM]+)(?:\s*-\s*(?P<letra>[A-Z]))?\s*[-–—]\s*)(?P<resto>.*)$"
)
_ALINEA = re.compile(r"^(?P<rot>(?P<letra>[a-z])\)\s*)(?P<resto>.*)$")
_ITEM = re.compile(r"^(?P<rot>(?P<num>\d+)[.)]\s*[-–]?\s*)(?P<resto>.*)$")

_NIVEIS = ["parte", "livro", "titulo", "capitulo", "secao", "subsecao"]
_HIERARQUIA = re.compile(
    r"^(?P<palavra>PARTE|LIVRO|T[ÍI]TULO|CAP[ÍI]TULO|SE[ÇC][ÃA]O|SUBSE[ÇC][ÃA]O)\s+"
    r"(?P<numero>[IVXLCDM]+(?:\s*-\s*[A-Z])?|[ÚU]NIC[OA])\b\s*[-–]?\s*(?P<nome>.*)$",
    re.IGNORECASE,
)
# "Brasília, 11 de setembro de 1990; 169º da Independência..." encerra o articulado.
_FECHO = re.compile(r"^[A-ZÀ-Ú][\wÀ-ú ]+,\s*(?:em\s+)?\d{1,2}º?\s+de\s+\w+\s+de\s+\d{4}")
_PALAVRAS_DE_NOTA = re.compile(
    r"acrescid|redaç|revogad|\bvide\b|renumerad|transformad|vetad|retificad|incluíd|"
    r"suprimid|vigência|regulament|convertid|produção de efeito|alterad",
    re.IGNORECASE,
)
# "Pena - Detenção de..." nos artigos penais faz parte do Dispositivo anterior.
_PENA = re.compile(r"^Pena\s*[-–:]")
_SO_VETADO = re.compile(r"^\(?\s*vetad[oa]s?\s*\)?\s*[.;]?$", re.IGNORECASE)
_SO_REVOGADO = re.compile(r"^\(?\s*revogad[oa]s?\s*\)?\s*[.;]?$", re.IGNORECASE)
_ABRE_ASPAS = ('"', "“")
_FECHA_ASPAS = ('"', "”")


@dataclass
class ResultadoParse:
    dispositivos: list[Dispositivo]
    avisos: list[str] = field(default_factory=list)


def _texto_do_bloco(elemento: object) -> str:
    # Sem separador: palavras às vezes vêm divididas entre <span>s ("Medi" + "da").
    texto = elemento.get_text("")  # type: ignore[attr-defined]
    return " ".join(str(texto).replace("\xa0", " ").split())


def separar_notas(texto: str) -> tuple[str, list[str]]:
    """Separa as notas de alteração entre parênteses no fim do texto."""
    notas: list[str] = []
    while texto.endswith(")"):
        profundidade = 0
        inicio = -1
        for posicao in range(len(texto) - 1, -1, -1):
            if texto[posicao] == ")":
                profundidade += 1
            elif texto[posicao] == "(":
                profundidade -= 1
                if profundidade == 0:
                    inicio = posicao
                    break
        if inicio < 0:
            break
        conteudo = texto[inicio + 1 : -1].strip()
        if not _PALAVRAS_DE_NOTA.search(conteudo) or _SO_VETADO.match(conteudo):
            break
        notas.insert(0, conteudo)
        texto = texto[:inicio].rstrip()
    return texto, notas


def _fecha_citacao(texto: str) -> bool:
    sem_notas, _ = separar_notas(texto)
    sem_nr = re.sub(r"\s*\(NR\)\s*$", "", sem_notas)
    return sem_nr.endswith(_FECHA_ASPAS)


def _sufixo_letra(letra: str | None) -> str:
    return f"-{ord(letra) - ord('A') + 1}" if letra else ""


def _romano_para_int(romano: str) -> int:
    valores = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
    total = 0
    for atual, seguinte in zip(romano, [*romano[1:], ""], strict=True):
        valor = valores[atual]
        total += -valor if seguinte and valores[seguinte] > valor else valor
    return total


def _situacao(resto: str, notas: list[str]) -> Situacao:
    if _SO_VETADO.match(resto) or (not resto and any("vetad" in n.lower() for n in notas)):
        return Situacao.VETADO
    if _SO_REVOGADO.match(resto) or (not resto and any("revogad" in n.lower() for n in notas)):
        return Situacao.REVOGADO
    return Situacao.VIGENTE


class _Leitor:
    def __init__(self) -> None:
        self.dispositivos: list[Dispositivo] = []
        self.avisos: list[str] = []
        self.ids: set[str] = set()
        self.hierarquia: dict[str, tuple[str, str]] = {}
        self.nivel_sem_nome: str | None = None
        self.artigo: str | None = None
        self.caput: str | None = None
        self.paragrafo: str | None = None
        self.inciso: str | None = None
        self.alinea: str | None = None
        self.em_citacao = False
        self.ultimo_foi_dispositivo = False

    @property
    def contexto(self) -> str:
        return " › ".join(
            f"{rotulo} - {nome}" if nome else rotulo
            for nivel in _NIVEIS
            if nivel in self.hierarquia
            for rotulo, nome in [self.hierarquia[nivel]]
        )

    def _novo_id(self, id_local: str) -> str:
        if id_local not in self.ids:
            self.ids.add(id_local)
            return id_local
        contador = 2
        while f"{id_local}_dup{contador}" in self.ids:
            contador += 1
        self.avisos.append(f"id repetido: {id_local}")
        self.ids.add(f"{id_local}_dup{contador}")
        return f"{id_local}_dup{contador}"

    def _adicionar(
        self,
        id_local: str,
        tipo: TipoDispositivo,
        rotulo: str,
        resto: str,
        notas: list[str],
        pai: str | None,
    ) -> str:
        id_local = self._novo_id(id_local)
        self.dispositivos.append(
            Dispositivo(
                id_local=id_local,
                tipo=tipo,
                rotulo=rotulo,
                texto_vigente=resto,
                situacao=_situacao(resto, notas),
                ordem=len(self.dispositivos) + 1,
                contexto=self.contexto,
                pai=pai,
                artigo=self.artigo,
                notas_alteracao=notas,
            )
        )
        return id_local

    def _continuar_ultimo(self, texto: str) -> None:
        if self.dispositivos:
            ultimo = self.dispositivos[-1]
            ultimo.texto_vigente = f"{ultimo.texto_vigente}\n{texto}".strip()

    def hierarquia_ou_nome(self, texto: str) -> bool:
        correspondencia = _HIERARQUIA.match(texto)
        if correspondencia:
            palavra = correspondencia["palavra"].upper()
            nivel = {
                "PARTE": "parte",
                "LIVRO": "livro",
                "TÍTULO": "titulo",
                "TITULO": "titulo",
                "CAPÍTULO": "capitulo",
                "CAPITULO": "capitulo",
            }.get(palavra, "subsecao" if palavra.startswith("SUB") else "secao")
            for mais_fundo in _NIVEIS[_NIVEIS.index(nivel) :]:
                self.hierarquia.pop(mais_fundo, None)
            nome, _ = separar_notas(correspondencia["nome"].strip())
            rotulo = f"{correspondencia['palavra']} {correspondencia['numero']}"
            self.hierarquia[nivel] = (rotulo, nome)
            self.nivel_sem_nome = None if nome else nivel
            return True
        if self.nivel_sem_nome and not self._e_dispositivo(texto):
            rotulo, _ = self.hierarquia[self.nivel_sem_nome]
            nome, _ = separar_notas(texto)
            self.hierarquia[self.nivel_sem_nome] = (rotulo, nome)
            self.nivel_sem_nome = None
            return True
        return False

    def _e_dispositivo(self, texto: str) -> bool:
        return any(
            padrao.match(texto)
            for padrao in (_ARTIGO, _PARAGRAFO_UNICO, _PARAGRAFO, _INCISO, _ALINEA)
        )

    def citacao(self, texto: str) -> bool:
        """Texto de outra lei entre aspas (ex.: CDC arts. 110 a 117) continua o Dispositivo."""
        if self.em_citacao:
            self._continuar_ultimo(texto)
            self.em_citacao = not _fecha_citacao(texto)
            return True
        if texto.startswith(_ABRE_ASPAS):
            self._continuar_ultimo(texto)
            self.em_citacao = not _fecha_citacao(texto)
            return True
        return False

    def dispositivo(self, texto: str) -> bool:
        texto_sem_notas, notas = separar_notas(texto)

        if m := _ARTIGO.match(texto_sem_notas):
            letra = m["letra"] or m["letra_colada"]
            numero = m["num"].replace(".", "")
            self.paragrafo = self.inciso = self.alinea = None
            self.artigo = None
            artigo = self._adicionar(
                f"art{numero}{_sufixo_letra(letra)}",
                TipoDispositivo.ARTIGO,
                m["rot"].strip(),
                "",
                [],
                None,
            )
            self.artigo = artigo
            self.dispositivos[-1].artigo = artigo
            self.caput = self._adicionar(
                f"{artigo}_cpt", TipoDispositivo.CAPUT, "caput", m["resto"], notas, artigo
            )
            return True
        if self.artigo is None:
            return False

        if m := _PARAGRAFO_UNICO.match(texto_sem_notas):
            self.inciso = self.alinea = None
            self.paragrafo = self._adicionar(
                f"{self.artigo}_par1u",
                TipoDispositivo.PARAGRAFO,
                m["rot"].strip(),
                m["resto"],
                notas,
                self.artigo,
            )
            return True
        if m := _PARAGRAFO.match(texto_sem_notas):
            self.inciso = self.alinea = None
            self.paragrafo = self._adicionar(
                f"{self.artigo}_par{m['num']}{_sufixo_letra(m['letra'])}",
                TipoDispositivo.PARAGRAFO,
                m["rot"].strip(),
                m["resto"],
                notas,
                self.artigo,
            )
            return True
        if m := _INCISO.match(texto_sem_notas):
            self.alinea = None
            pai = self.paragrafo or self.caput
            numero = _romano_para_int(m["num"])
            self.inciso = self._adicionar(
                f"{pai}_inc{numero}{_sufixo_letra(m['letra'])}",
                TipoDispositivo.INCISO,
                m["rot"].strip(),
                m["resto"],
                notas,
                pai,
            )
            return True
        if m := _ALINEA.match(texto_sem_notas):
            pai = self.inciso or self.paragrafo or self.caput
            self.alinea = self._adicionar(
                f"{pai}_ali{ord(m['letra']) - ord('a') + 1}",
                TipoDispositivo.ALINEA,
                m["rot"].strip(),
                m["resto"],
                notas,
                pai,
            )
            return True
        if self.alinea and (m := _ITEM.match(texto_sem_notas)):
            self._adicionar(
                f"{self.alinea}_ite{m['num']}",
                TipoDispositivo.ITEM,
                m["rot"].strip(),
                m["resto"],
                notas,
                self.alinea,
            )
            return True
        return False


def ler_html(html: str) -> ResultadoParse:
    sopa = BeautifulSoup(html, "html.parser")
    leitor = _Leitor()
    for elemento in sopa.find_all(["p", "h1", "h2", "h3", "h4", "h5", "h6"]):
        texto = _texto_do_bloco(elemento)
        if not texto:
            continue
        if leitor.artigo is not None and not leitor.em_citacao and _FECHO.match(texto):
            break
        if leitor.artigo is not None and leitor.citacao(texto):
            continue
        if leitor.hierarquia_ou_nome(texto):
            leitor.ultimo_foi_dispositivo = False
            continue
        if leitor.dispositivo(texto):
            leitor.ultimo_foi_dispositivo = True
            continue
        if leitor.artigo is None:
            continue
        texto_sem_notas, notas = separar_notas(texto)
        if not texto_sem_notas:
            # Nota solta, ex.: "(Capítulo acrescido pela Lei ...)" logo abaixo de um título.
            if leitor.ultimo_foi_dispositivo:
                leitor.dispositivos[-1].notas_alteracao.extend(notas)
            continue
        if not _PENA.match(texto):
            leitor.avisos.append(f"parágrafo sem rótulo anexado ao anterior: {texto[:80]}")
        leitor._continuar_ultimo(texto)

    _realocar_notas(leitor.dispositivos)
    _situacao_dos_artigos(leitor.dispositivos)
    return ResultadoParse(leitor.dispositivos, leitor.avisos)


_NOTA_DE_ARTIGO = re.compile(r"^artigo\b", re.IGNORECASE)
_NOTA_DE_DIVISAO = re.compile(
    r"^(parte|livro|t[íi]tulo|cap[íi]tulo|se[çc][ãa]o|subse[çc][ãa]o)\b", re.I
)


def _realocar_notas(dispositivos: list[Dispositivo]) -> None:
    """A fonte põe "(Artigo acrescido...)" no fim do último parágrafo do artigo; a nota é do artigo.

    Notas de títulos e capítulos ("(Capítulo acrescido...)") não pertencem a nenhum Dispositivo.
    """
    por_id = {d.id_local: d for d in dispositivos}
    for dispositivo in dispositivos:
        mantidas: list[str] = []
        for nota in dispositivo.notas_alteracao:
            if _NOTA_DE_DIVISAO.match(nota):
                continue
            artigo = por_id.get(dispositivo.artigo or "")
            if _NOTA_DE_ARTIGO.match(nota) and artigo is not None and artigo is not dispositivo:
                artigo.notas_alteracao.append(nota)
            else:
                mantidas.append(nota)
        dispositivo.notas_alteracao = mantidas


def _situacao_dos_artigos(dispositivos: list[Dispositivo]) -> None:
    """Um artigo é vigente se algum Dispositivo dele for; senão herda a situação do caput."""
    por_artigo: dict[str, list[Dispositivo]] = {}
    for dispositivo in dispositivos:
        if dispositivo.tipo is not TipoDispositivo.ARTIGO and dispositivo.artigo:
            por_artigo.setdefault(dispositivo.artigo, []).append(dispositivo)
    for dispositivo in dispositivos:
        if dispositivo.tipo is TipoDispositivo.ARTIGO:
            filhos = por_artigo.get(dispositivo.id_local, [])
            if any(f.situacao is Situacao.VIGENTE for f in filhos):
                dispositivo.situacao = Situacao.VIGENTE
            elif filhos:
                dispositivo.situacao = filhos[0].situacao
