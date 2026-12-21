from dataclasses import dataclass
from enum import StrEnum


@dataclass(frozen=True)
class DispositivoRecuperado:
    """Um Dispositivo dentro de um Trecho recuperado, pronto para ser citado."""

    id_citavel: str
    """O id que o LLM devolve numa Citação; único em todo o Acervo."""
    tipo: str
    """"caput", "paragrafo", "inciso", "alinea" ou "item"."""
    rotulo: str
    """Como aparece no texto da lei: "caput", "Parágrafo único.", "IX -", "a)"."""
    texto_vigente: str
    ordem: int
    """Posição de leitura na Norma: ordena Dispositivos de janelas diferentes do mesmo artigo."""


@dataclass(frozen=True)
class TrechoRecuperado:
    """Um Trecho devolvido pela busca por similaridade, com o que a Citação precisa."""

    trecho_id: int
    norma_urn: str
    norma_nome_oficial: str
    artigo_id_citavel: str
    artigo_rotulo: str
    """Ex.: "Art. 49."."""
    contexto: str
    """Hierarquia da Norma, ex.: "TÍTULO I - DOS DIREITOS DO CONSUMIDOR › CAPÍTULO VI - ..."."""
    dispositivos: tuple[DispositivoRecuperado, ...]
    """Em ordem de leitura; numa janela de artigo longo, o caput vem primeiro."""
    distancia: float
    """Distância de cosseno até a Pergunta: quanto menor, mais parecido."""


class Busca(StrEnum):
    """Como a recuperação acha os Trechos (#107, docs/conceitos/busca-lexica-e-rrf.md).

    A API usa sempre a vetorial; as outras são opções do `avaliar`, para medir.
    """

    VETORIAL = "vetorial"
    """Os mais próximos da Pergunta pela distância de cosseno: a de produção."""
    LEXICA = "lexica"
    """Os que têm mais palavras da Pergunta, pelo `ts_rank`."""
    HIBRIDA = "hibrida"
    """As duas listas, do mesmo tamanho, fundidas pelo RRF; a vetorial desempata."""
