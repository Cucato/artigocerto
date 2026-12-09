"""Consultas da avaliação: a Indexação que está sendo medida e a conferência dos ids esperados."""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from psycopg import AsyncConnection

from artigocerto.busca.consultas import IndexacaoAtiva


@dataclass(frozen=True)
class DescricaoDaIndexacao:
    """O que identifica uma Indexação nos resultados, além do id local do banco."""

    id: int
    modelo: str
    hash_modelo: str
    dimensao: int
    estrategia_chunking: str
    parametros: dict[str, Any]
    criada_em: datetime

    @property
    def ativa(self) -> IndexacaoAtiva:
        return IndexacaoAtiva(self.id, self.dimensao)


async def descrever_indexacao_ativa(conexao: AsyncConnection) -> DescricaoDaIndexacao | None:
    cursor = await conexao.execute(
        "SELECT id, modelo, hash_modelo, dimensao, estrategia_chunking, parametros, criada_em"
        " FROM indexacao WHERE ativa"
    )
    linha = await cursor.fetchone()
    return DescricaoDaIndexacao(*linha) if linha else None


async def ids_fora_do_acervo(conexao: AsyncConnection, ids: Iterable[str]) -> set[str]:
    """Os ids citáveis ("cdc:art49_cpt") que não são Dispositivos vigentes do Acervo."""
    procurados = set(ids)
    cursor = await conexao.execute(
        "SELECT n.slug || ':' || d.id_local FROM dispositivo d JOIN norma n ON n.id = d.norma_id"
        " WHERE d.situacao = 'vigente' AND n.slug || ':' || d.id_local = ANY(%s)",
        (list(procurados),),
    )
    return procurados - {linha[0] for linha in await cursor.fetchall()}
