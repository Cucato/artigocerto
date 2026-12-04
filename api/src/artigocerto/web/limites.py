"""Limites contra abuso sem guardar IPs (Q18 e Q22).

A chave de cada contador por IP é o HMAC do IP com uma chave do dia, derivada do segredo
mestre (`SEGREDO_LIMITES`) e da data. A chave do dia nunca vai para o banco: com o banco nas
mãos não dá para testar IPs por força bruta, e o mesmo IP gera chaves diferentes em dias
diferentes, então não dá para ligar uma pessoa entre dias.
"""

import hashlib
import hmac
import secrets
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from enum import StrEnum
from zoneinfo import ZoneInfo

from psycopg import AsyncConnection

FUSO = ZoneInfo("America/Sao_Paulo")

_INCREMENTA = """
INSERT INTO contador (escopo, chave, janela, total, expira_em)
VALUES (%s, %s, %s, 1, %s)
ON CONFLICT (escopo, chave, janela) DO UPDATE SET total = contador.total + 1
RETURNING total
"""


class Motivo(StrEnum):
    LIMITE_IP = "limite_ip"
    TETO_GLOBAL = "teto_global"


@dataclass(frozen=True)
class Bloqueio:
    motivo: Motivo
    mensagem: str
    tentar_de_novo_em_segundos: int


def relogio_padrao() -> datetime:
    return datetime.now(FUSO)


class Limitador:
    def __init__(
        self,
        segredo_mestre: str,
        por_minuto: int,
        por_dia: int,
        teto_global: int,
        relogio: Callable[[], datetime] = relogio_padrao,
    ) -> None:
        # Sem segredo configurado, um aleatório por processo: os contadores zeram ao reiniciar.
        self._segredo = (segredo_mestre or secrets.token_hex(32)).encode()
        self._por_minuto = por_minuto
        self._por_dia = por_dia
        self._teto_global = teto_global
        self._relogio = relogio

    def _chave_do_dia(self, dia: date) -> bytes:
        return hmac.new(self._segredo, dia.isoformat().encode(), hashlib.sha256).digest()

    def _impressao_do_ip(self, ip: str, dia: date) -> str:
        return hmac.new(self._chave_do_dia(dia), ip.encode(), hashlib.sha256).hexdigest()

    async def registrar(self, conexao: AsyncConnection, ip: str) -> Bloqueio | None:
        """Conta a Pergunta; devolve o Bloqueio se algum limite estourou."""
        agora = self._relogio().astimezone(FUSO)
        minuto = agora.replace(second=0, microsecond=0)
        dia = agora.replace(hour=0, minute=0, second=0, microsecond=0)
        amanha = dia + timedelta(days=1)
        impressao = self._impressao_do_ip(ip, agora.date())

        async with conexao.transaction():
            await conexao.execute("DELETE FROM contador WHERE expira_em < %s", (agora,))
            if (
                await self._incrementar(
                    conexao, "ip_minuto", impressao, minuto, minuto + timedelta(minutes=1)
                )
                > self._por_minuto
            ):
                return Bloqueio(
                    Motivo.LIMITE_IP,
                    "Você fez muitas perguntas em pouco tempo. Tente de novo em um minuto.",
                    _segundos_ate(agora, minuto + timedelta(minutes=1)),
                )
            if await self._incrementar(conexao, "ip_dia", impressao, dia, amanha) > self._por_dia:
                return Bloqueio(
                    Motivo.LIMITE_IP,
                    "Você atingiu o limite de perguntas de hoje. Volte amanhã.",
                    _segundos_ate(agora, amanha),
                )
            if await self._incrementar(conexao, "global_dia", "", dia, amanha) > self._teto_global:
                return Bloqueio(
                    Motivo.TETO_GLOBAL,
                    "O ArtigoCerto atingiu o limite de perguntas de hoje. Volte amanhã.",
                    _segundos_ate(agora, amanha),
                )
        return None

    @staticmethod
    async def _incrementar(
        conexao: AsyncConnection, escopo: str, chave: str, janela: datetime, expira_em: datetime
    ) -> int:
        cursor = await conexao.execute(_INCREMENTA, (escopo, chave, janela, expira_em))
        linha = await cursor.fetchone()
        assert linha is not None
        return int(linha[0])


def _segundos_ate(agora: datetime, momento: datetime) -> int:
    return max(1, int((momento - agora).total_seconds()))
