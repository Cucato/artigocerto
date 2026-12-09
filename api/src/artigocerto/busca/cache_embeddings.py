"""Cache de embeddings dos Trechos, por hash do texto e do modelo (issue #18).

O CI noturno sobe um banco vazio, carrega o snapshot e indexa tudo de novo a cada execução.
Sem cache, vetorizaria o Acervo inteiro toda noite, mesmo sem nenhum Trecho ter mudado.

Um arquivo por modelo. O nome é o hash de tudo que decide o vetor além do texto: a identidade
que a Indexação registra (arquivos, runtime, prompts, dimensão), o código-fonte do vetorizador
(truncamento, pooling, normalização) e as versões das bibliotecas. Dentro dele, cada vetor fica
sob o sha256 do texto do Trecho. Mudou qualquer uma dessas coisas, muda o arquivo, e nenhum
vetor antigo é reaproveitado por engano.
"""

import dataclasses
import hashlib
import inspect
import json
import os
import tempfile
import zipfile
from importlib import metadata
from pathlib import Path

import numpy as np
import numpy.typing as npt

from artigocerto.busca.embedding import Vetores, Vetorizador

Vetor = npt.NDArray[np.float32]

_BIBLIOTECAS = ("numpy", "onnxruntime", "tokenizers")


def _hash_do_modelo(vetorizador: Vetorizador) -> str:
    fonte = inspect.getsourcefile(type(vetorizador))
    canonica = json.dumps(
        {
            "identidade": dataclasses.asdict(vetorizador.identidade),
            "codigo": hashlib.sha256(Path(fonte).read_bytes()).hexdigest() if fonte else None,
            "bibliotecas": {nome: metadata.version(nome) for nome in _BIBLIOTECAS},
        },
        sort_keys=True,
        ensure_ascii=False,
    )
    return hashlib.sha256(canonica.encode()).hexdigest()


def _hash_do_texto(texto: str) -> str:
    return hashlib.sha256(texto.encode()).hexdigest()


class VetorizadorComCache:
    """Embrulha um Vetorizador: Trechos já vistos saem do cache, só os novos passam no modelo.

    Ao gravar, o arquivo fica só com os Trechos usados neste processo. Um Trecho que saiu do
    Acervo sai do cache na Indexação seguinte, e o arquivo não cresce sem limite.

    Um cache ilegível ou que não pôde ser gravado só custa tempo: vira um aviso em `avisos`, e
    os vetores são calculados pelo modelo.
    """

    def __init__(self, vetorizador: Vetorizador, diretorio: Path) -> None:
        self._vetorizador = vetorizador
        self.identidade = vetorizador.identidade
        self.arquivo = diretorio / f"{_hash_do_modelo(vetorizador)}.npz"
        self.reaproveitados = 0
        self.calculados = 0
        self.avisos: list[str] = []
        self._guardados = self._ler()
        self._no_arquivo = set(self._guardados)
        self._usados: dict[str, Vetor] = {}

    def contar_tokens(self, texto: str) -> int:
        return self._vetorizador.contar_tokens(texto)

    def vetorizar_perguntas(self, perguntas: list[str]) -> Vetores:
        return self._vetorizador.vetorizar_perguntas(perguntas)

    def vetorizar_trechos(self, trechos: list[str]) -> Vetores:
        if not trechos:
            # Um Acervo vazio (banco errado, snapshot quebrado) não pode apagar o cache.
            return self._vetorizador.vetorizar_trechos([])
        chaves = [_hash_do_texto(t) for t in trechos]
        # Chaves de dict: dois Trechos com o mesmo texto passam uma vez só pelo modelo.
        faltam = {c: t for c, t in zip(chaves, trechos, strict=True) if c not in self._guardados}
        novos = self._vetorizador.vetorizar_trechos(list(faltam.values()))
        self._guardados.update(zip(faltam, novos, strict=True))
        self.calculados += len(faltam)
        self.reaproveitados += len(set(chaves)) - len(faltam)

        vetores = np.zeros((len(trechos), self.identidade.dimensao), dtype=np.float32)
        for i, chave in enumerate(chaves):
            self._usados[chave] = self._guardados[chave]
            vetores[i] = self._usados[chave]
        if set(self._usados) != self._no_arquivo:
            self._gravar()
        return vetores

    def _ler(self) -> dict[str, Vetor]:
        if not self.arquivo.exists():
            return {}
        try:
            with np.load(self.arquivo, allow_pickle=False) as dados:
                chaves, vetores = dados["chaves"], dados["vetores"]
            if vetores.dtype != np.float32 or vetores.shape != (
                len(chaves),
                self.identidade.dimensao,
            ):
                raise ValueError(f"formato inesperado: {vetores.dtype} {vetores.shape}")
        except (OSError, EOFError, ValueError, KeyError, zipfile.BadZipFile) as erro:
            self.avisos.append(f"cache de embeddings ilegível ({erro}); recalculando tudo")
            return {}
        return dict(zip(chaves.tolist(), vetores, strict=True))

    def _gravar(self) -> None:
        parcial = None
        try:
            self.arquivo.parent.mkdir(parents=True, exist_ok=True)
            # Nome temporário único: dois `indexar` ao mesmo tempo não escrevem no mesmo arquivo.
            descritor, nome = tempfile.mkstemp(
                dir=self.arquivo.parent, prefix=self.arquivo.name, suffix=".parcial"
            )
            parcial = Path(nome)
            with os.fdopen(descritor, "wb") as saida:
                np.savez(
                    saida,
                    chaves=np.array(list(self._usados), dtype="U64"),
                    vetores=np.array(list(self._usados.values()), dtype=np.float32).reshape(
                        len(self._usados), self.identidade.dimensao
                    ),
                )
            # Troca atômica: uma execução interrompida não deixa um cache pela metade.
            parcial.replace(self.arquivo)
        except OSError as erro:
            if parcial is not None:
                parcial.unlink(missing_ok=True)
            self.avisos.append(f"cache de embeddings não gravado ({erro})")
            return
        self._no_arquivo = set(self._usados)
