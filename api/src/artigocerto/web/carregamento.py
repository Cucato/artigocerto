"""Carga do modelo de embedding em segundo plano: a API responde `/saude` enquanto ele carrega."""

import threading
from collections.abc import Callable

from artigocerto.busca.embedding import Vetorizador


class CarregamentoDoModelo:
    def __init__(self, carregar: Callable[[], Vetorizador]) -> None:
        self._carregar = carregar
        self._pronto = threading.Event()
        self.vetorizador: Vetorizador | None = None
        self.erro: str | None = None

    def iniciar(self) -> None:
        threading.Thread(target=self._executar, name="carga-do-modelo", daemon=True).start()

    def _executar(self) -> None:
        try:
            self.vetorizador = self._carregar()
        except Exception as erro:  # o motivo aparece em /pronto
            self.erro = str(erro)
        finally:
            self._pronto.set()

    @property
    def pronto(self) -> bool:
        return self.vetorizador is not None

    def aguardar(self, segundos: float) -> bool:
        return self._pronto.wait(segundos)
