# Embeddings e similaridade de cosseno

Leitura para as issues #5 (chunking) e #6 (consulta de similaridade). Os números abaixo foram medidos com o modelo que o ArtigoCerto usa (EmbeddingGemma-300m ONNX int8) sobre o CDC real. A comparação com outros modelos (#69) está em `modelos-de-embedding.md`.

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

## 6. Quantização: menor no disco, nem sempre menor na memória

O EmbeddingGemma tem cerca de 300 milhões de pesos. Em float32, cada peso ocupa 4 bytes, cerca de 1,2 GB. A versão **int8** guarda cada peso em 1 byte e mais uma escala, e o arquivo cai para 309 MB. Para voltar ao número real, a conta é `(q - zero_point) * escala`. Essa operação, no grafo ONNX, é o `DequantizeLinear`.

O onnxruntime multiplica em float32, então em algum momento os pesos são convertidos. O que decide a memória é **quanto** se converte de cada vez. O maior peso do modelo é a tabela de embeddings: uma linha de 768 números para cada um dos 262.144 tokens do vocabulário, cerca de 200 MB em int8 e 805 MB em float32. Uma Pergunta usa só as linhas de uns 20 tokens. No grafo publicado, porém, a ordem era:

```text
tabela int8 (262.144 × 768) → DequantizeLinear → tabela float32 (805 MB) → Gather(tokens) → 20 linhas
```

A cada inferência, a tabela inteira era convertida para escolher 20 linhas. O `baixar-modelo` grava um grafo derivado (`onnx/model_quantized_gather.onnx`) com a ordem trocada:

```text
tabela int8 → Gather(tokens) → 20 linhas int8 → DequantizeLinear → 20 linhas float32
```

Os números são os mesmos, porque a conversão é feita elemento a elemento com uma escala única para a tabela: converter e depois escolher dá o mesmo que escolher e depois converter. A diferença máxima medida entre os vetores dos dois grafos foi 0,0. Com isso:

| Pico de memória | Grafo publicado | Grafo derivado |
| --- | ---: | ---: |
| API, numa Pergunta | 1.638 MB | 692 MB |
| embedding sozinho, lote de 16 Trechos (`indexar`) | 1.975 MB | 974 MB |

Os pesos das outras camadas seguem o mesmo padrão: ficam em int8 no disco e viram float32 na hora de rodar. Para chegar aos 512 MB da demo da fase 5 é preciso mexer nelas, e aí os vetores mudam (#50).

Como os vetores não mudam, o `hash` da identidade do modelo continua sendo o dos arquivos originais, e as Indexações antigas continuam valendo. O campo `arquivo` registra o grafo que de fato roda.

## 7. Lotes: a memória cresce com o tamanho dos Trechos

O `indexar` não passa um Trecho de cada vez pelo modelo: junta vários num **lote** e roda o modelo uma vez para o lote inteiro, o que é mais rápido. O modelo só aceita lotes retangulares, então os Trechos mais curtos do lote são completados com um token de enchimento (`<pad>`) até o comprimento do mais longo, e a `attention_mask` diz ao modelo que ignore o enchimento. Um lote ocupa, portanto, `Trechos × tokens do mais longo` posições.

A memória de uma inferência cresce com essas posições e, na atenção, com o **quadrado** do comprimento, porque cada token olha para todos os outros tokens do mesmo Trecho. Medido num processo só com o modelo (grafo derivado, 4 CPUs):

| Lote | Posições | Pico de memória |
| --- | ---: | ---: |
| 16 Trechos de 400 tokens | 6.400 | 610 MB |
| 16 Trechos de 512 tokens | 8.192 | 750 MB |
| 6 Trechos de 1.288 tokens | 7.728 | 859 MB |
| 16 Trechos de 662 tokens | 10.592 | 937 MB |
| 8 Trechos de 1.288 tokens | 10.304 | 1.098 MB |
| 16 Trechos de 1.288 tokens | 20.608 | 1.927 MB |

8 Trechos de 1.288 tokens ocupam quase as mesmas posições que 16 de 662, mas gastam mais memória: é o quadrado da atenção.

No Acervo de 18 Normas, metade dos 4.783 Trechos tem até 156 tokens, mas 11 passam de 800. São artigos com um Dispositivo enorme, que o chunking não corta (ver `chunking.md`); o maior, com 1.288 tokens, é o art. 112 do Estatuto da Pessoa com Deficiência, que reescreve artigos de outra lei. Com lotes fixos de 16, os Trechos mais longos caíam juntos no último lote: 16 × 1.288 tokens, quase 2 GB só no embedding.

Por isso o lote tem um **orçamento de posições**: no máximo 8.192 (Trechos × tokens do mais longo) e no máximo 16 Trechos.

- Trechos curtos continuam indo de 16 em 16: 16 × 512 cabe no orçamento.
- Trechos longos vão em lotes menores: os de 1.288 tokens, de 6 em 6.
- Um Trecho que sozinho passa do orçamento vai num lote só dele. Não há Trecho maior que 2.048 tokens, o truncamento do modelo.

No `indexar` do Acervo de 18 Normas, num container de 4 CPUs, o pico do processo caiu de 2.472 MB para 1.550 MB, e o tempo, de 2.601 s para 2.116 s, porque Trechos de comprimento parecido desperdiçam menos enchimento. O que sobra do pico é, em boa parte, fixo: o tokenizer do Gemma carregado duas vezes (para vetorizar e para contar tokens) ocupa uns 450 MB antes de qualquer lote.

Para montar os lotes, os Trechos são ordenados pelo número de tokens, e não de caracteres como antes: o comprimento que ocupa memória é o de tokens, e Trechos de comprimento parecido no mesmo lote desperdiçam menos enchimento.

O lote não muda a conta de cada Trecho: a máscara isola cada Trecho dos outros e do enchimento. A forma das matrizes muda, porém, e com ela a ordem das somas em ponto flutuante, que podem diferir na última casa. Os vetores do Acervo inteiro antes e depois da mudança têm diferença máxima de 1,5 × 10⁻⁷ por coordenada (cosseno mínimo de 0,9999999 entre o vetor antigo e o novo de um mesmo Trecho), longe de mudar a ordem dos Trechos na busca. As Indexações antigas continuam valendo.

## 8. Para conseguir explicar numa entrevista

- O que um embedding captura que a busca por palavra-chave não captura?
- Por que normalizar os vetores, e o que muda entre `<->`, `<#>` e `<=>`?
- Por que distância = 1 − similaridade, e por que "menor é melhor"?
- Por que um corte fixo de similaridade é frágil?
- O que acontece se a Pergunta for vetorizada com outro modelo, quantização ou prompt?
- Por que um modelo int8 de 309 MB chegava a 1,6 GB de memória, e por que trocar a ordem do `Gather` e do `DequantizeLinear` não muda os vetores?
- Por que 8 Trechos de 1.288 tokens gastam mais memória que 16 de 662, e por que o lote tem um orçamento de posições em vez de um número fixo de Trechos?
