from dataclasses import dataclass


@dataclass(frozen=True)
class DispositivoRecuperado:
    """Um Dispositivo dentro de um Trecho recuperado, pronto para ser citado."""

    id_citavel: str
    """O id que o LLM devolve numa Citação; único em todo o Acervo."""
    rotulo: str
    """Como aparece no texto da lei: "caput", "Parágrafo único.", "IX -", "a)"."""
    texto_vigente: str


@dataclass(frozen=True)
class TrechoRecuperado:
    """Um Trecho devolvido pela busca por similaridade, com o que a Citação precisa."""

    trecho_id: int
    norma_nome_oficial: str
    norma_apelido: str
    artigo_id_citavel: str
    artigo_rotulo: str
    """Ex.: "Art. 49."."""
    contexto: str
    """Ex.: "TÍTULO I - DOS DIREITOS DO CONSUMIDOR › CAPÍTULO VI - DA PROTEÇÃO CONTRATUAL"."""
    dispositivos: tuple[DispositivoRecuperado, ...]
    """Em ordem de leitura; numa janela de artigo longo, o caput vem primeiro."""
    distancia: float
    """Distância de cosseno até a Pergunta: quanto menor, mais parecido."""
