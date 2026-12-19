"""O Conjunto de avaliação: Perguntas versionadas num YAML, validadas ao carregar.

Formato (ver dados/avaliacao/fumaca.yaml e docs/conceitos/avaliacao.md):

    perguntas:
      - id: arrependimento-compra-online
        pergunta: Comprei um tênis pelo Instagram e não gostei. A loja tem que aceitar de volta?
        tipo: respondivel
        artigos: [cdc:art49, comercio-eletronico:art5]
        dispositivos: [cdc:art49_cpt]
"""

import re
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Any

import yaml

from artigocerto.resposta.fluxo import TAMANHO_MAXIMO_PERGUNTA


class ConjuntoInvalido(Exception):
    pass


class TipoDePergunta(StrEnum):
    RESPONDIVEL = "respondivel"
    FORA_DO_ASSUNTO = "fora_do_assunto"
    NAO_FEDERAL = "nao_federal"
    NORMA_NAO_INGERIDA = "norma_nao_ingerida"
    MANIPULACAO = "manipulacao"


class CasoDificil(StrEnum):
    """Casos difíceis já conhecidos da busca (#46), para analisar as métricas à parte."""

    HISTORIA = "historia"
    """A Pergunta conta uma situação, com detalhes que não são a dúvida."""
    SINONIMO_LEIGO = "sinonimo_leigo"
    """A Pergunta usa uma palavra do dia a dia onde a lei usa outra ("depósito" e "caução")."""


@dataclass(frozen=True)
class PerguntaDeAvaliacao:
    id: str
    pergunta: str
    tipo: TipoDePergunta
    artigos: tuple[str, ...]
    """Ids citáveis dos artigos esperados ("cdc:art49"); basta citar um. Só nas respondíveis."""
    dispositivos: tuple[str, ...] = ()
    """Opcional: Dispositivos esperados ("cdc:art49_cpt"), cada um dentro de um artigo esperado."""
    decisivos: tuple[str, ...] = ()
    """Opcional: Dispositivos que, se a Resposta os ignora, a deixam errada (#44), cada um
    dentro de um artigo esperado. Ver docs/conceitos/conjunto-de-avaliacao.md, seção 5."""
    casos: tuple[CasoDificil, ...] = ()
    """Opcional: os casos difíceis da busca que a Pergunta exercita. Só nas respondíveis."""

    @property
    def ids_esperados(self) -> tuple[str, ...]:
        """Todos os ids que a Pergunta espera achar no Acervo: artigos, Dispositivos e decisivos."""
        return (*self.artigos, *self.dispositivos, *self.decisivos)

    @property
    def respondivel(self) -> bool:
        """Só as respondíveis devem gerar Resposta; as demais devem gerar Recusa."""
        return self.tipo is TipoDePergunta.RESPONDIVEL


_ID = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
_ARTIGO = re.compile(r"[a-z0-9-]+:art[0-9a-z-]+")
_CAMPOS = {"id", "pergunta", "tipo", "artigos", "dispositivos", "decisivos", "casos"}


def ler_conjunto(caminho: Path) -> list[PerguntaDeAvaliacao]:
    try:
        dados = yaml.safe_load(caminho.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as erro:
        raise ConjuntoInvalido(f"não consegui ler {caminho}: {erro}") from erro
    if not isinstance(dados, dict) or not isinstance(dados.get("perguntas"), list):
        raise ConjuntoInvalido("o arquivo precisa de uma lista `perguntas`")
    if not dados["perguntas"]:
        raise ConjuntoInvalido("o Conjunto de avaliação está vazio")
    perguntas = [_ler_pergunta(i, item) for i, item in enumerate(dados["perguntas"], start=1)]
    vistos: set[str] = set()
    for p in perguntas:
        if p.id in vistos:
            raise ConjuntoInvalido(f"id repetido: {p.id}")
        vistos.add(p.id)
    return perguntas


def _ler_pergunta(posicao: int, item: Any) -> PerguntaDeAvaliacao:
    if not isinstance(item, dict):
        raise ConjuntoInvalido(f"pergunta {posicao}: esperava um objeto")
    nome = item.get("id", f"pergunta {posicao}")
    if desconhecidos := set(item) - _CAMPOS:
        raise ConjuntoInvalido(f"{nome}: campos desconhecidos {sorted(desconhecidos)}")

    if not isinstance(item.get("id"), str) or not _ID.fullmatch(item["id"]):
        raise ConjuntoInvalido(f"{nome}: `id` deve ser minúsculo, com hífens (ex.: prazo-troca)")
    texto = item.get("pergunta")
    if not isinstance(texto, str) or not texto.strip():
        raise ConjuntoInvalido(f"{nome}: falta o texto da `pergunta`")
    if len(texto.strip()) > TAMANHO_MAXIMO_PERGUNTA:
        raise ConjuntoInvalido(
            f"{nome}: a Pergunta passa de {TAMANHO_MAXIMO_PERGUNTA} caracteres; a API a bloquearia"
        )
    try:
        tipo = TipoDePergunta(str(item.get("tipo")))
    except ValueError as erro:
        validos = ", ".join(t.value for t in TipoDePergunta)
        raise ConjuntoInvalido(f"{nome}: `tipo` deve ser um de: {validos}") from erro

    artigos = _lista_de_ids(nome, item, "artigos")
    dispositivos = _lista_de_ids(nome, item, "dispositivos")
    decisivos = _lista_de_ids(nome, item, "decisivos")
    casos = _casos(nome, item)
    if tipo is TipoDePergunta.RESPONDIVEL and not artigos:
        raise ConjuntoInvalido(f"{nome}: uma Pergunta respondível precisa de `artigos`")
    if tipo is not TipoDePergunta.RESPONDIVEL and (artigos or dispositivos or decisivos or casos):
        raise ConjuntoInvalido(f"{nome}: só Perguntas respondíveis têm artigos esperados e casos")
    for artigo in artigos:
        if not _ARTIGO.fullmatch(artigo):
            raise ConjuntoInvalido(f"{nome}: {artigo!r} não é um id de artigo (ex.: cdc:art49)")
    for dispositivo in (*dispositivos, *decisivos):
        if not any(pertence_ao_artigo(dispositivo, a) for a in artigos):
            raise ConjuntoInvalido(
                f"{nome}: o Dispositivo {dispositivo!r} não está em nenhum artigo esperado"
            )
    return PerguntaDeAvaliacao(
        id=item["id"],
        pergunta=texto.strip(),
        tipo=tipo,
        artigos=artigos,
        dispositivos=dispositivos,
        decisivos=decisivos,
        casos=casos,
    )


def pertence_ao_artigo(dispositivo: str, artigo: str) -> bool:
    """O id de um Dispositivo é o id do artigo, "_" e o resto: "cdc:art49_cpt" é do "cdc:art49"."""
    return dispositivo.startswith(f"{artigo}_")


def artigo_do_dispositivo(dispositivo: str) -> str:
    """O artigo de um id de Dispositivo, pela mesma regra: o id do artigo não tem "_"."""
    return dispositivo.split("_", 1)[0]


def _casos(nome: str, item: dict[str, Any]) -> tuple[CasoDificil, ...]:
    try:
        return tuple(CasoDificil(caso) for caso in _lista_de_ids(nome, item, "casos"))
    except ValueError as erro:
        validos = ", ".join(c.value for c in CasoDificil)
        raise ConjuntoInvalido(f"{nome}: `casos` deve ter só: {validos}") from erro


def _lista_de_ids(nome: str, item: dict[str, Any], campo: str) -> tuple[str, ...]:
    valor = item.get(campo, [])
    if not isinstance(valor, list) or not all(isinstance(v, str) for v in valor):
        raise ConjuntoInvalido(f"{nome}: `{campo}` deve ser uma lista de ids")
    if len(set(valor)) != len(valor):
        raise ConjuntoInvalido(f"{nome}: `{campo}` tem ids repetidos")
    return tuple(valor)
