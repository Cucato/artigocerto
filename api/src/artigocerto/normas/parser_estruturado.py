"""Lê uma Norma estruturada do normas.leg.br: a árvore `hasPart` do JSON-LD (ex.: LGPD).

Cada nó é um Dispositivo (ou divisão: capítulo, seção…) com o id LexML na URN e as versões em
`workExample`. A versão vigente é a última que não está marcada `NotInForce`; o tipo dela diz a
Situação, e a norma que a produziu (`legislationConsolidates`) vira a Nota de alteração.
"""

import re
from typing import Any

from bs4 import BeautifulSoup

from artigocerto.normas.modelos import Dispositivo, Situacao, TipoDispositivo
from artigocerto.normas.parser_html import ResultadoParse
from artigocerto.normas.situacao import consolidar_situacao_dos_artigos

_TIPOS = {t.value: t for t in TipoDispositivo}
_DIVISOES = {"parte", "livro", "titulo", "capitulo", "secao", "subsecao"}
# Fora do articulado (ou texto de outra lei citado pela Norma, no caso do bloco de alteração).
_IGNORADOS = {"ementa", "preambulo", "fecho", "assinaturas", "bloco.de.alteracao", "omissis"}
_NOTA_POR_VERSAO = {
    "Insertion_Version": "Incluído pela {norma}",
    "Text_Change_Version": "Redação dada pela {norma}",
    "Repeal_Version": "Revogado pela {norma}",
    "Reinsertion_Version": "Reincluído pela {norma}",
    "Text_Restoration_Version": "Redação restabelecida pela {norma}",
    "Rejected_Veto_Version": "Veto rejeitado: {norma}",
}
_NAO_VIGENTE = {
    "Repeal_Version": Situacao.REVOGADO,
    # Dispositivo de medida provisória que não foi convertida em lei.
    "Suppression_Version": Situacao.REVOGADO,
    "Vetoed_Insertion_Version": Situacao.VETADO,
}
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
    ultimo = id_original.rsplit("!", 1)[-1]
    sem_caminho_da_alteradora = re.sub(r"^.*_alt\d+_", "", ultimo)
    return re.sub(r",[^_]+", "", sem_caminho_da_alteradora)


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
    vigentes = [v for v in _lista(no.get("workExample")) if v.get("legislationLegalForce") is None]
    return vigentes[-1] if vigentes else None


def _nome_da_norma(versao: dict[str, Any]) -> str:
    consolida = versao.get("legislationConsolidates") or {}
    if isinstance(consolida, dict) and consolida.get("name"):
        return str(consolida["name"])
    # Sem nome: monta a partir da URN (…?urn=urn:lex:br:federal:lei:2019-07-08;13853).
    urn = str(consolida.get("@id", "") if isinstance(consolida, dict) else "").split("urn=")[-1]
    if m := re.match(r"urn:lex:br:federal:([a-z.]+):(\d{4})-\d\d-\d\d;(\d+)", urn):
        tipo, ano, numero = m.groups()
        numero_com_milhar = f"{int(numero):,}".replace(",", ".")
        return f"{_NOMES_DE_TIPO.get(tipo, tipo)} nº {numero_com_milhar}, de {ano}"
    return "norma posterior"


def _notas(versao: dict[str, Any]) -> list[str]:
    notas = []
    tipo = str(versao.get("legislationType"))
    if tipo in _NOTA_POR_VERSAO:
        notas.append(_NOTA_POR_VERSAO[tipo].format(norma=_nome_da_norma(versao)))
    elif tipo == "Suppression_Version":
        extras = [str(a) for a in _lista(versao.get("additionalType")) if a != "Suppression"]
        notas.append("Suprimido" + (f" ({'; '.join(extras)})" if extras else ""))
    if versao.get("publisherNote"):
        notas.append(_sem_marcacao(str(versao["publisherNote"])))
    return notas


class _Leitor:
    def __init__(self) -> None:
        self.dispositivos: dict[str, Dispositivo] = {}
        self.avisos: list[str] = []
        self.ordem = 0

    def visitar(
        self,
        no: dict[str, Any],
        hierarquia: tuple[str, ...],
        pai: str | None,
        artigo: str | None,
    ) -> None:
        tipo = _tipo_do_no(no)
        if tipo in _IGNORADOS:
            return
        versao = _versao_vigente(no)
        filhos = _lista(no.get("hasPart"))

        if tipo in _DIVISOES:
            if versao is not None:
                rotulo = str(versao.get("name", "")).strip()
                nome = _sem_marcacao(str(versao.get("text", "")))
                hierarquia = (*hierarquia, f"{rotulo} - {nome}" if nome else rotulo)
            for filho in filhos:
                self.visitar(filho, hierarquia, pai, artigo)
            return

        if tipo not in _TIPOS:
            # Contêineres (articulação) e o que não é Dispositivo citável.
            for filho in filhos:
                self.visitar(filho, hierarquia, pai, artigo)
            return

        id_original = str(no["legislationIdentifier"]).split("!", 1)[1]
        id_local = _id_canonico(id_original)
        tipo_dispositivo = _TIPOS[tipo]
        artigo_deste = id_local if tipo_dispositivo is TipoDispositivo.ARTIGO else artigo
        dispositivo = self._dispositivo(
            no, versao, id_local, id_original, tipo_dispositivo, hierarquia, pai, artigo_deste
        )
        if self._registrar(dispositivo):
            for filho in filhos:
                self.visitar(filho, hierarquia, id_local, artigo_deste)

    def _dispositivo(
        self,
        no: dict[str, Any],
        versao: dict[str, Any] | None,
        id_local: str,
        id_original: str,
        tipo: TipoDispositivo,
        hierarquia: tuple[str, ...],
        pai: str | None,
        artigo: str | None,
    ) -> Dispositivo:
        self.ordem += 1
        rotulo = "caput" if tipo is TipoDispositivo.CAPUT else ""
        for candidata in reversed(_lista(no.get("workExample"))):
            if candidata.get("name"):
                rotulo = rotulo or str(candidata["name"]).strip()
                break
        if versao is None:
            self.avisos.append(f"{id_original}: sem versão vigente; tratado como revogado")
            return Dispositivo(
                id_local,
                tipo,
                rotulo,
                "",
                Situacao.REVOGADO,
                self.ordem,
                " › ".join(hierarquia),
                pai,
                artigo,
                [],
                id_original,
            )
        texto = _sem_marcacao(str(versao.get("text", "")))
        situacao = _NAO_VIGENTE.get(str(versao.get("legislationType")), Situacao.VIGENTE)
        notas = _notas(versao)
        if situacao is Situacao.VIGENTE and _SO_VETADO.match(texto):
            situacao, notas = Situacao.VETADO, ["VETADO", *notas]
        if situacao is not Situacao.VIGENTE:
            texto = ""  # "(Revogado)", "(Suprimido)", "(VETADO)" viram Situação e nota.
        return Dispositivo(
            id_local,
            tipo,
            rotulo,
            texto,
            situacao,
            self.ordem,
            " › ".join(hierarquia),
            pai,
            artigo,
            notas,
            id_original,
        )

    def _registrar(self, dispositivo: Dispositivo) -> bool:
        """Guarda o Dispositivo; num id repetido, prevalece o vigente. Devolve se foi guardado."""
        existente = self.dispositivos.get(dispositivo.id_local)
        if existente is None:
            self.dispositivos[dispositivo.id_local] = dispositivo
            return True
        if existente.situacao is not Situacao.VIGENTE and dispositivo.situacao is Situacao.VIGENTE:
            dispositivo.ordem = existente.ordem
            self.dispositivos[dispositivo.id_local] = dispositivo
            return True
        return False


def ler_estruturado(dados: dict[str, Any]) -> ResultadoParse:
    leitor = _Leitor()
    for no in _lista(dados.get("hasPart")):
        leitor.visitar(no, (), None, None)
    dispositivos = sorted(leitor.dispositivos.values(), key=lambda d: d.ordem)
    consolidar_situacao_dos_artigos(dispositivos)
    return ResultadoParse(dispositivos, leitor.avisos)
