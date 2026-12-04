"""Verificação anti-robô Cloudflare Turnstile, só quando `TURNSTILE_ATIVO=true` (fase 5).

O widget que gera o token no front entra na fase 5, junto com a chave do site; até lá, ligar
o Turnstile bloqueia todas as Perguntas.
"""

import logging

import httpx2

URL_VERIFICACAO = "https://challenges.cloudflare.com/turnstile/v0/siteverify"
registro = logging.getLogger(__name__)


class VerificadorTurnstile:
    def __init__(self, segredo: str, transporte: httpx2.AsyncBaseTransport | None = None) -> None:
        if not segredo:
            raise ValueError("TURNSTILE_ATIVO exige TURNSTILE_SEGREDO")
        self._segredo = segredo
        self._http = httpx2.AsyncClient(timeout=10.0, transport=transporte)

    async def verificar(self, token: str | None) -> bool:
        if not token:
            return False
        try:
            # Sem o IP do cliente (`remoteip` é opcional): ele não sai do servidor (LGPD).
            resposta_http = await self._http.post(
                URL_VERIFICACAO, data={"secret": self._segredo, "response": token}
            )
            resposta_http.raise_for_status()
            return bool(resposta_http.json().get("success"))
        except (httpx2.HTTPError, ValueError):
            # Falha da Cloudflare não derruba o serviço: os limites por IP e o teto global
            # continuam valendo.
            registro.warning("verificação do Turnstile indisponível; Pergunta liberada")
            return True

    async def fechar(self) -> None:
        await self._http.aclose()
