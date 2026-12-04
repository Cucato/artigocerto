from pathlib import Path

from pydantic_settings import BaseSettings

# config.py → artigocerto → src → api → raiz do repositório
_RAIZ_REPOSITORIO = Path(__file__).resolve().parents[3]


class Configuracao(BaseSettings):
    """Configuração lida de variáveis de ambiente (ver `.env.example` na raiz)."""

    database_url: str = "postgresql://artigocerto:artigocerto@127.0.0.1:5433/artigocerto"
    ollama_url: str = "http://127.0.0.1:11434"
    diretorio_dados: Path = _RAIZ_REPOSITORIO / "dados"
    diretorio_modelo: Path = _RAIZ_REPOSITORIO / "dados" / "modelos" / "embeddinggemma-300m-int8"
    pausa_normas_leg_br: float = 2.0
    modelo_llm: str = "qwen3:8b-q4_K_M"
    num_ctx_llm: int = 8192
    temperatura_llm: float = 0.0
    pensar_llm: bool = False
    # Chunking v1 (issue #5): limites em tokens do tokenizer do modelo de embedding.
    limite_artigo_tokens: int = 800
    tamanho_janela_tokens: int = 400
