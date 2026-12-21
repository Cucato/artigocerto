"""Fusão RRF (#107): os casos de docs/conceitos/busca-lexica-e-rrf.md, seções 5 e 7."""

import pytest

from artigocerto.busca.fusao import K_RRF, fundir_por_rrf


@pytest.mark.parametrize(
    ("listas", "k", "esperado"),
    [
        pytest.param([], K_RRF, [], id="nenhuma-lista"),
        pytest.param([[], []], K_RRF, [], id="listas-vazias"),
        pytest.param([["a", "b"], []], K_RRF, ["a", "b"], id="uma-lista-vazia"),
        pytest.param([["a", "b", "c"]], K_RRF, ["a", "b", "c"], id="uma-lista-so"),
        # c está nas duas: 1/63 + 1/63 ganha do 1º lugar numa lista só (1/61).
        pytest.param([["a", "b", "c"], ["d", "e", "c"]], 60, ["c", "a", "d", "b", "e"], id="k-60"),
        # Com k = 0, o 1º lugar (1) vale mais que o 3º nas duas (1/3 + 1/3).
        pytest.param([["a", "b", "c"], ["d", "e", "c"]], 0, ["a", "d", "c", "b", "e"], id="k-0"),
        # a e c valem 1/61 cada: a primeira lista desempata. b (1/62) fica atrás de c (1/61).
        pytest.param([["a", "b"], ["c"]], K_RRF, ["a", "c", "b"], id="item-numa-lista-so"),
        # x e y valem 1/61 + 1/62 cada; x está à frente na primeira lista.
        pytest.param([["x", "y"], ["y", "x"]], K_RRF, ["x", "y"], id="empate-cruzado"),
        # Ninguém na primeira: a ordem da segunda.
        pytest.param([[], ["c", "d"]], K_RRF, ["c", "d"], id="so-na-segunda"),
    ],
)
def test_fundir(listas: list[list[str]], k: int, esperado: list[str]) -> None:
    assert fundir_por_rrf(listas, k) == esperado


def test_com_listas_de_20_o_20o_nas_duas_ganha_do_1o_numa_so() -> None:
    vetorial = [*(f"v{i}" for i in range(19)), "x"]
    lexica = [*(f"l{i}" for i in range(19)), "x"]

    fundida = fundir_por_rrf([vetorial, lexica])

    assert fundida[:3] == ["x", "v0", "l0"]


def test_o_1o_da_primeira_lista_fica_sempre_entre_os_20_fundidos() -> None:
    """O caso mais difícil para ele: a segunda lista traz os outros 19 da primeira, e mais um.

    É o argumento da seção 6 do conceito: a Recusa pelo corte da híbrida é a da vetorial.
    """
    vetorial = [f"v{i}" for i in range(20)]
    lexica = [*vetorial[1:], "l"]

    fundida = fundir_por_rrf([vetorial, lexica])

    assert fundida[19] == "v0"
    assert fundida[20] == "l"


def test_aceita_qualquer_item_que_sirva_de_chave() -> None:
    assert fundir_por_rrf([[3, 1], [1]]) == [1, 3]


def test_item_repetido_na_mesma_lista_e_erro() -> None:
    with pytest.raises(ValueError, match="lista 2"):
        fundir_por_rrf([["a"], ["b", "b"]])


def test_k_negativo_e_erro() -> None:
    with pytest.raises(ValueError, match="negativo"):
        fundir_por_rrf([["a"]], k=-1)
