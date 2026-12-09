FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

RUN pip install --no-cache-dir uv==0.13.12

WORKDIR /app

COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --frozen --no-dev --no-install-project

COPY alembic.ini ./
COPY migrations ./migrations
COPY src ./src
RUN uv sync --frozen --no-dev

ENV PATH="/app/.venv/bin:$PATH"
EXPOSE 8000

# Access log do uvicorn desligado: ele registraria o IP de quem pergunta (LGPD). Quem registra
# cada requisição, sem IP, é o middleware de web/privacidade.py.
CMD ["sh", "-c", "alembic upgrade head && uvicorn --factory artigocerto.web.app:criar_app --host 0.0.0.0 --port 8000 --no-access-log"]
