"""Lê o texto vigente em HTML de uma Norma não estruturada do normas.leg.br.

O HTML é um documento Word convertido (Aspose): um `<p>` por Dispositivo, sem ids, e o tipo
de cada parágrafo só aparece no rótulo do próprio texto ("Art. 49.", "Parágrafo único.",
"IX -", "a)"). Títulos, capítulos e seções viram contexto, não Dispositivos. As Notas de
alteração vêm em itálico ou como link no fim do parágrafo.
"""

import re
import unicodedata
from dataclasses import dataclass
from typing import Literal

from bs4 import BeautifulSoup
from bs4.element import NavigableString, Tag

from artigocerto.normas.modelos import Dispositivo, ResultadoParse, Situacao, TipoDispositivo
from artigocerto.normas.situacao import consolidar_situacao_dos_artigos

# Ordinal do número: "1º", "1°" ou "1o" (o "o" só quando não começa uma palavra).
_ORDINAL = r"(?:[º°]|o(?![a-zà-ú]))"
# Letra de dispositivo acrescido: "42-A", "1º-B", "I-A". Colada no hífen: em "Art. 2º - A
# empresa", o "A" é artigo definido do texto, não letra do rótulo. Separada por espaço só quando
# o ponto do rótulo vem logo depois ("Art. 17- A.", na Lei dos Planos de Saúde).
_LETRA = r"(?:-(?:(?P<letra>[A-Z])(?![a-zà-ú])|\s+(?P<letra_espacada>[A-Z])(?=\.)))"
_ARTIGO = re.compile(
    rf"^(?P<rot>Art\.?\s*(?P<num>\d+(?:\.\d{{3}})*)(?:(?P<letra_colada>[A-Z])(?![a-zà-ú]))?"
    rf"\s*{_ORDINAL}?{_LETRA}?\s*(?:[.\-–]\s*)?)(?P<resto>.*)$"
)
_PARAGRAFO_UNICO = re.compile(r"^(?P<rot>Par[áa]grafo\s+[úu]nico\.?\s*[-–]?\s*)(?P<resto>.*)$")
# "§ lº", com a letra l no lugar do algarismo 1, é erro de digitação da fonte (CLT, art. 682).
_PARAGRAFO = re.compile(
    rf"^(?P<rot>§\s*(?P<num>\d+|l(?=[º°]))\s*{_ORDINAL}?{_LETRA}?\.?\s*(?:[-–]\s*)?)"
    r"(?P<resto>.*)$"
)
# "Arts. 22 a 24. (Revogados pelo Decreto-Lei nº 926...)": vários artigos sem texto numa linha só.
_INTERVALO = re.compile(r"^Arts\.\s*(?P<de>\d+)\s*a\s*(?P<ate>\d+)\s*\.?$")
_INCISO = re.compile(rf"^(?P<rot>(?P<num>[IVXLCDM]+){_LETRA}?\s*[-–—]\s*)(?P<resto>.*)$")
_ALINEA = re.compile(r"^(?P<rot>(?P<letra>[a-z])\)\s*)(?P<resto>.*)$")
# "1." e "1)", e também "1 - bicicleta" (Código de Trânsito, art. 96).
_ITEM = re.compile(r"^(?P<rot>(?P<num>\d+)(?:[.)]\s*[-–]?|\s*[-–])\s*)(?P<resto>.*)$")

# "rubrica": título sem rótulo, como o nome do crime acima de um artigo penal ou "DISPOSIÇÕES
# FINAIS E TRANSITÓRIAS"; fica abaixo de todos os níveis numerados.
_NIVEIS = ["parte", "livro", "titulo", "capitulo", "secao", "subsecao", "rubrica"]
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
    r"produ[çc][ãa]o de efeito|suprimid|renumerad|transformad|convertid|declarad|denomina|"
    r"pena|para vig[êe]ncia|infra[çc][ãa]o|natureza|gradua[çc][ãa]o|medida administrativa)",
    re.IGNORECASE,
)
_PALAVRAS_DE_NOTA = re.compile(
    r"acrescid|redaç|revogad|\bvide\b|renumerad|transformad|vetad|retificad|incluíd|"
    r"suprimid|vigência|regulament|convertid|produção de efeito|alterad|substituíd|"
    r"inconstitucional|atualizad|recepcionad",
    re.IGNORECASE,
)
# "(VETADO na Lei nº 14.599, de 19/6/2023); e" (Código de Trânsito, art. 148-A, § 5º, I): o veto
# de um Dispositivo que outra lei tentou acrescentar.
_SO_VETADO = re.compile(
    r"^\(?\s*(vetad[oa]s?(?:\s+n[ao]s?\s+[^)]*)?)\s*\)?\s*[.;]?(?:\s*(?:e|ou))?$", re.IGNORECASE
)
_SO_REVOGADO = re.compile(r"^\(?\s*(revogad[oa]s?)\s*\)?\s*[.;]?$", re.IGNORECASE)
_SITUACAO_POR_NOTA = [
    (re.compile(r"vetad", re.IGNORECASE), Situacao.VETADO),
    # Sem texto e com uma destas notas, o Dispositivo não vige: medida provisória que caducou
    # ("prazo de vigência encerrado") e Dispositivo declarado inconstitucional pelo STF também.
    (
        re.compile(
            r"revogad|transformad|renumerad|suprimid|vigência encerrad|inconstitucional|"
            r"n[ãa]o recepcionad",
            re.IGNORECASE,
        ),
        Situacao.REVOGADO,
    ),
]
# Nota sobre o Dispositivo inteiro que o tira de vigência mesmo com o texto na fonte: medida
# provisória que caducou ou não foi mantida na conversão, e declaração de inconstitucionalidade.
# Só quando a nota fala do Dispositivo ("Artigo declarado inconstitucional"), não de uma
# expressão dele ("Expressão 'x' declarada inconstitucional").
# Só quando o Dispositivo foi acrescido pela MP: "redação dada pela MP X, não mantida" quer dizer
# que vale a redação anterior, que é a que a fonte mostra.
_NAO_VIGE = re.compile(
    r"^[“\"]?(?:caput|artigo|par[áa]grafo|inciso|al[íi]nea|item|dispositivo)\b"
    r"(?:.*\b(?:acrescid|inclu[íi]d)[oa]s?\b.*(?:vig[êe]ncia encerrad|n[ãa]o mantid)"
    r"|.*declarad[oa]s?\s+(?:inconstitucional|n[ãa]o recepcionad))",
    re.IGNORECASE,
)
# A nota sobre o artigo inteiro ("Artigo declarado inconstitucional") pode vir no fim de qualquer
# parágrafo dele; vale para o artigo todo, depois de `_realocar_notas`.
_DO_ARTIGO = re.compile(r"^[“\"]?artigo\b", re.IGNORECASE)
# Linha colada no nome de um título que abre outro título, e não continua o nome.
_NOVO_TITULO = re.compile(r"^(?:disposi[çc]|d[oa]s?\s)", re.IGNORECASE)
# Nota sem parêntese de fechamento só vale se citar a Norma (data ou número).
_CITA_NORMA = re.compile(r"\d{1,2}/\d{1,2}/\d{4}|n[ºo°]\s*\d")
_PROFUNDIDADE = {
    TipoDispositivo.ARTIGO: 0,
    TipoDispositivo.PARAGRAFO: 1,
    TipoDispositivo.INCISO: 2,
    TipoDispositivo.ALINEA: 3,
    TipoDispositivo.ITEM: 4,
}
# "Pena - Detenção de..." e "Medida Administrativa - interdição..." (ECA) nos artigos penais, e
# "Infração - grave;", "Penalidade - multa;" e "Medida administrativa - remoção do veículo." nas
# infrações do Código de Trânsito, fazem parte do Dispositivo anterior.
_PENA = re.compile(
    r"^(?:(?:Penas?|Infra[çc][ãa]o|Penalidade|Medida [Aa]dministrativa)\s*[-–:]"
    r"|Medida administrativa\s+[a-z])"
)
_PONTUACAO = re.compile(r"^[\s.;,:]*$")
_ABRE_ASPAS = ('"', "“")
_FECHA_ASPAS = ('"', "”")


Articulado = Literal["norma", "anexo"]
"""Onde está o texto a citar: no articulado da própria Norma ou no anexo que ela aprova, depois
da assinatura (a CLT é o anexo do Decreto-Lei 5.452)."""


class AnexoAusente(Exception):
    """A Norma marcada `articulado: anexo` não tem artigos depois do fecho."""


@dataclass
class _Bloco:
    texto: str
    notas: list[str]
    centralizado: bool = False


def _normalizar(texto: str) -> str:
    # O hífen invisível (U+00AD) às vezes vem antes do rótulo: "­­­I - na admissão" (CLT, art. 168).
    return " ".join(texto.replace("\xa0", " ").replace("\xad", "").split())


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
        # A fonte às vezes fecha uma nota com "))" (Lei dos Planos de Saúde, art. 17, § 3º).
        if sem_pontuacao.endswith("))") and sem_pontuacao.count(")") > sem_pontuacao.count("("):
            sem_pontuacao = sem_pontuacao[:-1]
        if not sem_pontuacao.endswith(")"):
            # ...e às vezes não fecha: "(“Caput” do parágrafo acrescido pela Lei nº 11.718, de
            # 20/6/2008" (Lei 8.213, art. 11, § 9º).
            abre = sem_pontuacao.rfind("(")
            conteudo = sem_pontuacao[abre + 1 :].strip()
            if (
                abre != -1
                and ")" not in conteudo
                and _parece_nota(conteudo)
                and _CITA_NORMA.search(conteudo)
            ):
                notas.insert(0, conteudo)
                texto = sem_pontuacao[:abre].rstrip()
                continue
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


def _centralizado(elemento: Tag) -> bool:
    estilo = str(elemento.get("style", "")).replace(" ", "").lower()
    return "text-align:center" in estilo or str(elemento.get("align", "")).lower() == "center"


def _em_caixa_alta(texto: str) -> bool:
    letras = [c for c in texto if c.isalpha()]
    return len(letras) >= 3 and all(c.isupper() for c in letras)


def _letra(m: re.Match[str]) -> str | None:
    return m["letra"] or m["letra_espacada"]


def _rotulo(m: re.Match[str]) -> str:
    # "Art. 17- A." vira "Art. 17-A.", como no Planalto.
    return re.sub(r"-\s+(?=[A-Z]\.)", "-", m["rot"].strip())


def _inicio_das_notas(pedacos: list[tuple[str, bool]]) -> int:
    """Onde começa a região das Notas de alteração no fim do parágrafo (`len(pedacos)` se não há).

    A região são os trechos marcados (itálico ou link) do fim, com a pontuação sem marcação entre
    eles: uma nota pode ocupar vários trechos ("(Parágrafo acrescido pela Medida Provisória nº
    767, de 6/1/2017," e "convertida na Lei nº 13.457, de 26/6/2017)", dois links), e por isso a
    região é julgada inteira. Mas o trecho marcado que abre a região precisa ter, ele mesmo,
    palavra de nota (`_PALAVRAS_DE_NOTA`). O
    itálico não é exclusivo das notas: em "...referidas no *caput*. *(Parágrafo acrescido...)*",
    o "caput" é texto do Dispositivo. Sem essa exigência, a região inteira começava com "caput",
    citava "acrescido" e passava por uma nota só, cortando o Texto vigente (#90).
    """
    inicio = len(pedacos)
    for indice in range(len(pedacos) - 1, -1, -1):
        texto, marcado = pedacos[indice]
        if not (marcado or _PONTUACAO.match(texto)):
            break
        inicio = indice
    while inicio < len(pedacos):
        # A pontuação antes do primeiro trecho marcado fica no texto ("...no caput." e ";").
        while inicio < len(pedacos) and not pedacos[inicio][1]:
            inicio += 1
        fim = inicio
        while fim < len(pedacos) and pedacos[fim][1]:
            fim += 1
        if _PALAVRAS_DE_NOTA.search("".join(t for t, _ in pedacos[inicio:fim])):
            break
        inicio = fim
    return inicio


def _ler_bloco(elemento: Tag) -> _Bloco:
    # Juntar sem separador: palavras às vezes vêm divididas entre <span>s ("Medi" + "da").
    pedacos = [
        (str(t), _marcado_como_nota(t, elemento))
        for t in elemento.find_all(string=True)
        if isinstance(t, NavigableString)
    ]
    inicio_da_regiao = _inicio_das_notas(pedacos)
    regiao = _normalizar("".join(t for t, _ in pedacos[inicio_da_regiao:]))
    notas = _notas_validas(regiao) if regiao.strip(" .;,:") else None
    centralizado = _centralizado(elemento)
    if notas is None:
        texto, notas = separar_notas(_normalizar("".join(t for t, _ in pedacos)))
        return _Bloco(texto, notas, centralizado)
    texto = _normalizar("".join(t for t, _ in pedacos[:inicio_da_regiao]))
    texto, notas_em_texto = separar_notas(texto)
    return _Bloco(texto, notas_em_texto + notas, centralizado)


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
    if any(_NAO_VIGE.match(nota) and not _DO_ARTIGO.match(nota) for nota in notas):
        return "", notas, Situacao.REVOGADO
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
        # Nível cujo nome ainda pode continuar na próxima linha (nomes longos ocupam vários
        # parágrafos centralizados seguidos). Uma linha em branco ou outro bloco encerra o nome.
        self.titulo_em_aberto: str | None = None
        self.linha_de_tabela: Tag | None = None
        # Já houve algum artigo, mesmo um marcador ignorado: liga a detecção do fecho.
        self.viu_artigo = False
        # Nível de um marcador sem texto ignorado: os filhos dele também ficam de fora.
        self.pulado: TipoDispositivo | None = None
        # Rubrica em letras normais (ex.: nome do crime) vale só para o artigo seguinte.
        self.rubrica_de_um_artigo = False
        self.rubrica_usada = False
        # Posição do fecho na lista de elementos, se houver: o anexo começa logo depois.
        self.fecho: int | None = None

    def ler(self, elementos: list[Tag]) -> ResultadoParse:
        for posicao, elemento in enumerate(elementos):
            if (linha := elemento.find_parent("tr")) is not None:
                if self._linha_de_tabela(linha):
                    self.fecho = posicao
                    self._avisar_artigos_depois_do_fecho(elementos[posicao + 1 :])
                    break
                continue
            bloco = _ler_bloco(elemento)
            if not bloco.texto and not bloco.notas:
                self.titulo_em_aberto = None
                continue
            if self._fecho(bloco.texto):
                self.fecho = posicao
                self._avisar_artigos_depois_do_fecho(elementos[posicao + 1 :])
                break
            self._processar(bloco)
        _realocar_notas(self.dispositivos)
        _artigos_fora_de_vigencia(self.dispositivos)
        consolidar_situacao_dos_artigos(self.dispositivos)
        # Ex.: Código de Trânsito, art. 159, § 11: só a nota, sem o texto que o Planalto traz.
        self.avisos.extend(
            f"{d.rotulo} ({d.id_local}) vigente e sem texto na fonte"
            for d in self.dispositivos
            if d.situacao is Situacao.VIGENTE
            and not d.texto_vigente
            and d.tipo is not TipoDispositivo.ARTIGO
        )
        return ResultadoParse(self.dispositivos, self.avisos)

    def _avisar_artigos_depois_do_fecho(self, restantes: list[Tag]) -> None:
        # Ex.: a CLT é o anexo do Decreto-Lei 5.452; o articulado dela vem depois da assinatura.
        artigos = sum(1 for e in restantes if _ARTIGO.match(_ler_bloco(e).texto))
        if artigos:
            self.avisos.append(
                f"{artigos} artigos depois do fecho foram ignorados (anexo?); "
                "esta Norma precisa de tratamento próprio"
            )

    def _fecho(self, texto: str) -> bool:
        return self.viu_artigo and not self.em_citacao and bool(_FECHO.match(texto))

    def _linha_de_tabela(self, linha: Tag) -> bool:
        """Cada linha de uma tabela (ex.: carência no art. 142 da Lei 8.213) vira uma linha do
        texto do Dispositivo, com as células separadas por " | ". Devolve True se a linha é o
        fecho (a assinatura às vezes vem numa tabela)."""
        if linha is self.linha_de_tabela:
            return False
        self.linha_de_tabela = linha
        # Linha que contém outra tabela: as linhas de dentro entram sozinhas.
        if linha.find("table") is not None:
            return False
        celulas = [_normalizar(c.get_text()) for c in linha.find_all(["td", "th"], recursive=False)]
        texto = " | ".join(celula for celula in celulas if celula)
        if not texto:
            return False
        if self._fecho(texto):
            return True
        if self.artigo is not None and self.pulado is None:
            self._continuar_ultimo(_Bloco(texto, []))
        elif self.viu_artigo:
            self.avisos.append(
                f"linha de tabela fora de um Dispositivo ficou de fora: {texto[:80]}"
            )
        return False

    def _processar(self, bloco: _Bloco) -> None:
        if self.artigo is not None and self._citacao(bloco):
            return
        em_aberto, self.titulo_em_aberto = self.titulo_em_aberto, None
        if self._hierarquia_ou_nome(bloco):
            self.ultimo_foi_dispositivo = False
            return
        if self._dispositivo(bloco):
            self.ultimo_foi_dispositivo = True
            return
        if self._titulo_sem_rotulo(bloco, em_aberto):
            self.ultimo_foi_dispositivo = False
            return
        if self.pulado is not None:
            if bloco.texto:
                self.avisos.append(
                    f"texto de um marcador sem texto ficou de fora: {bloco.texto[:80]}"
                )
            return
        if self.artigo is None:
            return
        if not bloco.texto:
            # Nota solta, ex.: "(Capítulo acrescido pela Lei ...)" logo abaixo de um título.
            if self.ultimo_foi_dispositivo:
                self.dispositivos[-1].notas_alteracao.extend(bloco.notas)
            return
        if self._frase_partida(bloco):
            return
        if not _PENA.match(bloco.texto):
            self.avisos.append(f"parágrafo sem rótulo anexado ao anterior: {bloco.texto[:80]}")
        self._continuar_ultimo(bloco)

    def _frase_partida(self, bloco: _Bloco) -> bool:
        """A fonte às vezes parte uma frase em dois parágrafos (CLT, art. 791-A: "...15% (quinze
        por" + "cento) sobre o valor..."). O Dispositivo anterior termina sem pontuação e o
        parágrafo seguinte começa em minúscula: é a mesma frase, junta com espaço."""
        if not self.dispositivos or not bloco.texto[:1].islower():
            return False
        ultimo = self.dispositivos[-1]
        if not ultimo.texto_vigente or ultimo.texto_vigente[-1] in '.;:!?)"”':
            return False
        ultimo.texto_vigente = f"{ultimo.texto_vigente} {bloco.texto}"
        ultimo.notas_alteracao.extend(bloco.notas)
        return True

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
            self.titulo_em_aberto = nivel if nome else None
            return True
        if self.nivel_sem_nome and bloco.texto and not self._e_dispositivo(bloco.texto):
            rotulo, _ = self.hierarquia[self.nivel_sem_nome]
            self.hierarquia[self.nivel_sem_nome] = (rotulo, bloco.texto)
            self.titulo_em_aberto = self.nivel_sem_nome
            self.nivel_sem_nome = None
            return True
        return False

    def _titulo_sem_rotulo(self, bloco: _Bloco, em_aberto: str | None) -> bool:
        """Texto centralizado ou todo em caixa alta nunca é texto de Dispositivo.

        Colado no nome de um título, continua esse nome ("Da Infiltração de Agentes de Polícia
        para" + "a Investigação de Crimes..."). Depois de uma linha em branco ou de outro bloco,
        é uma rubrica: um título sem rótulo, que entra no contexto.
        """
        if not bloco.texto:
            return False
        destaque = bloco.centralizado or _em_caixa_alta(bloco.texto)
        # Sem destaque, só continua um nome ainda aberto: texto de artigo nunca vem colado no nome
        # de um título sem o rótulo "Art.".
        if not destaque and em_aberto is None:
            return False
        # Antes do primeiro título, linhas assim são a epígrafe e a ementa da Norma.
        if self.artigo is None and not self.hierarquia:
            return False
        if em_aberto is not None and (not destaque or not _NOVO_TITULO.match(bloco.texto)):
            rotulo, nome = self.hierarquia[em_aberto]
            if nome:
                self.hierarquia[em_aberto] = (rotulo, f"{nome} {bloco.texto}")
            else:
                self.hierarquia[em_aberto] = (f"{rotulo} {bloco.texto}", "")
            self.titulo_em_aberto = em_aberto
            return True
        if self.artigo is not None:
            self.avisos.append(f"título sem rótulo virou contexto: {bloco.texto[:80]}")
        self.hierarquia.pop("rubrica", None)
        self.hierarquia["rubrica"] = (bloco.texto, "")
        self.rubrica_de_um_artigo = not _em_caixa_alta(bloco.texto)
        self.rubrica_usada = False
        self.titulo_em_aberto = "rubrica"
        return True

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

    def _marcador_sem_texto(self, m: re.Match[str], notas: list[str]) -> bool:
        """ "Art. 73-A. (Vide Lei nº 15.371, de 31/3/2026)": marca de Dispositivo de uma lei que
        ainda não vigora. Não há texto para citar, e o número pode colidir com outro Dispositivo
        de mesmo número, já vigente. Fica de fora, com aviso."""
        if m["resto"].strip() or not notas or not all(n.lower().startswith("vide") for n in notas):
            return False
        nota = "; ".join(notas)
        self.avisos.append(f"{_rotulo(m)} sem texto, só com '{nota}': ficou de fora")
        return True

    def _tipo_do_rotulo(self, texto: str) -> tuple[TipoDispositivo, re.Match[str]] | None:
        if m := _ARTIGO.match(texto):
            return TipoDispositivo.ARTIGO, m
        for padrao, tipo in (
            (_PARAGRAFO_UNICO, TipoDispositivo.PARAGRAFO),
            (_PARAGRAFO, TipoDispositivo.PARAGRAFO),
            (_INCISO, TipoDispositivo.INCISO),
            (_ALINEA, TipoDispositivo.ALINEA),
        ):
            if m := padrao.match(texto):
                return tipo, m
        if self.alinea and (m := _ITEM.match(texto)):
            return TipoDispositivo.ITEM, m
        return None

    def _pular(self, texto: str, notas: list[str]) -> bool:
        """Marcadores sem texto ("§ 6º (Vide Lei nº ...)") e tudo o que vem dentro deles."""
        achado = self._tipo_do_rotulo(texto)
        if achado is None:
            return False
        tipo, m = achado
        if tipo is TipoDispositivo.ARTIGO:
            self.viu_artigo = True
        if self.pulado is not None:
            if _PROFUNDIDADE[tipo] > _PROFUNDIDADE[self.pulado]:
                self.avisos.append(f"{_rotulo(m)} dentro de um marcador sem texto: ficou de fora")
                return True
            self.pulado = None
        if not self._marcador_sem_texto(m, notas):
            return False
        self.pulado = tipo
        if tipo is TipoDispositivo.ARTIGO:
            self.artigo = None
        if _PROFUNDIDADE[tipo] <= _PROFUNDIDADE[TipoDispositivo.PARAGRAFO]:
            self.paragrafo = None
        if _PROFUNDIDADE[tipo] <= _PROFUNDIDADE[TipoDispositivo.INCISO]:
            self.inciso = None
        self.alinea = None
        return True

    def _usar_rubrica(self) -> None:
        """Rubrica em letras normais vale só para o artigo seguinte: sai no segundo."""
        if "rubrica" in self.hierarquia:
            if self.rubrica_de_um_artigo and self.rubrica_usada:
                self.hierarquia.pop("rubrica")
            self.rubrica_usada = True

    def _intervalo(self, bloco: _Bloco) -> bool:
        """ "Arts. 22 a 24. (Revogados ...)" vira os arts. 22, 23 e 24, cada um com a nota e sem
        texto, como se a fonte tivesse uma linha para cada."""
        m = _INTERVALO.match(bloco.texto)
        if not m or not bloco.notas or int(m["de"]) >= int(m["ate"]):
            return False
        self.viu_artigo = True
        self.pulado = None
        for numero in range(int(m["de"]), int(m["ate"]) + 1):
            self._novo_artigo(f"art{numero}", f"Art. {numero}.", "", list(bloco.notas))
        return True

    def _novo_artigo(
        self, id_local: str, rotulo: str, texto_do_caput: str, notas: list[str]
    ) -> None:
        self.paragrafo = self.inciso = self.alinea = None
        self.artigo = None
        self._usar_rubrica()
        artigo = self._adicionar(id_local, TipoDispositivo.ARTIGO, rotulo, "", [], None)
        self.artigo = artigo
        self.caput = self._adicionar(
            f"{artigo}_cpt", TipoDispositivo.CAPUT, "caput", texto_do_caput, notas, artigo
        )

    def _dispositivo(self, bloco: _Bloco) -> bool:
        texto, notas = bloco.texto, bloco.notas
        if self._pular(texto, notas):
            return True
        if self._intervalo(bloco):
            return True

        if m := _ARTIGO.match(texto):
            numero = m["num"].replace(".", "")
            self._novo_artigo(
                f"art{numero}{_sufixo_letra(_letra(m) or m['letra_colada'])}",
                _rotulo(m),
                m["resto"],
                notas,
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
            numero = m["num"].replace("l", "1")
            self.paragrafo = self._adicionar(
                f"{self.artigo}_par{numero}{_sufixo_letra(_letra(m))}",
                TipoDispositivo.PARAGRAFO,
                _rotulo(m).replace(f"§ {m['num']}", f"§ {numero}"),
                m["resto"],
                notas,
                self.artigo,
            )
            return True
        if m := _INCISO.match(texto):
            self.alinea = None
            pai = self.paragrafo or self.caput
            self.inciso = self._adicionar(
                f"{pai}_inc{_romano_para_int(m['num'])}{_sufixo_letra(_letra(m))}",
                TipoDispositivo.INCISO,
                _rotulo(m),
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


def ler_html(html: str, articulado: Articulado = "norma") -> ResultadoParse:
    sopa = BeautifulSoup(html, "html.parser")
    elementos = sopa.find_all(["p", "h1", "h2", "h3", "h4", "h5", "h6"])
    leitor = _Leitor()
    resultado = leitor.ler(elementos)
    if articulado == "norma":
        return resultado
    # O articulado da própria Norma ("Fica aprovada a Consolidação...") fica de fora: o que se
    # cita é o anexo, lido do zero, com ids e contexto próprios.
    restantes = elementos[leitor.fecho + 1 :] if leitor.fecho is not None else []
    anexo = _Leitor().ler(restantes)
    if not any(d.tipo is TipoDispositivo.ARTIGO for d in anexo.dispositivos):
        raise AnexoAusente("marcada `articulado: anexo`, mas não há artigos depois do fecho")
    artigos_da_norma = sum(1 for d in resultado.dispositivos if d.tipo is TipoDispositivo.ARTIGO)
    anexo.avisos.insert(
        0, f"articulado da própria Norma ({artigos_da_norma} artigos) ignorado: lido o anexo"
    )
    return anexo


def _artigos_fora_de_vigencia(dispositivos: list[Dispositivo]) -> None:
    """ "(Artigo declarado inconstitucional ...)": o artigo inteiro sai de vigência, com todos os
    Dispositivos dele, mesmo que a nota tenha vindo no fim do último parágrafo."""
    fora = {
        d.id_local
        for d in dispositivos
        if d.tipo is TipoDispositivo.ARTIGO
        and any(_NAO_VIGE.match(n) and _DO_ARTIGO.match(n) for n in d.notas_alteracao)
    }
    for dispositivo in dispositivos:
        if dispositivo.artigo in fora:
            dispositivo.situacao = Situacao.REVOGADO
            dispositivo.texto_vigente = ""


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
