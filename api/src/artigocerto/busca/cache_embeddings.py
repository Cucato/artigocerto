"""Cache de embeddings dos Trechos, por hash do texto e do modelo (issues #18 e #79).

O CI noturno e o e2e sobem um banco vazio, carregam o snapshot e indexam tudo de novo a cada
execução. Sem cache, vetorizariam o Acervo inteiro a cada vez, mesmo sem nenhum Trecho ter mudado.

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

    def __init__(self, vetorizador: Vetorizador, diretorio: Path, gravar_a_cada: int = 256) -> None:
        self._vetorizador = vetorizador
        self._gravar_a_cada = gravar_a_cada
        self.identidade = vetorizador.identidade
        self.arquivo = diretorio / f"{_hash_do_modelo(vetorizador)}.npz"
        self.reaproveitados = 0
        self.calculados = 0
        self.avisos: list[str] = []
        self._guardados = self._ler()
        self._no_arquivo = set(self._guardados)
        self._usados: dict[str, Vetor] = {}
        self._gravacao_falhou = False

    def contar_tokens(self, texto: str) -> int:
        return self._vetorizador.contar_tokens(texto)

    def posicoes_dos_tokens(self, texto: str) -> list[tuple[int, int]]:
        return self._vetorizador.posicoes_dos_tokens(texto)

    def vetorizar_perguntas(self, perguntas: list[str]) -> Vetores:
        return self._vetorizador.vetorizar_perguntas(perguntas)

    def vetorizar_trechos(self, trechos: list[str]) -> Vetores:
        if not trechos:
            # Um Acervo vazio (banco errado, snapshot quebrado) não pode apagar o cache.
            return self._vetorizador.vetorizar_trechos([])
        chaves = [_hash_do_texto(t) for t in trechos]
        # Chaves de dict: dois Trechos com o mesmo texto passam uma vez só pelo modelo.
        faltam = {c: t for c, t in zip(chaves, trechos, strict=True) if c not in self._guardados}
        self._usados.update((c, self._guardados[c]) for c in chaves if c not in faltam)
        self.reaproveitados += len(set(chaves)) - len(faltam)

        # Em blocos, gravando o cache a cada um: um `indexar` interrompido (o CI estourou o tempo)
        # deixa no arquivo o que já calculou, e a execução seguinte continua dali. Os blocos vão
        # do texto mais curto ao mais longo, para que cada um junte textos de comprimento
        # parecido; dentro do bloco, o Embedder monta os lotes pelo orçamento de posições. Os
        # lotes podem sair diferentes dos de uma chamada só, e os vetores, na última casa
        # (docs/conceitos/embeddings-e-cosseno.md, seção 7).
        pendentes = sorted(faltam, key=lambda c: len(faltam[c]))
        for inicio in range(0, len(pendentes), self._gravar_a_cada):
            bloco = pendentes[inicio : inicio + self._gravar_a_cada]
            novos = self._vetorizador.vetorizar_trechos([faltam[c] for c in bloco])
            self._guardados.update(zip(bloco, novos, strict=True))
            self._usados.update(zip(bloco, novos, strict=True))
            self.calculados += len(bloco)
            self._gravar()
        if set(self._usados) != self._no_arquivo:
            self._gravar()

        vetores = np.zeros((len(trechos), self.identidade.dimensao), dtype=np.float32)
        for i, chave in enumerate(chaves):
            vetores[i] = self._usados[chave]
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
        if self._gravacao_falhou:
            # Um diretório que recusou um bloco recusa os seguintes: um aviso basta.
            return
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
            # O mkstemp cria o arquivo só para o dono. No e2e quem grava é o root do container da
            # API, e quem guarda o cache no Actions é o usuário do runner: ele precisa ler.
            parcial.chmod(0o644)
            # Troca atômica: uma execução interrompida não deixa um cache pela metade.
            parcial.replace(self.arquivo)
        except OSError as erro:
            if parcial is not None:
                parcial.unlink(missing_ok=True)
            self.avisos.append(f"cache de embeddings não gravado ({erro})")
            self._gravacao_falhou = True
            return
        self._no_arquivo = set(self._usados)
