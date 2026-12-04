from dataclasses import dataclass, field
from datetime import date
from enum import StrEnum


class TipoDispositivo(StrEnum):
    ARTIGO = "artigo"
    CAPUT = "caput"
    PARAGRAFO = "paragrafo"
    INCISO = "inciso"
    ALINEA = "alinea"
    ITEM = "item"


class Situacao(StrEnum):
    VIGENTE = "vigente"
    REVOGADO = "revogado"
    VETADO = "vetado"


@dataclass
class Dispositivo:
    """Unidade da estrutura de uma Norma, já no padrão de id local do LexML."""

    id_local: str
    tipo: TipoDispositivo
    rotulo: str
    texto_vigente: str
    situacao: Situacao
    ordem: int
    contexto: str
    pai: str | None = None
    artigo: str | None = None
    notas_alteracao: list[str] = field(default_factory=list)
    id_original: str | None = None


@dataclass(frozen=True)
class Norma:
    urn: str
    slug: str
    """Identificador curto e estável (do manifesto), prefixo dos ids citáveis: "cdc:art49_cpt"."""
    tipo: str
    nome_oficial: str
    apelido: str
    ementa: str
    data_assinatura: date
    estruturada: bool
    planalto_url: str
    consultada_em: date
    hash_resposta_bruta: str


@dataclass
class ResultadoParse:
    """O que um parser (HTML ou árvore estruturada) devolve para a ingestão."""

    dispositivos: list[Dispositivo]
    avisos: list[str] = field(default_factory=list)
