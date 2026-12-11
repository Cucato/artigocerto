"""Lê uma Norma estruturada do normas.leg.br: a árvore `hasPart` do JSON-LD (ex.: LGPD).

Cada nó é um Dispositivo (ou divisão: capítulo, seção…) com o id LexML na URN e as versões em
`workExample`. A versão vigente é a última que não está marcada `NotInForce`; o tipo dela diz a
Situação, e as normas que produziram cada versão (`legislationConsolidates`) viram as Notas de
alteração.

O mesmo Dispositivo pode aparecer mais de uma vez na árvore (ex.: o art. 55-A inserido pela
MP 869, que caducou, e de novo pela Lei 13.853). A leitura tem duas passadas: primeiro junta as
cópias de cada id; depois escolhe uma por id (a vigente; em empate, a mais recente) e monta a
ordem de leitura pela árvore da cópia escolhida, com o pai sempre antes dos filhos.
"""

import re
from dataclasses import dataclass, field
from typing import Any

from bs4 import BeautifulSoup

from artigocerto.normas.modelos import Dispositivo, ResultadoParse, Situacao, TipoDispositivo
from artigocerto.normas.situacao import consolidar_situacao_dos_artigos

_TIPOS = {t.value: t for t in TipoDispositivo}
_DIVISOES = {"parte", "livro", "titulo", "subtitulo", "capitulo", "secao", "subsecao"}
# Fora do articulado (ou texto de outra lei citado pela Norma, no caso do bloco de alteração).
_IGNORADOS = {"ementa", "preambulo", "fecho", "assinaturas", "bloco.de.alteracao", "omissis"}
_NOTA_POR_VERSAO = {
    "Insertion_Version": "Incluído pela {norma}",
    "Text_Change_Version": "Redação dada pela {norma}",
    "Repeal_Version": "Revogado pela {norma}",
    "Reinsertion_Version": "Reincluído pela {norma}",
    "Text_Restoration_Version": "Redação restabelecida pela {norma}",
    "Rejected_Veto_Version": "Veto rejeitado: {norma}",
    # Parágrafo único que vira § 1º quando a lei acrescenta outros parágrafos.
    "Renumbering_Version": "Renumerado pela {norma}",
    # A redação muda por efeito de outra mudança (ex.: o "." do último inciso vira ";" quando a
    # lei acrescenta um inciso depois dele).
    "Text_Indirect_Change_Version": "Alterado indiretamente pela {norma}",
    # Outra lei diz que o Dispositivo não se aplica a certos casos; o texto continua vigente.
    "Applicability_Suppression_Version": "Aplicação afastada em alguns casos pela {norma}",
}
# Sem norma alteradora: a nota da fonte (`publisherNote`) diz o que aconteceu, e o texto segue
# vigente (alteração vetada; interpretação conforme ou declaração de constitucionalidade).
_SO_NOTA_DA_FONTE = {"Vetoed_Text_Change_Version", "Court_Decision_Version"}
_NAO_VIGENTE = {
    "Repeal_Version": Situacao.REVOGADO,
    # Dispositivo de medida provisória que não foi convertida em lei.
    "Suppression_Version": Situacao.REVOGADO,
    "Vetoed_Insertion_Version": Situacao.VETADO,
}
_VERSOES_CONHECIDAS = {"Original_Version", *_NOTA_POR_VERSAO, *_SO_NOTA_DA_FONTE, *_NAO_VIGENTE}
_INCONSTITUCIONAL = re.compile(r"inconstitucional", re.IGNORECASE)
_SO_VETADO = re.compile(r"^\(?\s*vetad[oa]s?\s*\)?\s*[.;]?$", re.IGNORECASE)
_NOMES_DE_TIPO = {
    "lei": "Lei",
    "lei.complementar": "Lei Complementar",
    "decreto.lei": "Decreto-Lei",
    "decreto": "Decreto",
    "medida.provisoria": "Medida Provisória",
    "emenda.constitucional": "Emenda Constitucional",
}


def _id_canonico(id_original: str) -> str:
    """O id local LexML, sem as marcas de quem inseriu o Dispositivo.

    - "art55-1,lei-13853-2019-07-08" → "art55-1" (sufixo da norma que inseriu).
    - "veto.rejeitado!art2_cpt_alt1_art52_par6_inc1" → "art52_par6_inc1": restaurado pela
      derrubada de veto, o Dispositivo vem identificado pelo caminho dentro da lei alteradora.
    """
    id_local = id_original
    if "!" in id_local:
        id_local = re.sub(r"^.*_alt\d+_", "", id_local.rsplit("!", 1)[-1])
    return re.sub(r",[^_]+", "", id_local)


def _lista(valor: Any) -> list[Any]:
    if valor is None:
        return []
    return valor if isinstance(valor, list) else [valor]


def _tipo_do_no(no: dict[str, Any]) -> str:
    tipo = no.get("legislationType")
    identificador = tipo.get("@id", "") if isinstance(tipo, dict) else str(tipo or "")
    return identificador.split("tipo.dispositivo:")[-1]


def _sem_marcacao(texto: str) -> str:
    # O texto traz marcação LexML inline (<span xlink:href=…>, <lx:p>).
    return " ".join(BeautifulSoup(texto, "html.parser").get_text(" ").split())


def _versao_vigente(no: dict[str, Any]) -> dict[str, Any] | None:
    vigentes = [
        v for v in _lista(no.get("workExample")) if v.get("legislationLegalForce") != "NotInForce"
    ]
    return vigentes[-1] if vigentes else None


def _nome_da_norma(versao: dict[str, Any]) -> str:
    consolida = versao.get("legislationConsolidates") or {}
    if isinstance(consolida, dict) and consolida.get("name"):
        return str(consolida["name"])
    # Sem nome: monta a partir da URN (…?urn=urn:lex:br:federal:lei:2019-07-08;13853), no mesmo
    # formato que a fonte usa ("Lei nº 13.853 de 08/07/2019").
    urn = str(consolida.get("@id", "") if isinstance(consolida, dict) else "").split("urn=")[-1]
    if m := re.match(r"urn:lex:br:federal:([a-z.]+):(\d{4})-(\d\d)-(\d\d);(\d+)", urn):
        tipo, ano, mes, dia, numero = m.groups()
        numero_com_milhar = f"{int(numero):,}".replace(",", ".")
        return f"{_NOMES_DE_TIPO.get(tipo, tipo)} nº {numero_com_milhar} de {dia}/{mes}/{ano}"
    return "norma posterior"


def _tipos_da_versao(versao: dict[str, Any]) -> list[str]:
    # Uma versão pode ter mais de um tipo, separados por vírgula: "Renumbering_Version,
    # Text_Change_Version" (parágrafo único que vira § 1º com nova redação).
    return [t.strip() for t in str(versao.get("legislationType")).split(",")]


def _tipos_nao_mapeados(versao: dict[str, Any]) -> list[str]:
    nao_mapeados = [t for t in _tipos_da_versao(versao) if t not in _VERSOES_CONHECIDAS]
    # Interpretação conforme e declaração de constitucionalidade mantêm o texto; uma declaração
    # de inconstitucionalidade tira o Dispositivo de vigência e precisa ser tratada à mão.
    if "Court_Decision_Version" in _tipos_da_versao(versao) and any(
        _INCONSTITUCIONAL.search(str(a)) for a in _lista(versao.get("additionalType"))
    ):
        nao_mapeados.append("Court_Decision_Version (inconstitucionalidade)")
    return nao_mapeados


def _notas_da_versao(versao: dict[str, Any]) -> list[str]:
    notas = []
    tipos = _tipos_da_versao(versao)
    for tipo in tipos:
        if tipo in _NOTA_POR_VERSAO:
            notas.append(_NOTA_POR_VERSAO[tipo].format(norma=_nome_da_norma(versao)))
    if "Suppression_Version" in tipos:
        extras = [str(a) for a in _lista(versao.get("additionalType")) if a != "Suppression"]
        notas.append("Suprimido" + (f" ({'; '.join(extras)})" if extras else ""))
    if versao.get("publisherNote"):
        nota = _sem_marcacao(str(versao["publisherNote"]))
        notas.append(f"Decisão judicial: {nota}" if "Court_Decision_Version" in tipos else nota)
    return notas


def _notas(no: dict[str, Any], vigente: dict[str, Any]) -> list[str]:
    """O histórico até a versão vigente, como o texto compilado da Câmara mostra."""
    notas: list[str] = []
    for versao in _lista(no.get("workExample")):
        for nota in _notas_da_versao(versao):
            if nota not in notas:
                notas.append(nota)
        if versao is vigente:
            break
    return notas


@dataclass
class _Copia:
    dispositivo: Dispositivo
    sequencia: int
    filhos: list[str] = field(default_factory=list)


class _Leitor:
    def __init__(self) -> None:
        self.copias: dict[str, list[_Copia]] = {}
        self.avisos: list[str] = []
        self.sequencia = 0

    def coletar(
        self,
        no: dict[str, Any],
        hierarquia: tuple[str, ...],
        pai: str | None,
        artigo: str | None,
    ) -> list[str]:
        """Primeira passada: guarda uma cópia por nó; devolve os ids dos Dispositivos do nível."""
        tipo = _tipo_do_no(no)
        if tipo in _IGNORADOS:
            return []
        filhos = _lista(no.get("hasPart"))
        if tipo in _DIVISOES:
            versao = _versao_vigente(no)
            if versao is not None:
                rotulo = str(versao.get("name", "")).strip()
                nome = _sem_marcacao(str(versao.get("text", "")))
                hierarquia = (*hierarquia, f"{rotulo} - {nome}" if nome else rotulo)
        if tipo not in _TIPOS:
            # Divisões e contêineres (articulação): só atravessa.
            return [i for f in filhos for i in self.coletar(f, hierarquia, pai, artigo)]

        copia = self._copia(no, _TIPOS[tipo], hierarquia, pai, artigo)
        id_local = copia.dispositivo.id_local
        artigo_deste = copia.dispositivo.artigo
        copia.filhos = [
            i for f in filhos for i in self.coletar(f, hierarquia, id_local, artigo_deste)
        ]
        self.copias.setdefault(id_local, []).append(copia)
        return [id_local]

    def _copia(
        self,
        no: dict[str, Any],
        tipo: TipoDispositivo,
        hierarquia: tuple[str, ...],
        pai: str | None,
        artigo: str | None,
    ) -> _Copia:
        self.sequencia += 1
        id_original = str(no["legislationIdentifier"]).split("!", 1)[1]
        id_local = _id_canonico(id_original)
        rotulo = "caput" if tipo is TipoDispositivo.CAPUT else ""
        for versao in reversed(_lista(no.get("workExample"))):
            if versao.get("name"):
                rotulo = rotulo or str(versao["name"]).strip()
                break

        # O histórico inteiro, não só a versão vigente: um tipo desconhecido no meio dele também
        # pode mudar a Situação ou sumir das Notas de alteração.
        for versao in _lista(no.get("workExample")):
            for tipo_da_versao in _tipos_nao_mapeados(versao):
                self.avisos.append(f"{id_original}: versão {tipo_da_versao} não mapeada")

        vigente = _versao_vigente(no)
        texto, situacao, notas = "", Situacao.REVOGADO, []
        if vigente is None:
            self.avisos.append(f"{id_original}: sem versão vigente; tratado como revogado")
        else:
            texto = _sem_marcacao(str(vigente.get("text", "")))
            situacao = next(
                (_NAO_VIGENTE[t] for t in _tipos_da_versao(vigente) if t in _NAO_VIGENTE),
                Situacao.VIGENTE,
            )
            notas = _notas(no, vigente)
            if situacao is Situacao.VIGENTE and _SO_VETADO.match(texto):
                situacao, notas = Situacao.VETADO, ["VETADO", *notas]
            if situacao is not Situacao.VIGENTE:
                texto = ""  # "(Revogado)", "(Suprimido)", "(VETADO)" viram Situação e nota.

        dispositivo = Dispositivo(
            id_local=id_local,
            tipo=tipo,
            rotulo=rotulo,
            texto_vigente=texto,
            situacao=situacao,
            ordem=0,  # definida na segunda passada
            contexto=" › ".join(hierarquia),
            pai=pai,
            artigo=id_local if tipo is TipoDispositivo.ARTIGO else artigo,
            notas_alteracao=notas,
            id_original=id_original,
        )
        return _Copia(dispositivo, self.sequencia)

    def montar(self) -> list[Dispositivo]:
        """Segunda passada: uma cópia por id, em ordem de leitura, pai antes dos filhos."""
        escolhida = {i: self._escolher(copias) for i, copias in self.copias.items()}
        saida: list[Dispositivo] = []
        emitidos: set[str] = set()

        def emitir(id_local: str) -> None:
            emitidos.add(id_local)
            copia = escolhida[id_local]
            copia.dispositivo.ordem = len(saida) + 1
            saida.append(copia.dispositivo)
            # Filhos na ordem da cópia escolhida; os que só existem em outra cópia vêm depois.
            filhos = list(copia.filhos)
            for outra in self.copias[id_local]:
                filhos += [f for f in outra.filhos if f not in filhos]
            for filho in filhos:
                if filho not in emitidos and escolhida[filho].dispositivo.pai == id_local:
                    emitir(filho)

        raizes = sorted(
            (i for i, c in escolhida.items() if c.dispositivo.pai is None),
            key=lambda i: min(c.sequencia for c in self.copias[i]),
        )
        for raiz in raizes:
            emitir(raiz)
        for id_local in escolhida.keys() - emitidos:
            self.avisos.append(f"{id_local}: pai {escolhida[id_local].dispositivo.pai} ausente")
        return saida

    def _escolher(self, copias: list[_Copia]) -> _Copia:
        vigentes = [c for c in copias if c.dispositivo.situacao is Situacao.VIGENTE]
        # A vigente; em empate, a mais recente (a última na árvore).
        return (vigentes or copias)[-1]


def ler_estruturado(dados: dict[str, Any]) -> ResultadoParse:
    leitor = _Leitor()
    for no in _lista(dados.get("hasPart")):
        leitor.coletar(no, (), None, None)
    dispositivos = leitor.montar()
    consolidar_situacao_dos_artigos(dispositivos)
    return ResultadoParse(dispositivos, leitor.avisos)
