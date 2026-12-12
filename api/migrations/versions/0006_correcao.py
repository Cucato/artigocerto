"""Correções de fonte aplicadas no `carregar` (ADR 0003), apontadas por `dispositivo.correcao_ref`.

Revision ID: 0006
Revises: 0005
"""

from alembic import op

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
    CREATE TABLE correcao (
        id           text PRIMARY KEY,
        norma_id     bigint NOT NULL REFERENCES norma (id) ON DELETE CASCADE,
        nota         text NOT NULL,
        causa        text NOT NULL,
        referencia   text NOT NULL,
        conferida_em date NOT NULL
    );

    ALTER TABLE dispositivo ADD CONSTRAINT dispositivo_correcao_ref_fkey
        FOREIGN KEY (correcao_ref) REFERENCES correcao (id) ON DELETE SET NULL;
    """)


def downgrade() -> None:
    op.execute("""
    ALTER TABLE dispositivo DROP CONSTRAINT dispositivo_correcao_ref_fkey;
    DROP TABLE correcao;
    """)
