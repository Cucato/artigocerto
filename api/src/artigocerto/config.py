from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings

# config.py → artigocerto → src → api → raiz do repositório
RAIZ_REPOSITORIO = Path(__file__).resolve().parents[3]


def _do_arquivo_env(nome: str) -> SecretStr:
    """Uma variável do `.env` da raiz; vazia se o arquivo ou a variável não existem.

    Só para as chaves de API (#114): o resto da configuração vem só do ambiente, porque o
    `.env.example` traz valores do Compose (como o `OLLAMA_URL` de dentro do Docker) que
    quebrariam a CLI no Windows (docs/conceitos/llm-por-api.md, seção 11).
    """
    try:
        linhas = (RAIZ_REPOSITORIO / ".env").read_text(encoding="utf-8-sig").splitlines()
    except OSError:
        return SecretStr("")
    for linha in linhas:
        chave, separador, valor = linha.partition("=")
        if separador and chave.strip() == nome:
            return SecretStr(valor.strip().strip("\"'"))
    return SecretStr("")


class Configuracao(BaseSettings):
    """Configuração lida de variáveis de ambiente (ver `.env.example` na raiz)."""

    database_url: str = "postgresql://artigocerto:artigocerto@127.0.0.1:5433/artigocerto"
    ollama_url: str = "http://127.0.0.1:11434"
    diretorio_dados: Path = RAIZ_REPOSITORIO / "dados"
    # O modelo de embedding de produção. Os outros do catálogo (#69) ficam ao lado dele, num
    # diretório com o apelido (`baixar-modelo --modelo ...`).
    diretorio_modelo: Path = RAIZ_REPOSITORIO / "dados" / "modelos" / "embeddinggemma-300m-int8"
    # O Planalto derruba conexões depois de umas 20 requisições seguidas (#58): pausa maior.
    pausa_planalto: float = 6.0
    pausa_normas_leg_br: float = 2.0
    modelo_llm: str = "qwen3:8b-q4_K_M"
    num_ctx_llm: int = 8192
    temperatura_llm: float = 0.0
    pensar_llm: bool = False
    # Segundos de espera por uma Resposta. Com o raciocínio ligado, uma Resposta passou de 180 s
    # (#110): a medição pode esperar mais, sem mudar o que a API usa.
    tempo_limite_llm: float = 180.0
    # Só para o teste de ponta a ponta (web/e2e): troca o Ollama por um roteiro JSON.
    llm_roteiro: Path | None = None
    # Chaves dos LLMs por API, usadas só pelo `avaliar --llm` (#114). Saem do ambiente ou, sem
    # ele, do `.env` da raiz; SecretStr imprime asteriscos em vez da chave.
    gemini_api_key: SecretStr = Field(default_factory=lambda: _do_arquivo_env("GEMINI_API_KEY"))
    openrouter_api_key: SecretStr = Field(
        default_factory=lambda: _do_arquivo_env("OPENROUTER_API_KEY")
    )
    # Chunking v1 (issue #5): limites em tokens do tokenizer do modelo de embedding.
    limite_artigo_tokens: int = 800
    tamanho_janela_tokens: int = 400
    # Corte de similaridade frouxo (distância de cosseno); ver resposta/fluxo.py.
    corte_distancia: float = 0.75
    # Limites contra abuso (Q22). Sem SEGREDO_LIMITES, um aleatório por processo.
    segredo_limites: str = ""
    limite_por_minuto: int = 5
    limite_por_dia: int = 50
    teto_diario_global: int = 1000
    # Cabeçalho que o proxy sobrescreve com o IP do cliente (nginx: X-Real-IP).
    cabecalho_ip_cliente: str = "x-real-ip"
    turnstile_ativo: bool = False
    turnstile_segredo: str = ""
    # Sem SENTRY_DSN, o Sentry fica desligado.
    sentry_dsn: str = ""
