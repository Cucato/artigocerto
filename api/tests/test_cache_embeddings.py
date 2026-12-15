"""Cache de embeddings do CI: por hash do texto do Trecho e do modelo (issues #18 e #79)."""

import dataclasses
import re
import sys
from pathlib import Path

import numpy as np
import psycopg
import pytest
from typer.testing import CliRunner

from artigocerto.__main__ import app
from artigocerto.busca.cache_embeddings import VetorizadorComCache
from artigocerto.busca.embedding import Vetores
from artigocerto.busca.indexacao import indexar
from tests.apoio import VetorizadorFalso, um_trecho_por_artigo


class VetorizadorContado(VetorizadorFalso):
    """O VetorizadorFalso, anotando cada texto que passou pelo "modelo"."""

    def __init__(self) -> None:
        self.vetorizados: list[str] = []

    def vetorizar_trechos(self, trechos: list[str]) -> Vetores:
        self.vetorizados += trechos
        return super().vetorizar_trechos(trechos)


def test_segunda_execucao_nao_passa_nada_pelo_modelo(tmp_path: Path) -> None:
    trechos = ["Art. 49. O consumidor pode desistir", "Art. 18. Os fornecedores respondem"]
    primeira = VetorizadorComCache(VetorizadorContado(), tmp_path)
    vetores_frescos = primeira.vetorizar_trechos(trechos)

    modelo = VetorizadorContado()
    segunda = VetorizadorComCache(modelo, tmp_path)
    vetores_do_cache = segunda.vetorizar_trechos(trechos)

    assert modelo.vetorizados == []
    assert (segunda.reaproveitados, segunda.calculados) == (2, 0)
    np.testing.assert_array_equal(vetores_do_cache, vetores_frescos)
    assert vetores_do_cache.dtype == np.float32


def test_so_o_trecho_alterado_passa_pelo_modelo(tmp_path: Path) -> None:
    VetorizadorComCache(VetorizadorContado(), tmp_path).vetorizar_trechos(
        ["Art. 49. caput", "Art. 18. caput"]
    )

    modelo = VetorizadorContado()
    cache = VetorizadorComCache(modelo, tmp_path)
    vetores = cache.vetorizar_trechos(["Art. 49. caput", "Art. 18. caput alterado"])

    assert modelo.vetorizados == ["Art. 18. caput alterado"]
    assert (cache.reaproveitados, cache.calculados) == (1, 1)
    np.testing.assert_array_equal(
        vetores, VetorizadorFalso().vetorizar_trechos(["Art. 49. caput", "Art. 18. caput alterado"])
    )


def test_outro_modelo_nao_reaproveita_vetores(tmp_path: Path) -> None:
    VetorizadorComCache(VetorizadorContado(), tmp_path).vetorizar_trechos(["Art. 49. caput"])

    # Mesmo texto, outro prompt de tarefa: o vetor muda, então o cache não pode servir.
    modelo = VetorizadorContado()
    modelo.identidade = dataclasses.replace(VetorizadorFalso.identidade, prompt_trecho="doc: ")
    cache = VetorizadorComCache(modelo, tmp_path)
    cache.vetorizar_trechos(["Art. 49. caput"])

    assert modelo.vetorizados == ["Art. 49. caput"]
    assert len(list(tmp_path.glob("*.npz"))) == 2


def test_outro_codigo_de_vetorizador_usa_outro_arquivo(tmp_path: Path) -> None:
    # Mesma identidade, código diferente (aqui, outra classe em outro arquivo): o truncamento ou
    # a normalização podem ter mudado sem a identidade mudar.
    assert VetorizadorContado.identidade == VetorizadorFalso.identidade
    assert (
        VetorizadorComCache(VetorizadorContado(), tmp_path).arquivo
        != VetorizadorComCache(VetorizadorFalso(), tmp_path).arquivo
    )


def test_trechos_com_o_mesmo_texto_passam_uma_vez_pelo_modelo(tmp_path: Path) -> None:
    modelo = VetorizadorContado()
    cache = VetorizadorComCache(modelo, tmp_path)

    vetores = cache.vetorizar_trechos(["Parágrafo único. (Vetado).", "Parágrafo único. (Vetado)."])

    assert modelo.vetorizados == ["Parágrafo único. (Vetado)."]
    np.testing.assert_array_equal(vetores[0], vetores[1])


def test_cache_guarda_so_os_trechos_da_ultima_execucao(tmp_path: Path) -> None:
    VetorizadorComCache(VetorizadorContado(), tmp_path).vetorizar_trechos(["antigo", "mantido"])
    VetorizadorComCache(VetorizadorContado(), tmp_path).vetorizar_trechos(["mantido"])

    modelo = VetorizadorContado()
    VetorizadorComCache(modelo, tmp_path).vetorizar_trechos(["antigo", "mantido"])

    assert modelo.vetorizados == ["antigo"]


class VetorizadorQueCai(VetorizadorContado):
    """Passa no modelo o primeiro bloco e cai no segundo, como um `indexar` que estourou o tempo."""

    def vetorizar_trechos(self, trechos: list[str]) -> Vetores:
        if self.vetorizados:
            raise TimeoutError("o CI estourou o tempo")
        return super().vetorizar_trechos(trechos)


def test_indexar_interrompido_deixa_no_cache_o_que_ja_calculou(tmp_path: Path) -> None:
    trechos = ["Art. 1º", "Art. 2º", "Art. 3º", "Art. 4º", "Art. 5º"]
    with pytest.raises(TimeoutError):
        VetorizadorComCache(VetorizadorQueCai(), tmp_path, gravar_a_cada=2).vetorizar_trechos(
            trechos
        )

    modelo = VetorizadorContado()
    cache = VetorizadorComCache(modelo, tmp_path, gravar_a_cada=2)
    vetores = cache.vetorizar_trechos(trechos)

    assert modelo.vetorizados == ["Art. 3º", "Art. 4º", "Art. 5º"]
    assert (cache.reaproveitados, cache.calculados) == (2, 3)
    np.testing.assert_array_equal(vetores, VetorizadorFalso().vetorizar_trechos(trechos))


def test_blocos_vao_do_trecho_mais_curto_ao_mais_longo(tmp_path: Path) -> None:
    modelo = VetorizadorContado()
    trechos = ["Art. 3º longo, longo", "Art. 1º", "Art. 2º médio"]

    vetores = VetorizadorComCache(modelo, tmp_path, gravar_a_cada=1).vetorizar_trechos(trechos)

    assert modelo.vetorizados == ["Art. 1º", "Art. 2º médio", "Art. 3º longo, longo"]
    np.testing.assert_array_equal(vetores, VetorizadorFalso().vetorizar_trechos(trechos))


@pytest.mark.skipif(sys.platform == "win32", reason="permissões POSIX")
def test_cache_gravado_e_legivel_por_outro_usuario(tmp_path: Path) -> None:
    # No e2e, o root do container grava; o usuário do runner lê para guardar no Actions.
    cache = VetorizadorComCache(VetorizadorContado(), tmp_path)
    cache.vetorizar_trechos(["Art. 49. caput"])

    assert cache.arquivo.stat().st_mode & 0o777 == 0o644


def test_cache_ilegivel_vira_aviso_e_e_recalculado(tmp_path: Path) -> None:
    cache = VetorizadorComCache(VetorizadorContado(), tmp_path)
    cache.arquivo.write_bytes(b"isto nao e um npz")

    modelo = VetorizadorContado()
    recuperado = VetorizadorComCache(modelo, tmp_path)
    recuperado.vetorizar_trechos(["Art. 49. caput"])

    assert len(recuperado.avisos) == 1
    assert "ilegível" in recuperado.avisos[0]
    assert modelo.vetorizados == ["Art. 49. caput"]
    assert VetorizadorComCache(VetorizadorContado(), tmp_path).avisos == []


def test_cache_com_outra_dimensao_e_descartado(tmp_path: Path) -> None:
    cache = VetorizadorComCache(VetorizadorContado(), tmp_path)
    np.savez(cache.arquivo, chaves=np.array(["x" * 64]), vetores=np.zeros((1, 8), np.float32))

    assert len(VetorizadorComCache(VetorizadorContado(), tmp_path).avisos) == 1


def test_cache_vazio_no_disco_vira_aviso(tmp_path: Path) -> None:
    VetorizadorComCache(VetorizadorContado(), tmp_path).arquivo.write_bytes(b"")

    assert len(VetorizadorComCache(VetorizadorContado(), tmp_path).avisos) == 1


def test_acervo_sem_trechos_nao_apaga_o_cache(tmp_path: Path) -> None:
    VetorizadorComCache(VetorizadorContado(), tmp_path).vetorizar_trechos(["Art. 49. caput"])

    vazio = VetorizadorComCache(VetorizadorContado(), tmp_path).vetorizar_trechos([])

    modelo = VetorizadorContado()
    VetorizadorComCache(modelo, tmp_path).vetorizar_trechos(["Art. 49. caput"])
    assert vazio.shape == (0, 4)
    assert modelo.vetorizados == []


def test_nada_mudou_nada_e_regravado(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    VetorizadorComCache(VetorizadorContado(), tmp_path).vetorizar_trechos(["a", "b"])
    gravacoes: list[None] = []
    monkeypatch.setattr(VetorizadorComCache, "_gravar", lambda _: gravacoes.append(None))

    VetorizadorComCache(VetorizadorContado(), tmp_path).vetorizar_trechos(["b", "a"])

    assert gravacoes == []


def test_falha_ao_gravar_vira_aviso_e_os_vetores_saem_mesmo_assim(tmp_path: Path) -> None:
    ocupado = tmp_path / "ocupado"
    ocupado.write_text("um arquivo onde deveria estar o diretório do cache")
    trechos = ["Art. 49. caput", "Art. 18. caput"]
    cache = VetorizadorComCache(VetorizadorContado(), ocupado, gravar_a_cada=1)

    vetores = cache.vetorizar_trechos(trechos)

    np.testing.assert_array_equal(vetores, VetorizadorFalso().vetorizar_trechos(trechos))
    assert len(cache.avisos) == 1
    assert "não gravado" in cache.avisos[0]
    assert list(tmp_path.iterdir()) == [ocupado]


def test_perguntas_e_contagem_de_tokens_nao_passam_pelo_cache(tmp_path: Path) -> None:
    cache = VetorizadorComCache(VetorizadorContado(), tmp_path)

    np.testing.assert_array_equal(
        cache.vetorizar_perguntas(["posso devolver?"]),
        VetorizadorFalso().vetorizar_perguntas(["posso devolver?"]),
    )
    assert cache.contar_tokens("Art. 49. caput") == 3
    assert not cache.arquivo.exists()


def test_indexacao_com_cache_tem_os_mesmos_embeddings(
    banco_com_acervo: str, tmp_path: Path
) -> None:
    with psycopg.connect(banco_com_acervo, autocommit=True) as conexao:
        sem_cache = indexar(conexao, VetorizadorFalso(), um_trecho_por_artigo)
        com_cache = indexar(
            conexao, VetorizadorComCache(VetorizadorFalso(), tmp_path), um_trecho_por_artigo
        )
        diferentes = conexao.execute(
            """
            SELECT count(*)
            FROM trecho a
            LEFT JOIN trecho b ON b.indexacao_id = %s AND b.artigo_id = a.artigo_id
            WHERE a.indexacao_id = %s AND a.embedding IS DISTINCT FROM b.embedding
            """,
            (com_cache.indexacao_id, sem_cache.indexacao_id),
        ).fetchone()

    assert com_cache.trechos == sem_cache.trechos
    assert diferentes == (0,)


def test_comando_indexar_com_cache_reaproveita_na_segunda_vez(
    banco_com_acervo: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("DATABASE_URL", banco_com_acervo)
    monkeypatch.setattr("artigocerto.__main__.Embedder", lambda *_: VetorizadorFalso())
    comando = ["indexar", "--cache-embeddings", str(tmp_path / "cache")]

    primeira = CliRunner().invoke(app, comando, catch_exceptions=False)
    segunda = CliRunner().invoke(app, comando, catch_exceptions=False)

    assert primeira.exit_code == segunda.exit_code == 0, primeira.output + segunda.output
    contagem = re.compile(r"Cache de embeddings: (\d+) reaproveitados, (\d+) calculados")
    [(reaproveitados_1, calculados_1)] = contagem.findall(primeira.output)
    [(reaproveitados_2, calculados_2)] = contagem.findall(segunda.output)
    assert int(calculados_1) > 0
    assert (reaproveitados_1, reaproveitados_2, calculados_2) == ("0", calculados_1, "0")
