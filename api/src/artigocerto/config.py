from pydantic_settings import BaseSettings


class Configuracao(BaseSettings):
    """Configuração lida de variáveis de ambiente (ver `.env.example` na raiz)."""

    database_url: str = "postgresql://artigocerto:artigocerto@127.0.0.1:5433/artigocerto"
    ollama_url: str = "http://127.0.0.1:11434"
