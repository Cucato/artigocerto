"""Tabelas norma e dispositivo.

Revision ID: 0002
Revises: 0001
"""

from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
    CREATE TABLE norma (
        id                  bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        urn                 text NOT NULL UNIQUE,
        tipo                text NOT NULL,
        nome_oficial        text NOT NULL,
        apelido             text NOT NULL,
        ementa              text NOT NULL,
        data_assinatura     date NOT NULL,
        estruturada         boolean NOT NULL,
        planalto_url        text NOT NULL,
        consultada_em       date NOT NULL,
        hash_resposta_bruta text NOT NULL
    );

    CREATE TABLE dispositivo (
        id              bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        norma_id        bigint NOT NULL REFERENCES norma (id) ON DELETE CASCADE,
        id_local        text NOT NULL,
        id_original     text,
        tipo            text NOT NULL
            CHECK (tipo IN ('artigo', 'caput', 'paragrafo', 'inciso', 'alinea', 'item')),
        rotulo          text NOT NULL,
        pai             text,
        artigo          text,
        ordem           integer NOT NULL,
        texto_vigente   text NOT NULL,
        situacao        text NOT NULL CHECK (situacao IN ('vigente', 'revogado', 'vetado')),
        notas_alteracao jsonb NOT NULL DEFAULT '[]',
        correcao_ref    text,
        contexto        text NOT NULL,
        UNIQUE (norma_id, id_local),
        FOREIGN KEY (norma_id, pai) REFERENCES dispositivo (norma_id, id_local),
        FOREIGN KEY (norma_id, artigo) REFERENCES dispositivo (norma_id, id_local)
    );
    """)


def downgrade() -> None:
    op.execute("DROP TABLE dispositivo; DROP TABLE norma;")
