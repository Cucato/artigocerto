from dataclasses import dataclass
from datetime import date

from psycopg import AsyncConnection
from psycopg.rows import class_row

from artigocerto.normas.modelos import Assunto


@dataclass(frozen=True)
class NormaDoAcervo:
    urn: str
    tipo: str
    nome_oficial: str
    apelido: str
    assunto: Assunto
    consultada_em: date

    @property
    def link(self) -> str:
        return f"https://normas.leg.br/?urn={self.urn}"


async def listar_acervo(conexao: AsyncConnection) -> list[NormaDoAcervo]:
    async with conexao.cursor(row_factory=class_row(NormaDoAcervo)) as cursor:
        await cursor.execute(
            "SELECT urn, tipo, nome_oficial, apelido, assunto, consultada_em FROM norma"
            " ORDER BY apelido"
        )
        return await cursor.fetchall()
