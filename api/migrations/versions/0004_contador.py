"""Contadores dos limites contra abuso (chave: HMAC do IP com segredo diário, nunca o IP).

Revision ID: 0004
Revises: 0003
"""

from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
    CREATE TABLE contador (
        escopo    text NOT NULL CHECK (escopo IN ('ip_minuto', 'ip_dia', 'global_dia')),
        chave     text NOT NULL,
        janela    timestamptz NOT NULL,
        total     integer NOT NULL,
        expira_em timestamptz NOT NULL,
        PRIMARY KEY (escopo, chave, janela)
    );
    CREATE INDEX contador_por_expiracao ON contador (expira_em);
    """)


def downgrade() -> None:
    op.execute("DROP TABLE contador;")
