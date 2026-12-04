"""Verificação anti-robô Cloudflare Turnstile, só quando `TURNSTILE_ATIVO=true` (fase 5)."""

import httpx2

URL_VERIFICACAO = "https://challenges.cloudflare.com/turnstile/v0/siteverify"


class VerificadorTurnstile:
    def __init__(self, segredo: str, transporte: httpx2.AsyncBaseTransport | None = None) -> None:
        self._segredo = segredo
        self._http = httpx2.AsyncClient(timeout=10.0, transport=transporte)

    async def verificar(self, token: str | None) -> bool:
        if not token:
            return False
        # Sem o IP do cliente (`remoteip` é opcional): ele não sai do servidor (LGPD).
        resposta_http = await self._http.post(
            URL_VERIFICACAO, data={"secret": self._segredo, "response": token}
        )
        return resposta_http.is_success and bool(resposta_http.json().get("success"))

    async def fechar(self) -> None:
        await self._http.aclose()
