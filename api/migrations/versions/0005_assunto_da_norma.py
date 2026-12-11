"""Assunto da Norma, que agrupa a página do Acervo (vem do manifesto).

As Normas já carregadas recebem o assunto do manifesto desta data; uma Norma fora dessa lista
faz a migração falhar, em vez de ficar sem assunto.

Revision ID: 0005
Revises: 0004
"""

from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
    ALTER TABLE norma ADD COLUMN assunto text;
    UPDATE norma SET assunto = CASE slug
        WHEN 'cdc' THEN 'consumo'
        WHEN 'comercio-eletronico' THEN 'consumo'
        WHEN 'sac' THEN 'consumo'
        WHEN 'clt' THEN 'trabalho-e-previdencia'
        WHEN 'previdencia' THEN 'trabalho-e-previdencia'
        WHEN 'fgts' THEN 'trabalho-e-previdencia'
        WHEN 'inquilinato' THEN 'moradia-e-familia'
        WHEN 'codigo-civil' THEN 'moradia-e-familia'
        WHEN 'bem-de-familia' THEN 'moradia-e-familia'
        WHEN 'planos-de-saude' THEN 'saude'
        WHEN 'estatuto-pessoa-idosa' THEN 'direitos-de-grupos'
        WHEN 'eca' THEN 'direitos-de-grupos'
        WHEN 'estatuto-pessoa-deficiencia' THEN 'direitos-de-grupos'
        WHEN 'maria-da-penha' THEN 'direitos-de-grupos'
        WHEN 'codigo-de-transito' THEN 'transito'
        WHEN 'lgpd' THEN 'internet-e-dados'
        WHEN 'marco-civil' THEN 'internet-e-dados'
        WHEN 'juizados-especiais' THEN 'acesso-a-justica'
    END;
    ALTER TABLE norma ALTER COLUMN assunto SET NOT NULL;
    ALTER TABLE norma ADD CONSTRAINT norma_assunto_valido CHECK (assunto IN (
        'consumo', 'trabalho-e-previdencia', 'moradia-e-familia', 'saude',
        'direitos-de-grupos', 'transito', 'internet-e-dados', 'acesso-a-justica'
    ));
    """)


def downgrade() -> None:
    op.execute("ALTER TABLE norma DROP COLUMN assunto;")
