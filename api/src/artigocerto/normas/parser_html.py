"""Lê o texto vigente em HTML de uma Norma não estruturada do normas.leg.br.

O HTML é um documento Word convertido (Aspose): um `<p>` por Dispositivo, sem ids, e o tipo
de cada parágrafo só aparece no rótulo do próprio texto ("Art. 49.", "Parágrafo único.",
"IX -", "a)"). Títulos, capítulos e seções viram contexto, não Dispositivos. As Notas de
alteração vêm em itálico ou como link no fim do parágrafo.
"""

import re
import unicodedata
from dataclasses import dataclass, field

from bs4 import BeautifulSoup
from bs4.element import NavigableString, Tag

from artigocerto.normas.modelos import Dispositivo, Situacao, TipoDispositivo

# Ordinal do número: "1º", "1°" ou "1o" (o "o" só quando não começa uma palavra).
_ORDINAL = r"(?:[º°]|o(?![a-zà-ú]))"
# Letra de dispositivo acrescido: "42-A", "1º-B", "I-A". Colada no hífen: em "Art. 2º - A
# empresa", o "A" é artigo definido do texto, não letra do rótulo.
_LETRA = r"(?:-(?P<letra>[A-Z])(?![a-zà-ú]))"
_ARTIGO = re.compile(
    rf"^(?P<rot>Art\.?\s*(?P<num>\d+(?:\.\d{{3}})*)(?:(?P<letra_colada>[A-Z])(?![a-zà-ú]))?"
    rf"\s*{_ORDINAL}?{_LETRA}?\s*(?:[.\-–]\s*)?)(?P<resto>.*)$"
)
_PARAGRAFO_UNICO = re.compile(r"^(?P<rot>Par[áa]grafo\s+[úu]nico\.?\s*[-–]?\s*)(?P<resto>.*)$")
_PARAGRAFO = re.compile(
    rf"^(?P<rot>§\s*(?P<num>\d+)\s*{_ORDINAL}?{_LETRA}?\.?\s*(?:[-–]\s*)?)(?P<resto>.*)$"
)
_INCISO = re.compile(rf"^(?P<rot>(?P<num>[IVXLCDM]+){_LETRA}?\s*[-–—]\s*)(?P<resto>.*)$")
_ALINEA = re.compile(r"^(?P<rot>(?P<letra>[a-z])\)\s*)(?P<resto>.*)$")
_ITEM = re.compile(r"^(?P<rot>(?P<num>\d+)[.)]\s*[-–]?\s*)(?P<resto>.*)$")

_NIVEIS = ["parte", "livro", "titulo", "capitulo", "secao", "subsecao"]
_HIERARQUIA = re.compile(
    r"^(?P<palavra>PARTE|Parte|LIVRO|Livro|T[ÍI]TULO|T[íi]tulo|CAP[ÍI]TULO|Cap[íi]tulo|"
    r"SE[ÇC][ÃA]O|Se[çc][ãa]o|SUBSE[ÇC][ÃA]O|Subse[çc][ãa]o)\s+"
    r"(?P<numero>[IVXLCDM]+(?:-[A-Z])?|[ÚU]NIC[OA]|[Úú]nic[oa])\b\s*[-–]?\s*(?P<nome>.*)$"
)
# "Brasília, 11 de setembro de 1990; 169º da Independência..." encerra o articulado.
_FECHO = re.compile(r"^[A-ZÀ-Ú][\wÀ-ú ]+,\s*(?:em\s+)?\d{1,2}º?\s+de\s+\w+\s+de\s+\d{4}")
# Como começa uma Nota de alteração ("Inciso acrescido...", "“Caput” com redação...").
_INICIO_DE_NOTA = re.compile(
    r"^[“\"]?(caput|artigo|par[áa]grafo|inciso|al[íi]nea|item|cap[íi]tulo|se[çc][ãa]o|"
    r"subse[çc][ãa]o|t[íi]tulo|livro|parte|dispositivo|express[ãa]o|primitivo|reda[çc][ãa]o|"
    r"acrescid|inclu[íi]d|revogad|vetad|vide|retificad|regulament|vig[êe]ncia|"
    r"produ[çc][ãa]o de efeito|suprimid|renumerad|transformad|convertid|declarad)",
    re.IGNORECASE,
)
_PALAVRAS_DE_NOTA = re.compile(
    r"acrescid|redaç|revogad|\bvide\b|renumerad|transformad|vetad|retificad|incluíd|"
    r"suprimid|vigência|regulament|convertid|produção de efeito|alterad",
    re.IGNORECASE,
)
_SO_VETADO = re.compile(r"^\(?\s*(vetad[oa]s?)\s*\)?\s*[.;]?$", re.IGNORECASE)
_SO_REVOGADO = re.compile(r"^\(?\s*(revogad[oa]s?)\s*\)?\s*[.;]?$", re.IGNORECASE)
_SITUACAO_POR_NOTA = [
    (re.compile(r"vetad", re.IGNORECASE), Situacao.VETADO),
    (re.compile(r"revogad|transformad|renumerad|suprimid", re.IGNORECASE), Situacao.REVOGADO),
]
# "Pena - Detenção de..." nos artigos penais faz parte do Dispositivo anterior.
_PENA = re.compile(r"^Pena\s*[-–:]")
_PONTUACAO = re.compile(r"^[\s.;,:]*$")
_ABRE_ASPAS = ('"', "“")
_FECHA_ASPAS = ('"', "”")


@dataclass
class ResultadoParse:
    dispositivos: list[Dispositivo]
    avisos: list[str] = field(default_factory=list)


@dataclass
class _Bloco:
    texto: str
    notas: list[str]


def _normalizar(texto: str) -> str:
    return " ".join(texto.replace("\xa0", " ").split())


def _sem_acento(palavra: str) -> str:
    decomposta = unicodedata.normalize("NFD", palavra.lower())
    return "".join(c for c in decomposta if not unicodedata.combining(c))


def _nivel(palavra: str) -> str | None:
    nivel = _sem_acento(palavra)
    return nivel if nivel in _NIVEIS else None


def _marcado_como_nota(texto: NavigableString, raiz: Tag) -> bool:
    """Trecho em itálico ou dentro de link: é assim que a fonte marca as Notas de alteração."""
    for ancestral in texto.parents:
        if ancestral is raiz:
            return False
        if ancestral.name == "a" or "italic" in str(ancestral.get("style", "")):
            return True
    return False


def _grupos_entre_parenteses(texto: str) -> list[str] | None:
    """'(A) (B)' → ['A', 'B']; None se o texto não for só grupos entre parênteses."""
    grupos: list[str] = []
    profundidade, inicio = 0, -1
    for posicao, caractere in enumerate(texto):
        if caractere == "(":
            if profundidade == 0:
                inicio = posicao
            profundidade += 1
        elif caractere == ")":
            profundidade -= 1
            if profundidade < 0:
                return None
            if profundidade == 0:
                grupos.append(texto[inicio + 1 : posicao].strip())
        elif profundidade == 0 and not caractere.isspace():
            return None
    return grupos if profundidade == 0 and grupos else None


def _parece_nota(texto: str) -> bool:
    # As duas condições: "caput" em itálico no fim de uma frase começa como nota, mas não é.
    return bool(_INICIO_DE_NOTA.match(texto) and _PALAVRAS_DE_NOTA.search(texto))


def _notas_validas(regiao: str) -> list[str] | None:
    regiao = regiao.rstrip(" .;,:")
    grupos = _grupos_entre_parenteses(regiao)
    if grupos is not None:
        return grupos if all(_parece_nota(g) for g in grupos) else None
    return [regiao] if _parece_nota(regiao) else None


def separar_notas(texto: str) -> tuple[str, list[str]]:
    """Separa notas entre parênteses no fim de um texto sem marcação (ex.: nome de capítulo)."""
    notas: list[str] = []
    while True:
        sem_pontuacao = texto.rstrip(" .;,:")
        if not sem_pontuacao.endswith(")"):
            break
        profundidade = 0
        for posicao in range(len(sem_pontuacao) - 1, -1, -1):
            if sem_pontuacao[posicao] == ")":
                profundidade += 1
            elif sem_pontuacao[posicao] == "(":
                profundidade -= 1
                if profundidade == 0:
                    break
        conteudo = sem_pontuacao[posicao + 1 : -1].strip()
        if profundidade != 0 or not _parece_nota(conteudo):
            break
        notas.insert(0, conteudo)
        texto = sem_pontuacao[:posicao].rstrip()
    return texto, notas


def _ler_bloco(elemento: Tag) -> _Bloco:
    # Juntar sem separador: palavras às vezes vêm divididas entre <span>s ("Medi" + "da").
    pedacos = [
        (str(t), _marcado_como_nota(t, elemento))
        for t in elemento.find_all(string=True)
        if isinstance(t, NavigableString)
    ]
    inicio_da_regiao = len(pedacos)
    for indice in range(len(pedacos) - 1, -1, -1):
        texto, marcado = pedacos[indice]
        if marcado or _PONTUACAO.match(texto):
            inicio_da_regiao = indice
        else:
            break
    regiao = _normalizar("".join(t for t, _ in pedacos[inicio_da_regiao:]))
    notas = _notas_validas(regiao) if regiao.strip(" .;,:") else None
    if notas is None:
        texto, notas = separar_notas(_normalizar("".join(t for t, _ in pedacos)))
        return _Bloco(texto, notas)
    texto = _normalizar("".join(t for t, _ in pedacos[:inicio_da_regiao]))
    texto, notas_em_texto = separar_notas(texto)
    return _Bloco(texto, notas_em_texto + notas)


def _fecha_citacao(texto: str) -> bool:
    return re.sub(r"\s*\(NR\)\s*$", "", texto).endswith(_FECHA_ASPAS)


def _numero_da_letra(letra: str) -> int:
    return ord(letra.lower()) - ord("a") + 1


def _sufixo_letra(letra: str | None) -> str:
    return f"-{_numero_da_letra(letra)}" if letra else ""


def _romano_para_int(romano: str) -> int:
    valores = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
    total = 0
    for atual, seguinte in zip(romano, [*romano[1:], ""], strict=True):
        valor = valores[atual]
        total += -valor if seguinte and valores[seguinte] > valor else valor
    return total


def _texto_e_situacao(resto: str, notas: list[str]) -> tuple[str, list[str], Situacao]:
    """'(VETADO).' e '(Revogado).' viram nota: o Texto vigente de quem não vige fica vazio."""
    for padrao in (_SO_VETADO, _SO_REVOGADO):
        if m := padrao.match(resto):
            resto, notas = "", [m.group(1), *notas]
    if not resto:
        for padrao, situacao in _SITUACAO_POR_NOTA:
            if any(padrao.search(nota) for nota in notas):
                return resto, notas, situacao
    return resto, notas, Situacao.VIGENTE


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

    def ler(self, sopa: BeautifulSoup) -> ResultadoParse:
        elementos = sopa.find_all(["p", "h1", "h2", "h3", "h4", "h5", "h6"])
        for posicao, elemento in enumerate(elementos):
            bloco = _ler_bloco(elemento)
            if not bloco.texto and not bloco.notas:
                continue
            if self.artigo is not None and not self.em_citacao and _FECHO.match(bloco.texto):
                self._avisar_artigos_depois_do_fecho(elementos[posicao + 1 :])
                break
            self._processar(bloco)
        _realocar_notas(self.dispositivos)
        _situacao_dos_artigos(self.dispositivos)
        return ResultadoParse(self.dispositivos, self.avisos)

    def _avisar_artigos_depois_do_fecho(self, restantes: list[Tag]) -> None:
        # Ex.: a CLT é o anexo do Decreto-Lei 5.452; o articulado dela vem depois da assinatura.
        artigos = sum(1 for e in restantes if _ARTIGO.match(_ler_bloco(e).texto))
        if artigos:
            self.avisos.append(
                f"{artigos} artigos depois do fecho foram ignorados (anexo?); "
                "esta Norma precisa de tratamento próprio"
            )

    def _processar(self, bloco: _Bloco) -> None:
        if self.artigo is not None and self._citacao(bloco):
            return
        if self._hierarquia_ou_nome(bloco):
            self.ultimo_foi_dispositivo = False
            return
        if self._dispositivo(bloco):
            self.ultimo_foi_dispositivo = True
            return
        if self.artigo is None:
            return
        if not bloco.texto:
            # Nota solta, ex.: "(Capítulo acrescido pela Lei ...)" logo abaixo de um título.
            if self.ultimo_foi_dispositivo:
                self.dispositivos[-1].notas_alteracao.extend(bloco.notas)
            return
        if not _PENA.match(bloco.texto):
            self.avisos.append(f"parágrafo sem rótulo anexado ao anterior: {bloco.texto[:80]}")
        self._continuar_ultimo(bloco)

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
        texto, notas, situacao = _texto_e_situacao(resto, notas)
        self.dispositivos.append(
            Dispositivo(
                id_local=id_local,
                tipo=tipo,
                rotulo=rotulo,
                texto_vigente=texto,
                situacao=situacao,
                ordem=len(self.dispositivos) + 1,
                contexto=self.contexto,
                pai=pai,
                artigo=self.artigo or id_local,
                notas_alteracao=notas,
            )
        )
        return id_local

    def _continuar_ultimo(self, bloco: _Bloco) -> None:
        if self.dispositivos:
            ultimo = self.dispositivos[-1]
            ultimo.texto_vigente = f"{ultimo.texto_vigente}\n{bloco.texto}".strip()
            ultimo.notas_alteracao.extend(bloco.notas)

    def _hierarquia_ou_nome(self, bloco: _Bloco) -> bool:
        if m := _HIERARQUIA.match(bloco.texto):
            nivel = _nivel(m["palavra"])
            assert nivel is not None
            for mais_fundo in _NIVEIS[_NIVEIS.index(nivel) :]:
                self.hierarquia.pop(mais_fundo, None)
            nome = m["nome"].strip()
            self.hierarquia[nivel] = (f"{m['palavra']} {m['numero']}", nome)
            self.nivel_sem_nome = None if nome else nivel
            return True
        if self.nivel_sem_nome and bloco.texto and not self._e_dispositivo(bloco.texto):
            rotulo, _ = self.hierarquia[self.nivel_sem_nome]
            self.hierarquia[self.nivel_sem_nome] = (rotulo, bloco.texto)
            self.nivel_sem_nome = None
            return True
        return False

    @staticmethod
    def _e_dispositivo(texto: str) -> bool:
        return any(
            padrao.match(texto)
            for padrao in (_ARTIGO, _PARAGRAFO_UNICO, _PARAGRAFO, _INCISO, _ALINEA)
        )

    def _citacao(self, bloco: _Bloco) -> bool:
        """Texto de outra lei entre aspas (ex.: CDC arts. 110 a 117) continua o Dispositivo."""
        if not self.em_citacao and not bloco.texto.startswith(_ABRE_ASPAS):
            return False
        self._continuar_ultimo(bloco)
        self.em_citacao = not _fecha_citacao(bloco.texto)
        return True

    def _dispositivo(self, bloco: _Bloco) -> bool:
        texto, notas = bloco.texto, bloco.notas

        if m := _ARTIGO.match(texto):
            self.paragrafo = self.inciso = self.alinea = None
            self.artigo = None
            numero = m["num"].replace(".", "")
            artigo = self._adicionar(
                f"art{numero}{_sufixo_letra(m['letra'] or m['letra_colada'])}",
                TipoDispositivo.ARTIGO,
                m["rot"].strip(),
                "",
                [],
                None,
            )
            self.artigo = artigo
            self.caput = self._adicionar(
                f"{artigo}_cpt", TipoDispositivo.CAPUT, "caput", m["resto"], notas, artigo
            )
            return True
        if self.artigo is None:
            return False

        if m := _PARAGRAFO_UNICO.match(texto):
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
        if m := _PARAGRAFO.match(texto):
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
        if m := _INCISO.match(texto):
            self.alinea = None
            pai = self.paragrafo or self.caput
            self.inciso = self._adicionar(
                f"{pai}_inc{_romano_para_int(m['num'])}{_sufixo_letra(m['letra'])}",
                TipoDispositivo.INCISO,
                m["rot"].strip(),
                m["resto"],
                notas,
                pai,
            )
            return True
        if m := _ALINEA.match(texto):
            pai = self.inciso or self.paragrafo or self.caput
            self.alinea = self._adicionar(
                f"{pai}_ali{_numero_da_letra(m['letra'])}",
                TipoDispositivo.ALINEA,
                m["rot"].strip(),
                m["resto"],
                notas,
                pai,
            )
            return True
        if self.alinea and (m := _ITEM.match(texto)):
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
    return _Leitor().ler(BeautifulSoup(html, "html.parser"))


def _realocar_notas(dispositivos: list[Dispositivo]) -> None:
    """A fonte põe "(Artigo acrescido...)" no fim do último parágrafo do artigo; a nota é do artigo.

    Notas de títulos e capítulos ("(Capítulo acrescido...)") não pertencem a nenhum Dispositivo.
    """
    por_id = {d.id_local: d for d in dispositivos}
    for dispositivo in dispositivos:
        mantidas: list[str] = []
        for nota in dispositivo.notas_alteracao:
            primeira_palavra = nota.split(maxsplit=1)[0] if nota else ""
            if _nivel(primeira_palavra.strip('“"')):
                continue
            artigo = por_id.get(dispositivo.artigo or "")
            eh_do_artigo = _sem_acento(primeira_palavra) == "artigo"
            if eh_do_artigo and artigo is not None and artigo is not dispositivo:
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
