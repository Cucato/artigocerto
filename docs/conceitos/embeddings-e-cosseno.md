# Embeddings e similaridade de cosseno

Leitura para as issues #5 (chunking) e #6 (consulta de similaridade). Os números abaixo foram medidos com o modelo que o ArtigoCerto usa (EmbeddingGemma-300m ONNX int8) sobre o CDC real.

## 1. O que é um embedding

Um **embedding** transforma um texto num vetor de números (aqui, 768 números) de modo que textos com **sentido** parecido fiquem perto um do outro, mesmo sem palavras em comum.

"comprei pela internet e me arrependi" não tem nenhuma palavra do art. 49 do CDC ("desistir do contrato", "fora do estabelecimento comercial"), mas os dois vetores ficam próximos, porque o modelo aprendeu, com muito texto, que essas ideias andam juntas. É isso que a busca por palavras-chave não faz e a busca vetorial faz.

O modelo é uma rede neural (um *transformer*). O texto vira **tokens** (pedaços de palavras), os tokens passam pela rede, e o resultado é resumido num único vetor para o texto inteiro.

## 2. Similaridade de cosseno

Dois vetores apontam para alguma direção num espaço de 768 dimensões. A **similaridade de cosseno** mede o ângulo entre eles:

```text
cos(θ) = (a · b) / (‖a‖ ‖b‖)
```

- 1: mesma direção (sentido muito parecido)
- 0: perpendiculares (nada a ver)
- negativo: direções opostas (raro com estes modelos)

O ArtigoCerto **normaliza** todo vetor para comprimento 1 (`‖v‖ = 1`). Aí o cosseno vira só o produto escalar `a · b`, que é barato de calcular.

O pgvector trabalha com **distância**, não similaridade. Para cosseno: `distância = 1 − similaridade`. Quanto **menor** a distância, mais parecido. O pgvector tem três operadores:

| Operador | Mede | Quando usar |
|---|---|---|
| `<->` | distância euclidiana (L2) | vetores não normalizados, quando o tamanho importa |
| `<#>` | produto interno **negativo** | vetores normalizados, quando se quer a conta mais barata |
| `<=>` | distância de cosseno | o caso geral para embeddings de texto |

Com vetores normalizados, os três ordenam os resultados do mesmo jeito. A issue #6 usa a distância de cosseno.

## 3. Números reais do CDC

Similaridade de cosseno entre Perguntas e artigos (texto vigente inteiro do artigo):

| Pergunta | art. 49 (arrependimento) | art. 18 (vício do produto) | art. 42 (cobrança) |
|---|---|---|---|
| "comprei pela internet e me arrependi, o que posso fazer?" | **0,545** | 0,458 | 0,324 |
| "posso ser cobrado com ameaça ou constrangimento?" | 0,200 | 0,245 | **0,383** |

Três lições:

1. **O artigo certo ganha, mas não com folga enorme.** 0,545 contra 0,458: o art. 18 também fala de comprar e devolver. Por isso a busca devolve 20 Trechos, não 1, e o LLM decide o que de fato responde.
2. **Os valores absolutos são baixos e variam por Pergunta.** 0,383 é o "melhor" da segunda Pergunta e ficaria em terceiro na primeira. Um corte fixo de similaridade é frágil; por isso o corte da Recusa é frouxo e calibrado pela avaliação (fase 2).
3. **A segunda Pergunta usou "constrangimento ou ameaça", palavras do próprio art. 42**, e mesmo assim a similaridade não passou de 0,4. Similaridade de embedding não é contagem de palavras.

## 4. Modelos assimétricos: prompts de tarefa

O EmbeddingGemma vetoriza diferente uma **pergunta** e um **documento**. Cada texto entra com um prefixo (fixado em `busca/embedding.py`):

```text
Pergunta: "task: search result | query: " + texto
Trecho:   "title: none | text: " + texto
```

A mesma frase vetorizada como Pergunta e como Trecho dá vetores diferentes; o teste `test_pergunta_e_trecho_usam_prompts_diferentes` garante isso. Trocar um prefixo muda todos os vetores, então exige uma nova Indexação.

## 5. O mesmo modelo dos dois lados (ADR 0005)

A Pergunta precisa ser vetorizada exatamente como os Trechos foram: mesmo modelo, mesma quantização, mesmo runtime, mesmos prompts. Se mudar qualquer um, a busca não quebra com erro: ela **piora em silêncio**. Por isso:

- a Indexação registra modelo, runtime, arquivo, hash e prompts;
- o teste de consistência compara embeddings de frases fixas com vetores de referência versionados (`tests/fixtures/embeddings_referencia.json`).

## 6. Para conseguir explicar numa entrevista

- O que um embedding captura que a busca por palavra-chave não captura?
- Por que normalizar os vetores, e o que muda entre `<->`, `<#>` e `<=>`?
- Por que distância = 1 − similaridade, e por que "menor é melhor"?
- Por que um corte fixo de similaridade é frágil?
- O que acontece se a Pergunta for vetorizada com outro modelo, quantização ou prompt?
