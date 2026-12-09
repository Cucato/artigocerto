"""Carga do modelo de embedding em segundo plano: a API responde `/saude` enquanto ele carrega."""

import logging
import threading
from collections.abc import Callable

from artigocerto.busca.embedding import Vetorizador

registro = logging.getLogger(__name__)


class CarregamentoDoModelo:
    def __init__(self, carregar: Callable[[], Vetorizador]) -> None:
        self._carregar = carregar
        self._terminou = threading.Event()
        self._iniciado = False
        self.vetorizador: Vetorizador | None = None
        self.erro: str | None = None

    def iniciar(self) -> None:
        if self._iniciado:
            return
        self._iniciado = True
        threading.Thread(target=self._executar, name="carga-do-modelo", daemon=True).start()

    def _executar(self) -> None:
        try:
            self.vetorizador = self._carregar()
        except Exception as erro:
            self.erro = str(erro)
            # A mensagem vai explícita: o log descarta a das exceções (ver web/privacidade.py).
            registro.exception("falha ao carregar o modelo de embedding: %s", self.erro)
        finally:
            self._terminou.set()

    @property
    def pronto(self) -> bool:
        """O modelo carregou com sucesso."""
        return self.vetorizador is not None

    def aguardar(self, segundos: float) -> bool:
        """Espera a carga terminar (com sucesso ou erro); False se o tempo acabar antes."""
        return self._terminou.wait(segundos)
