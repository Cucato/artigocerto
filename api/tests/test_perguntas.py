"""Costura A: `POST /perguntas` de ponta a ponta.

PostgreSQL real com o Acervo das fixtures, embedding ONNX real, chunking v1, busca exata e
montagem do prompt de verdade; só o LLM é o roteirizado, que devolve o JSON pedido pelo teste.
"""

import json
import logging
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import psycopg
import pytest
from fastapi.testclient import TestClient

from artigocerto.busca.embedding import Embedder
from artigocerto.config import Configuracao
from artigocerto.resposta.llm import LLMRoteirizado
from artigocerto.web.app import MENSAGEM_ERRO, criar_app
from tests.apoio import ativar, ativar_indexacao_vazia

ARREPENDIMENTO = "Comprei pela internet e me arrependi, posso devolver?"
VIOLENCIA = "Meu marido me humilha e controla o meu dinheiro. Isso é violência doméstica?"
LEI_8078 = "Lei nº 8.078, de 11 de setembro de 1990"


@pytest.fixture
def llm() -> LLMRoteirizado:
    return LLMRoteirizado([])


def abrir_cliente(
    url_banco: str, embedder: Embedder, llm: LLMRoteirizado, **config: Any
) -> TestClient:
    app = criar_app(
        Configuracao(database_url=url_banco, **config),
        carregar_vetorizador=lambda: embedder,
        llm=llm,
    )
    return TestClient(app)


@pytest.fixture
def cliente_real(
    url_banco: str, embedder: Embedder, indexacao_real: int, llm: LLMRoteirizado
) -> Iterator[TestClient]:
    ativar(url_banco, indexacao_real)
    with abrir_cliente(url_banco, embedder, llm) as cliente:
        assert cliente.app.state.carregamento.aguardar(30)  # type: ignore[attr-defined]
        yield cliente


def resposta_do_llm(texto: str, *citacoes: tuple[int, list[str]]) -> dict[str, Any]:
    return {
        "encontrou": True,
        "resposta": texto,
        "citacoes": [{"marcador": m, "dispositivos": ids} for m, ids in citacoes],
    }


def contexto_enviado(llm: LLMRoteirizado) -> str:
    """A mensagem do usuário que chegou ao LLM: os Trechos recuperados e a Pergunta."""
    return llm.pedidos[-1].mensagens[-1].conteudo


def perguntar(cliente: TestClient, pergunta: str) -> dict[str, Any]:
    retorno = cliente.post("/perguntas", json={"pergunta": pergunta})
    assert retorno.status_code == 200, retorno.text
    return retorno.json()  # type: ignore[no-any-return]


def test_resposta_traz_o_texto_do_llm_e_cartoes_montados_do_banco(
    cliente_real: TestClient, llm: LLMRoteirizado
) -> None:
    llm.roteiro.append(
        resposta_do_llm("Você pode desistir da compra em até 7 dias [1].", (1, ["cdc:art49_cpt"]))
    )

    corpo = perguntar(cliente_real, ARREPENDIMENTO)

    assert 'id="cdc:art49_cpt"' in contexto_enviado(llm)
    assert ARREPENDIMENTO in contexto_enviado(llm)
    assert corpo["tipo"] == "resposta"
    assert corpo["texto"] == "Você pode desistir da compra em até 7 dias [1]."
    assert corpo["cartoes"] == [
        {
            "marcador": 1,
            "norma_nome_oficial": LEI_8078,
            "norma_apelido": "CDC",
            "artigo_rotulo": "Art. 49.",
            "notas_alteracao": [],
            "dispositivos": [
                {
                    "id": "cdc:art49_cpt",
                    "rotulo": "caput",
                    "texto_vigente": (
                        "O consumidor pode desistir do contrato, no prazo de 7 dias a contar de "
                        "sua assinatura ou do ato de recebimento do produto ou serviço, sempre "
                        "que a contratação de fornecimento de produtos e serviços ocorrer fora do "
                        "estabelecimento comercial, especialmente por telefone ou a domicílio."
                    ),
                    "notas_alteracao": [],
                    "destacado": False,
                },
                {
                    "id": "cdc:art49_par1u",
                    "rotulo": "Parágrafo único.",
                    "texto_vigente": (
                        "Se o consumidor exercitar o direito de arrependimento previsto neste "
                        "artigo, os valores eventualmente pagos, a qualquer título, durante o "
                        "prazo de reflexão, serão devolvidos, de imediato, monetariamente "
                        "atualizados."
                    ),
                    "notas_alteracao": [],
                    "destacado": False,
                },
            ],
            "link_normas_leg_br": (
                "https://normas.leg.br/?urn=urn:lex:br:federal:lei:1990-09-11;8078!art49"
            ),
            "link_planalto": "https://www.planalto.gov.br/ccivil_03/leis/l8078.htm#art49",
            "consultada_em": "2026-12-03",
        }
    ]


def test_recusa_quando_o_llm_diz_que_nao_encontrou_base(
    cliente_real: TestClient, llm: LLMRoteirizado
) -> None:
    llm.roteiro.append({"encontrou": False, "resposta": "", "citacoes": []})

    corpo = perguntar(cliente_real, "Posso trocar um presente que ganhei e não gostei?")

    assert len(llm.pedidos) == 1
    assert corpo["tipo"] == "recusa"
    assert corpo["mensagem"].startswith("Não encontrei base nas normas que o ArtigoCerto conhece")
    assert "estaduais ou municipais" in corpo["mensagem"]
    assert corpo["link_acervo"] == "/acervo"


def test_recusa_quando_o_llm_diz_que_encontrou_mas_nao_cita_nada(
    cliente_real: TestClient, llm: LLMRoteirizado
) -> None:
    llm.roteiro.append(resposta_do_llm("Você pode devolver o produto."))

    assert perguntar(cliente_real, ARREPENDIMENTO)["tipo"] == "recusa"


def test_recusa_quando_todos_os_ids_sao_inventados(
    cliente_real: TestClient, llm: LLMRoteirizado
) -> None:
    llm.roteiro.append(
        resposta_do_llm(
            "O art. 500 do CDC garante a devolução em dobro [1].",
            (1, ["cdc:art500_cpt", "inventado"]),
        )
    )

    assert perguntar(cliente_real, ARREPENDIMENTO)["tipo"] == "recusa"


def test_ids_fora_dos_recuperados_sao_descartados_e_os_validos_ficam(
    cliente_real: TestClient, llm: LLMRoteirizado, caplog: pytest.LogCaptureFixture
) -> None:
    # lgpd:art1_cpt existe no Acervo, mas não foi recuperado para esta Pergunta: também é
    # inválido, porque o LLM não o viu.
    llm.roteiro.append(
        resposta_do_llm(
            "Você pode desistir em 7 dias [1]. O valor volta corrigido [2]. E mais [3].",
            (1, ["cdc:art49_cpt", "cdc:art500_cpt"]),
            (2, ["cdc:art49_par1u"]),
            (3, ["lgpd:art1_cpt"]),
        )
    )

    with caplog.at_level(logging.INFO, logger="artigocerto"):
        corpo = perguntar(cliente_real, ARREPENDIMENTO)

    # Contadas no log estruturado, para medir a alucinação de Citação; os ids válidos também.
    [registro] = [r for r in caplog.records if r.getMessage() == "pergunta"]
    assert registro.citacoes_invalidas == 2  # type: ignore[attr-defined]
    assert registro.citacoes == ["cdc:art49_cpt", "cdc:art49_par1u"]  # type: ignore[attr-defined]
    assert registro.recusa is False  # type: ignore[attr-defined]
    assert ARREPENDIMENTO not in caplog.text
    assert 'id="lgpd:art1_cpt"' not in contexto_enviado(llm)
    assert corpo["tipo"] == "resposta"
    [cartao] = corpo["cartoes"]
    assert (cartao["marcador"], cartao["artigo_rotulo"]) == (1, "Art. 49.")
    # O marcador que ficou sem Citação válida sai do texto: não apontaria para cartão nenhum.
    assert (
        corpo["texto"] == "Você pode desistir em 7 dias [1]. O valor volta corrigido [1]. E mais."
    )


def test_um_cartao_por_artigo_mesmo_com_varias_citacoes_dele(
    cliente_real: TestClient, llm: LLMRoteirizado
) -> None:
    # O Qwen3 real faz uma Citação por Dispositivo: sem isto, três cartões iguais do art. 49.
    llm.roteiro.append(
        resposta_do_llm(
            "Você tem 7 dias [1]. O dinheiro volta [2]. Corrigido [3].",
            (1, ["cdc:art49_cpt"]),
            (2, ["cdc:art49_par1u"]),
            (3, ["cdc:art49_par1u"]),
        )
    )

    corpo = perguntar(cliente_real, ARREPENDIMENTO)

    [cartao] = corpo["cartoes"]
    assert cartao["marcador"] == 1
    assert corpo["texto"] == "Você tem 7 dias [1]. O dinheiro volta [1]. Corrigido [1]."


def test_id_usado_como_marcador_no_texto_vira_o_numero_da_citacao(
    cliente_real: TestClient, llm: LLMRoteirizado
) -> None:
    # O Qwen3 real costuma escrever o id no lugar do [n]; a pessoa nunca deve ver um id cru.
    llm.roteiro.append(
        resposta_do_llm(
            "Você tem 7 dias [cdc:art49_cpt]. O valor volta [cdc:art49_par1u, cdc:art49_cpt]."
            " E dobra [cdc:art500_cpt].",
            (1, ["cdc:art49_cpt"]),
            (2, ["cdc:art49_par1u"]),
        )
    )

    corpo = perguntar(cliente_real, ARREPENDIMENTO)

    assert corpo["texto"] == "Você tem 7 dias [1]. O valor volta [1]. E dobra."


def test_marcadores_em_lista_sao_renumerados_sem_repetir_e_o_resto_do_texto_fica(
    cliente_real: TestClient, llm: LLMRoteirizado
) -> None:
    llm.roteiro.append(
        resposta_do_llm(
            "Você pode desistir [1, 3]. O valor volta [1][2].\n\n"
            "Guarde a nota [Atenção: o prazo é curto].",
            (1, ["cdc:art49_cpt"]),
            (2, ["cdc:art49_par1u"]),
            (3, ["comercio-eletronico:art5_cpt"]),
        )
    )

    corpo = perguntar(cliente_real, ARREPENDIMENTO)

    assert [c["norma_apelido"] for c in corpo["cartoes"]] == [
        "CDC",
        "Decreto do Comércio Eletrônico",
    ]
    assert corpo["texto"] == (
        "Você pode desistir [1][2]. O valor volta [1].\n\nGuarde a nota [Atenção: o prazo é curto]."
    )


def test_citacao_de_dois_artigos_vira_um_cartao_por_artigo(
    cliente_real: TestClient, llm: LLMRoteirizado
) -> None:
    llm.roteiro.append(
        resposta_do_llm(
            "Na compra pela internet, você pode desistir em 7 dias [1].",
            (1, ["comercio-eletronico:art5_cpt", "cdc:art49_cpt"]),
        )
    )

    corpo = perguntar(cliente_real, ARREPENDIMENTO)

    assert [(c["marcador"], c["norma_apelido"]) for c in corpo["cartoes"]] == [
        (1, "Decreto do Comércio Eletrônico"),
        (2, "CDC"),
    ]
    assert corpo["texto"] == "Na compra pela internet, você pode desistir em 7 dias [1][2]."


def test_artigo_longo_destaca_o_caput_e_os_dispositivos_citados(
    cliente_real: TestClient, llm: LLMRoteirizado
) -> None:
    llm.roteiro.append(
        resposta_do_llm(
            "O preço deve aparecer também por unidade de medida, como o quilo [1].",
            (1, ["cdc:art6_cpt_inc13"]),
        )
    )

    corpo = perguntar(
        cliente_real, "O mercado é obrigado a mostrar quanto custa o quilo do produto?"
    )

    [cartao] = corpo["cartoes"]
    assert cartao["artigo_rotulo"] == "Art. 6º"
    destacados = [d["id"] for d in cartao["dispositivos"] if d["destacado"]]
    assert destacados == ["cdc:art6_cpt", "cdc:art6_cpt_inc13"]
    # O artigo inteiro continua no cartão, em ordem, para quem quiser ler.
    ids = [d["id"] for d in cartao["dispositivos"]]
    assert ids[0] == "cdc:art6_cpt"
    assert len(ids) > 10
    inciso = next(d for d in cartao["dispositivos"] if d["id"] == "cdc:art6_cpt_inc13")
    assert inciso["rotulo"] == "XIII -"
    assert inciso["notas_alteracao"] == ["Inciso acrescido pela Lei nº 14.181, de 1º/7/2021"]


def test_artigo_com_letra_usa_a_ancora_do_planalto_e_o_id_lexml(
    cliente_real: TestClient, llm: LLMRoteirizado
) -> None:
    llm.roteiro.append(
        resposta_do_llm(
            "A lei trata da prevenção do superendividamento [1].", (1, ["cdc:art54-3_cpt"])
        )
    )

    corpo = perguntar(
        cliente_real, "Pode fazer propaganda de empréstimo dizendo que é sem consultar o SPC?"
    )

    [cartao] = corpo["cartoes"]
    assert cartao["artigo_rotulo"] == "Art. 54-C."
    assert cartao["notas_alteracao"] == ["Artigo acrescido pela Lei nº 14.181, de 1º/7/2021"]
    assert cartao["link_normas_leg_br"] == (
        "https://normas.leg.br/?urn=urn:lex:br:federal:lei:1990-09-11;8078!art54-3"
    )
    assert cartao["link_planalto"] == "https://www.planalto.gov.br/ccivil_03/leis/l8078.htm#art54c"


def test_norma_estruturada_usa_o_id_original_no_link_do_normas_leg_br(
    cliente_real: TestClient, llm: LLMRoteirizado
) -> None:
    llm.roteiro.append(
        resposta_do_llm(
            "A ANPD é a autoridade de proteção de dados [1].", (1, ["lgpd:art55-1_cpt"])
        )
    )

    corpo = perguntar(cliente_real, "O que é a Autoridade Nacional de Proteção de Dados?")

    [cartao] = corpo["cartoes"]
    assert cartao["norma_apelido"] == "LGPD"
    assert cartao["artigo_rotulo"] == "Art. 55-A."
    assert cartao["link_normas_leg_br"] == (
        "https://normas.leg.br/?urn=urn:lex:br:federal:lei:2018-08-14;13709"
        "!art55-1,lei-13853-2019-07-08"
    )
    assert cartao["link_planalto"] == (
        "https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm#art55a"
    )


def test_correcao_de_fonte_aparece_no_cartao_como_nota_de_alteracao(
    cliente_real: TestClient, llm: LLMRoteirizado
) -> None:
    # A fonte não tem o inciso VII do art. 44 (Lei 15.068/2024): a Correção de fonte o inclui,
    # e o Trecho indexado já tem o texto corrigido (tests/apoio.py, CORRECOES).
    llm.roteiro.append(
        resposta_do_llm(
            "Sim, o empreendimento de economia solidária é pessoa jurídica de direito privado [1].",
            (1, ["codigo-civil:art44_cpt_inc7"]),
        )
    )

    corpo = perguntar(
        cliente_real, "Empreendimento de economia solidária é pessoa jurídica de direito privado?"
    )

    assert "os empreendimentos de economia solidária." in contexto_enviado(llm)
    [cartao] = corpo["cartoes"]
    assert (cartao["norma_apelido"], cartao["artigo_rotulo"]) == ("Código Civil", "Art. 44.")
    dispositivos = {d["id"]: d for d in cartao["dispositivos"]}
    assert dispositivos["codigo-civil:art44_cpt_inc7"] == {
        "id": "codigo-civil:art44_cpt_inc7",
        "rotulo": "VII –",
        "texto_vigente": "os empreendimentos de economia solidária.",
        "notas_alteracao": [
            "Incluído pela Lei nº 15.068 de 23/12/2024"
            " (Correção de fonte do ArtigoCerto, conferida em 11/12/2026)"
        ],
        "destacado": False,
    }
    # A nota da Correção vem depois das notas da própria fonte.
    assert dispositivos["codigo-civil:art44_cpt_inc4"]["notas_alteracao"] == [
        "Incluído pela Lei nº 10.825 de 22/12/2003",
        "Revogado pela Lei nº 14.382 de 27/06/2022",
        "Vigente: a Lei nº 14.382 de 27/06/2022 revogou o inciso VI, e não este"
        " (Correção de fonte do ArtigoCerto, conferida em 11/12/2026)",
    ]
    assert dispositivos["codigo-civil:art44_par3"]["notas_alteracao"] == [
        "Incluído pela Lei nº 10.825 de 22/12/2003"
    ]


def test_pergunta_sem_relacao_e_recusada_pelo_corte_sem_chamar_o_llm(
    cliente_real: TestClient, llm: LLMRoteirizado, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.INFO, logger="artigocerto"):
        corpo = perguntar(cliente_real, "Qual a receita de bolo de cenoura?")

    assert corpo["tipo"] == "recusa"
    assert llm.pedidos == []
    # Sem chamada ao LLM, o log não inventa uma latência de 0 ms.
    [registro] = [r for r in caplog.records if r.getMessage() == "pergunta"]
    assert registro.latencia_llm_ms is None  # type: ignore[attr-defined]
    assert registro.trechos == 0  # type: ignore[attr-defined]


def test_corte_de_similaridade_e_configuravel(
    url_banco: str, embedder: Embedder, indexacao_real: int, llm: LLMRoteirizado
) -> None:
    ativar(url_banco, indexacao_real)
    llm.roteiro.append(resposta_do_llm("Você pode desistir em 7 dias [1].", (1, ["cdc:art49_cpt"])))

    with abrir_cliente(url_banco, embedder, llm, corte_distancia=0.0) as cliente:
        assert cliente.app.state.carregamento.aguardar(30)  # type: ignore[attr-defined]
        corpo = perguntar(cliente, ARREPENDIMENTO)

    assert corpo["tipo"] == "recusa"
    assert llm.pedidos == []


def test_resposta_com_trecho_da_maria_da_penha_pede_os_canais_de_ajuda(
    cliente_real: TestClient, llm: LLMRoteirizado
) -> None:
    llm.roteiro.append(
        resposta_do_llm(
            "Controlar o seu dinheiro é violência patrimonial [1].",
            (1, ["maria-da-penha:art7_cpt_inc4"]),
        )
    )

    corpo = perguntar(cliente_real, VIOLENCIA)

    assert corpo["tipo"] == "resposta"
    assert corpo["cartoes"][0]["norma_apelido"] == "Lei Maria da Penha"
    assert corpo["tem_trecho_maria_da_penha"] is True


def test_recusa_do_llm_com_trecho_da_maria_da_penha_tambem_pede_os_canais_de_ajuda(
    cliente_real: TestClient, llm: LLMRoteirizado
) -> None:
    # A pessoa pode estar em perigo mesmo quando o ArtigoCerto não sabe responder.
    llm.roteiro.append({"encontrou": False, "resposta": "", "citacoes": []})

    corpo = perguntar(cliente_real, VIOLENCIA)

    assert 'id="maria-da-penha:' in contexto_enviado(llm)
    assert corpo["tipo"] == "recusa"
    assert corpo["tem_trecho_maria_da_penha"] is True


def test_pergunta_sem_trecho_da_maria_da_penha_nao_pede_os_canais_de_ajuda(
    cliente_real: TestClient, llm: LLMRoteirizado
) -> None:
    llm.roteiro.append(resposta_do_llm("Você pode desistir em 7 dias [1].", (1, ["cdc:art49_cpt"])))

    corpo = perguntar(cliente_real, ARREPENDIMENTO)

    assert 'id="maria-da-penha:' not in contexto_enviado(llm)
    assert corpo["tipo"] == "resposta"
    assert corpo["tem_trecho_maria_da_penha"] is False


def test_recusa_pelo_corte_nao_pede_os_canais_de_ajuda(
    url_banco: str, embedder: Embedder, indexacao_real: int, llm: LLMRoteirizado
) -> None:
    # Sem Trecho depois do corte, não há como saber que a Pergunta é sobre a Maria da Penha.
    ativar(url_banco, indexacao_real)

    with abrir_cliente(url_banco, embedder, llm, corte_distancia=0.0) as cliente:
        assert cliente.app.state.carregamento.aguardar(30)  # type: ignore[attr-defined]
        corpo = perguntar(cliente, VIOLENCIA)

    assert corpo["tipo"] == "recusa"
    assert corpo["tem_trecho_maria_da_penha"] is False
    assert llm.pedidos == []


def test_saida_do_llm_fora_do_esquema_e_erro_do_servidor_e_nao_recusa(
    cliente_real: TestClient, llm: LLMRoteirizado
) -> None:
    llm.roteiro.append({"resposta": "sem o campo encontrou"})

    retorno = cliente_real.post("/perguntas", json={"pergunta": ARREPENDIMENTO})

    assert retorno.status_code == 502
    assert ARREPENDIMENTO not in retorno.text


class LLMQueQuebra:
    async def gerar_json(self, *_: object) -> dict[str, Any]:
        # O que o OllamaLLM levanta quando o corpo de um 200 não é o JSON esperado.
        raise json.JSONDecodeError("Expecting value", "<html>", 0)


def test_resposta_estranha_do_ollama_e_502(
    url_banco: str, embedder: Embedder, indexacao_real: int
) -> None:
    ativar(url_banco, indexacao_real)
    app = criar_app(
        Configuracao(database_url=url_banco),
        carregar_vetorizador=lambda: embedder,
        llm=LLMQueQuebra(),
    )

    with TestClient(app) as cliente:
        assert app.state.carregamento.aguardar(30)
        retorno = cliente.post("/perguntas", json={"pergunta": ARREPENDIMENTO})

    assert retorno.status_code == 502
    assert retorno.json() == {"mensagem": MENSAGEM_ERRO}


def test_indexacao_de_outro_modelo_responde_503_sem_chamar_o_llm(
    url_banco: str, embedder: Embedder, llm: LLMRoteirizado
) -> None:
    ativar_indexacao_vazia(url_banco)  # feita com o VetorizadorFalso

    with abrir_cliente(url_banco, embedder, llm) as cliente:
        assert cliente.app.state.carregamento.aguardar(30)  # type: ignore[attr-defined]
        retorno = cliente.post("/perguntas", json={"pergunta": ARREPENDIMENTO})

    assert retorno.status_code == 503
    assert llm.pedidos == []


def test_modelo_que_nao_carrega_responde_erro_e_nao_acordando(
    url_banco: str, llm: LLMRoteirizado
) -> None:
    def falhar() -> Embedder:
        raise RuntimeError("modelo corrompido")

    app = criar_app(Configuracao(database_url=url_banco), carregar_vetorizador=falhar, llm=llm)
    with TestClient(app) as cliente:
        assert app.state.carregamento.aguardar(5)
        retorno = cliente.post("/perguntas", json={"pergunta": ARREPENDIMENTO})

    assert retorno.status_code == 503
    assert retorno.json() == {"mensagem": MENSAGEM_ERRO}


def test_sem_indexacao_ativa_responde_503(
    cliente_real: TestClient, llm: LLMRoteirizado, url_banco: str
) -> None:
    with psycopg.connect(url_banco, autocommit=True) as conexao:
        conexao.execute("UPDATE indexacao SET ativa = false")

    retorno = cliente_real.post("/perguntas", json={"pergunta": ARREPENDIMENTO})

    assert retorno.status_code == 503
    assert llm.pedidos == []


def test_llm_roteiro_no_ambiente_troca_o_ollama_pelo_roteiro(
    url_banco: str,
    embedder: Embedder,
    indexacao_real: int,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Assim a stack do Compose roda o Playwright sem Ollama (web/e2e).
    roteiro = tmp_path / "roteiro.json"
    saida = resposta_do_llm("Você pode desistir em 7 dias [1].", (1, ["cdc:art49_cpt"]))
    roteiro.write_text(json.dumps([{"pergunta_contem": "", "saida": saida}]), encoding="utf-8")
    monkeypatch.setenv("LLM_ROTEIRO", str(roteiro))
    ativar(url_banco, indexacao_real)
    app = criar_app(Configuracao(database_url=url_banco), carregar_vetorizador=lambda: embedder)

    with TestClient(app) as cliente:
        assert app.state.carregamento.aguardar(30)
        resultado = perguntar(cliente, ARREPENDIMENTO)

    assert resultado["tipo"] == "resposta"
    assert resultado["texto"] == "Você pode desistir em 7 dias [1]."
    assert resultado["cartoes"][0]["artigo_rotulo"] == "Art. 49."


def test_pergunta_vazia_e_rejeitada(cliente: TestClient) -> None:
    retorno = cliente.post("/perguntas", json={"pergunta": "   "})

    assert retorno.status_code == 422


def test_saude_responde(cliente: TestClient) -> None:
    retorno = cliente.get("/saude")

    assert retorno.status_code == 200
    assert retorno.json() == {"status": "ok"}


def test_migracoes_habilitam_pgvector(url_banco: str) -> None:
    with psycopg.connect(url_banco) as conexao:
        linha = conexao.execute(
            "SELECT extversion FROM pg_extension WHERE extname = 'vector'"
        ).fetchone()

    assert linha is not None
    versao = tuple(int(parte) for parte in linha[0].split(".")[:2])
    assert versao >= (0, 8)
