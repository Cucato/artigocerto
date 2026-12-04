from pathlib import Path

from pydantic_settings import BaseSettings

# config.py → artigocerto → src → api → raiz do repositório
_RAIZ_REPOSITORIO = Path(__file__).resolve().parents[3]


class Configuracao(BaseSettings):
    """Configuração lida de variáveis de ambiente (ver `.env.example` na raiz)."""

    database_url: str = "postgresql://artigocerto:artigocerto@127.0.0.1:5433/artigocerto"
    ollama_url: str = "http://127.0.0.1:11434"
    diretorio_dados: Path = _RAIZ_REPOSITORIO / "dados"
    pausa_normas_leg_br: float = 2.0
    # Qwen3-8B; a tag padrão do Ollama já é a quantização Q4_K_M.
    modelo_llm: str = "qwen3:8b"
    num_ctx_llm: int = 8192
    temperatura_llm: float = 0.0
