"""Costura A: `POST /perguntas` de ponta a ponta.

PostgreSQL real com o Acervo das fixtures, embedding ONNX real, chunking v1, busca exata e
montagem do prompt de verdade; só o LLM é o roteirizado, que devolve o JSON pedido pelo teste.
"""

from collections.abc import Iterator
from typing import Any

import psycopg
import pytest
from fastapi.testclient import TestClient

from artigocerto.busca.embedding import Embedder
from artigocerto.busca.indexacao import indexar
from artigocerto.config import Configuracao
from artigocerto.normas.carga import carregar_acervo
from artigocerto.resposta.llm import LLMRoteirizado
from artigocerto.web.app import criar_app
from tests.apoio import ingerir_sem_rede, preparar_dados

ARREPENDIMENTO = "Comprei pela internet e me arrependi, posso devolver?"
LEI_8078 = "Lei nº 8.078, de 11 de setembro de 1990"


@pytest.fixture(scope="module")
def indexacao_real(
    url_banco: str, embedder: Embedder, tmp_path_factory: pytest.TempPathFactory
) -> int:
    dados = preparar_dados(tmp_path_factory.mktemp("dados"))
    ingerir_sem_rede(dados)
    with psycopg.connect(url_banco, autocommit=True) as conexao:
        carregar_acervo(conexao, dados / "snapshot")
        return indexar(conexao, embedder).indexacao_id


@pytest.fixture
def llm() -> LLMRoteirizado:
    return LLMRoteirizado([])


def ativar(url_banco: str, indexacao_id: int) -> None:
    # Outros módulos de teste ativam as próprias Indexações no mesmo banco.
    with psycopg.connect(url_banco, autocommit=True) as conexao:
        conexao.execute("UPDATE indexacao SET ativa = (id = %s)", (indexacao_id,))
        conexao.execute("DELETE FROM contador")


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
    cliente_real: TestClient, llm: LLMRoteirizado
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

    corpo = perguntar(cliente_real, ARREPENDIMENTO)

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


def test_pergunta_sem_relacao_e_recusada_pelo_corte_sem_chamar_o_llm(
    cliente_real: TestClient, llm: LLMRoteirizado
) -> None:
    corpo = perguntar(cliente_real, "Qual a receita de bolo de cenoura?")

    assert corpo["tipo"] == "recusa"
    assert llm.pedidos == []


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


def test_saida_do_llm_fora_do_esquema_e_erro_do_servidor_e_nao_recusa(
    cliente_real: TestClient, llm: LLMRoteirizado
) -> None:
    llm.roteiro.append({"resposta": "sem o campo encontrou"})

    retorno = cliente_real.post("/perguntas", json={"pergunta": ARREPENDIMENTO})

    assert retorno.status_code == 502
    assert ARREPENDIMENTO not in retorno.text


def test_sem_indexacao_ativa_responde_503(
    cliente_real: TestClient, llm: LLMRoteirizado, url_banco: str
) -> None:
    with psycopg.connect(url_banco, autocommit=True) as conexao:
        conexao.execute("UPDATE indexacao SET ativa = false")

    retorno = cliente_real.post("/perguntas", json={"pergunta": ARREPENDIMENTO})

    assert retorno.status_code == 503
    assert llm.pedidos == []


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
