"""Indexação, Trechos e o slug da Norma (ids citáveis estáveis, ex.: "cdc:art49_cpt").

Revision ID: 0003
Revises: 0002
"""

from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
    ALTER TABLE norma ADD COLUMN slug text;
    UPDATE norma SET slug = lower(apelido);
    ALTER TABLE norma ALTER COLUMN slug SET NOT NULL;
    ALTER TABLE norma ADD CONSTRAINT norma_slug_unico UNIQUE (slug);

    CREATE TABLE indexacao (
        id                  bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        modelo              text NOT NULL,
        runtime             text NOT NULL,
        arquivo_modelo      text NOT NULL,
        hash_modelo         text NOT NULL,
        prompt_pergunta     text NOT NULL,
        prompt_trecho       text NOT NULL,
        dimensao            integer NOT NULL,
        estrategia_chunking text NOT NULL,
        parametros          jsonb NOT NULL DEFAULT '{}',
        criada_em           timestamptz NOT NULL DEFAULT now(),
        ativa               boolean NOT NULL DEFAULT false
    );
    -- Só uma Indexação responde às Perguntas (ADR 0004).
    CREATE UNIQUE INDEX indexacao_uma_ativa ON indexacao (ativa) WHERE ativa;

    CREATE TABLE trecho (
        id           bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        indexacao_id bigint NOT NULL REFERENCES indexacao (id) ON DELETE CASCADE,
        artigo_id    bigint NOT NULL REFERENCES dispositivo (id) ON DELETE CASCADE,
        texto        text NOT NULL,
        tokens       integer NOT NULL,
        -- Sem dimensão fixa: cada Indexação tem a do seu modelo (ADR 0004).
        embedding    vector NOT NULL
    );
    CREATE INDEX trecho_por_indexacao ON trecho (indexacao_id);

    CREATE TABLE trecho_dispositivo (
        trecho_id      bigint NOT NULL REFERENCES trecho (id) ON DELETE CASCADE,
        dispositivo_id bigint NOT NULL REFERENCES dispositivo (id) ON DELETE CASCADE,
        PRIMARY KEY (trecho_id, dispositivo_id)
    );
    """)


def downgrade() -> None:
    op.execute("""
    DROP TABLE trecho_dispositivo;
    DROP TABLE trecho;
    DROP TABLE indexacao;
    ALTER TABLE norma DROP COLUMN slug;
    """)
