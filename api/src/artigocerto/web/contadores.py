"""SQL dos contadores dos limites contra abuso (ADR 0002: SQL em módulos de consulta)."""

from datetime import datetime

from psycopg import AsyncConnection

_INCREMENTA = """
INSERT INTO contador (escopo, chave, janela, total, expira_em)
VALUES (%s, %s, %s, 1, %s)
ON CONFLICT (escopo, chave, janela) DO UPDATE SET total = contador.total + 1
RETURNING total
"""


async def incrementar(
    conexao: AsyncConnection, escopo: str, chave: str, janela: datetime, expira_em: datetime
) -> int:
    """Soma 1 ao contador da janela, de forma atômica, e devolve o total."""
    cursor = await conexao.execute(_INCREMENTA, (escopo, chave, janela, expira_em))
    linha = await cursor.fetchone()
    assert linha is not None
    return int(linha[0])


async def apagar_vencidos(conexao: AsyncConnection, agora: datetime) -> int:
    cursor = await conexao.execute("DELETE FROM contador WHERE expira_em < %s", (agora,))
    return cursor.rowcount
