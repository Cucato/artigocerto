"""Fusão de listas de busca pela posição: Reciprocal Rank Fusion (RRF).

Núcleo do RAG (CLAUDE.md, "Regra de aprendizado"); o conceito está em
docs/conceitos/busca-lexica-e-rrf.md, seção 5.
"""

from collections.abc import Hashable, Sequence

K_RRF = 60
"""O k do artigo original do RRF (Cormack, Clarke e Büttcher, 2009), ponto de partida da #105."""


def fundir_por_rrf[T: Hashable](listas: Sequence[Sequence[T]], k: int = K_RRF) -> list[T]:
    """Junta listas ordenadas numa só, pela soma de 1 / (k + posição) em cada lista.

    Função pura. O que ela garante (testes em tests/test_fusao.py):

    - A posição começa em 1. Um item que não está numa lista não ganha nada dela.
    - Devolve todos os itens das listas, da maior pontuação para a menor; quem chama corta.
    - Empate: vem antes o que tem a melhor posição na primeira lista; quem não está nela vem
      depois, pela posição na segunda, e assim por diante. Na busca híbrida, a primeira lista é
      a vetorial, a de produção, e é ela que desempata (seção 5.3).
    - Listas vazias, ou nenhuma lista, dão uma lista vazia.
    - Um item repetido dentro da mesma lista é erro da busca: `ValueError`, em vez de somar duas
      vezes. Um `k` negativo também, porque 1 / (k + 1) poderia dividir por zero.
    """
    if k < 0:
        raise ValueError(f"k = {k}: o k do RRF não pode ser negativo")
    pontuacoes: dict[T, float] = {}
    for numero, lista in enumerate(listas, 1):
        if len(set(lista)) != len(lista):
            raise ValueError(f"a lista {numero} tem um item repetido")
        for posicao, item in enumerate(lista, 1):
            pontuacoes[item] = pontuacoes.get(item, 0.0) + 1 / (k + posicao)
    # O dicionário guarda a ordem de inserção (primeira lista, depois os novos da segunda...), e
    # `sorted` é estável: no empate, fica essa ordem.
    return sorted(pontuacoes, key=lambda item: -pontuacoes[item])
