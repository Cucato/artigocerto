"""Migrações escritas em SQL (ADR 0002): sem modelos SQLAlchemy e sem autogenerate."""

from alembic import context
from sqlalchemy import create_engine

from artigocerto.config import Configuracao


def _url_sqlalchemy() -> str:
    url = context.config.attributes.get("database_url") or Configuracao().database_url
    return str(url).replace("postgresql://", "postgresql+psycopg://", 1)


def executar() -> None:
    if context.is_offline_mode():
        context.configure(url=_url_sqlalchemy(), literal_binds=True)
        with context.begin_transaction():
            context.run_migrations()
        return

    motor = create_engine(_url_sqlalchemy())
    with motor.connect() as conexao:
        context.configure(connection=conexao)
        with context.begin_transaction():
            context.run_migrations()
    motor.dispose()


executar()
