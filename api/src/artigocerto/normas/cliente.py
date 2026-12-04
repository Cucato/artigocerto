"""Cliente da API pública (não documentada) do normas.leg.br."""

import json
import time
from typing import Any

import httpx2

URL_BASE = "https://normas.leg.br"


class UrnInexistente(Exception):
    """O normas.leg.br não conhece a URN pedida."""

    def __init__(self, urn: str) -> None:
        super().__init__(f"o normas.leg.br não conhece a URN {urn}; confira o manifesto")


class ClienteNormasLegBr:
    def __init__(
        self,
        pausa_segundos: float = 2.0,
        url_base: str = URL_BASE,
        transporte: httpx2.BaseTransport | None = None,
    ) -> None:
        self._pausa = pausa_segundos
        self._ultima_requisicao: float | None = None
        self._http = httpx2.Client(
            base_url=url_base,
            timeout=60.0,
            headers={"User-Agent": "ArtigoCerto/0.1 (+https://github.com/Cucato/artigocerto)"},
            transport=transporte,
        )

    def _get(self, url: str, **parametros: str) -> bytes:
        # Pausa entre requisições para não sobrecarregar o servidor.
        if self._ultima_requisicao is not None:
            espera = self._pausa - (time.monotonic() - self._ultima_requisicao)
            if espera > 0:
                time.sleep(espera)
        resposta_http = self._http.get(url, params=parametros or None)
        self._ultima_requisicao = time.monotonic()
        resposta_http.raise_for_status()
        return resposta_http.content

    def baixar_norma(self, urn: str) -> bytes:
        bruto = self._get("/api/public/normas", urn=urn, tipo_documento="maior-detalhe")
        dados: dict[str, Any] = json.loads(bruto)
        # Para uma URN desconhecida, a API responde 200 só com {"urn": ...}.
        if dados.get("legislationIdentifier") != urn:
            raise UrnInexistente(urn)
        return bruto

    def baixar(self, url: str) -> bytes:
        return self._get(url)

    def fechar(self) -> None:
        self._http.close()
