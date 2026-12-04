"""Limites contra abuso sem guardar IPs (Q18 e Q22).

A chave de cada contador por IP é o HMAC do IP com uma chave do dia, derivada do segredo
mestre (`SEGREDO_LIMITES`) e da data. A chave do dia nunca vai para o banco: com o banco nas
mãos não dá para testar IPs por força bruta, e o mesmo IP gera chaves diferentes em dias
diferentes. É pseudonimização: quem tiver também o segredo mestre consegue refazer o cálculo.
"""

import hashlib
import hmac
import logging
import secrets
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from enum import StrEnum
from zoneinfo import ZoneInfo

from psycopg import AsyncConnection

from artigocerto.web.contadores import apagar_vencidos, incrementar

FUSO = ZoneInfo("America/Sao_Paulo")
registro = logging.getLogger(__name__)


class Motivo(StrEnum):
    LIMITE_IP = "limite_ip"
    TETO_GLOBAL = "teto_global"
    VERIFICACAO = "verificacao"


@dataclass(frozen=True)
class Bloqueio:
    """A Pergunta não pode ser processada agora. Não é uma Recusa."""

    motivo: Motivo
    mensagem: str
    tentar_de_novo_em_segundos: int | None = None


BLOQUEIO_VERIFICACAO = Bloqueio(
    Motivo.VERIFICACAO,
    "Não conseguimos confirmar que você não é um robô. Recarregue a página e tente de novo.",
)


@dataclass(frozen=True)
class Limites:
    por_minuto: int
    por_dia: int
    teto_global: int


def relogio_padrao() -> datetime:
    return datetime.now(FUSO)


class Limitador:
    def __init__(
        self,
        segredo_mestre: str,
        limites: Limites,
        relogio: Callable[[], datetime] = relogio_padrao,
    ) -> None:
        if not segredo_mestre:
            # Contadores zeram a cada reinício, e com vários workers cada um tem o seu.
            registro.warning("SEGREDO_LIMITES vazio: usando um segredo aleatório por processo")
        self._segredo = (segredo_mestre or secrets.token_hex(32)).encode()
        self._limites = limites
        self._relogio = relogio

    def _chave_do_dia(self, dia: date) -> bytes:
        return hmac.new(self._segredo, dia.isoformat().encode(), hashlib.sha256).digest()

    def _impressao_do_ip(self, ip: str, dia: date) -> str:
        return hmac.new(self._chave_do_dia(dia), ip.encode(), hashlib.sha256).hexdigest()

    async def registrar(self, conexao: AsyncConnection, ip: str) -> Bloqueio | None:
        """Conta a Pergunta; devolve o Bloqueio se algum limite estourou.

        Pedidos bloqueados também contam: insistir não encurta a espera.
        """
        agora = self._relogio().astimezone(FUSO)
        minuto = agora.replace(second=0, microsecond=0)
        proximo_minuto = minuto + timedelta(minutes=1)
        dia = agora.replace(hour=0, minute=0, second=0, microsecond=0)
        amanha = dia + timedelta(days=1)
        impressao = self._impressao_do_ip(ip, agora.date())

        async with conexao.transaction():
            no_minuto = await incrementar(conexao, "ip_minuto", impressao, minuto, proximo_minuto)
            if no_minuto > self._limites.por_minuto:
                espera = _segundos_ate(agora, proximo_minuto)
                return Bloqueio(
                    Motivo.LIMITE_IP,
                    "Você fez muitas perguntas em pouco tempo. "
                    f"Tente de novo em {espera} segundo{'s' if espera > 1 else ''}.",
                    espera,
                )
            if await incrementar(conexao, "ip_dia", impressao, dia, amanha) > self._limites.por_dia:
                return Bloqueio(
                    Motivo.LIMITE_IP,
                    "Você atingiu o limite de perguntas de hoje. Volte amanhã.",
                    _segundos_ate(agora, amanha),
                )
            global_hoje = await incrementar(conexao, "global_dia", "", dia, amanha)
            if global_hoje > self._limites.teto_global:
                return Bloqueio(
                    Motivo.TETO_GLOBAL,
                    "O ArtigoCerto atingiu o limite de perguntas de hoje. Volte amanhã.",
                    _segundos_ate(agora, amanha),
                )
        return None

    async def limpar_vencidos(self, conexao: AsyncConnection) -> int:
        """Apaga as janelas vencidas; roda periodicamente, fora do caminho das Perguntas."""
        return await apagar_vencidos(conexao, self._relogio())


def _segundos_ate(agora: datetime, momento: datetime) -> int:
    # Pelo timestamp (UTC): subtrair datetimes do mesmo ZoneInfo ignora mudanças de offset.
    return max(1, int(momento.timestamp() - agora.timestamp()))
