from pathlib import Path

from pydantic_settings import BaseSettings

# config.py → artigocerto → src → api → raiz do repositório
RAIZ_REPOSITORIO = Path(__file__).resolve().parents[3]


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
