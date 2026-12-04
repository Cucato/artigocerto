from pydantic_settings import BaseSettings


class Configuracao(BaseSettings):
    """Configuração lida de variáveis de ambiente (ver `.env.example` na raiz)."""

    database_url: str = "postgresql://artigocerto:artigocerto@127.0.0.1:5433/artigocerto"
    ollama_url: str = "http://127.0.0.1:11434"
    modelo_llm: str = "qwen3:8b-q4_K_M"
    num_ctx_llm: int = 8192
    temperatura_llm: float = 0.0
    pensar_llm: bool = False
