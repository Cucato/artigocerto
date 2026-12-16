# O EmbeddingGemma 300M int8 continua como modelo de embedding

Na #69 medimos cinco modelos de embedding com o Conjunto da fase 2 (34 respondíveis), o mesmo Acervo de 18 Normas e o chunking v1, cada um numa Indexação sem ativar e sem corte de similaridade (`docs/conceitos/modelos-de-embedding.md`). O EmbeddingGemma int8, o modelo de produção desde a fase 1, ficou à frente de todos os outros, e o float32 do mesmo modelo empatou com ele. O multilingual-e5 (base e small) e o Arctic Embed M v2.0 int8 perderam de forma significativa, Pergunta por Pergunta, e perderam também nas Perguntas com sinônimo leigo, onde se esperava que o e5 e o Arctic ganhassem. Decidimos manter o EmbeddingGemma int8: o float32 não acerta nenhuma Pergunta a mais e ocupa quatro vezes o disco, e o grafo derivado da #50 e o caminho para o q4 da fase 5 partem do export int8. A Indexação ativa continua a 4.

| | EmbeddingGemma int8 | EmbeddingGemma float32 | multilingual-e5-base | multilingual-e5-small | Arctic Embed M v2.0 int8 |
| --- | ---: | ---: | ---: | ---: | ---: |
| recall@5 | 0,88 | 0,88 | 0,59 | 0,44 | 0,68 |
| MRR | 0,83 | 0,83 | 0,44 | 0,34 | 0,51 |
| recall@5 contra o int8 | — | ganha 0, perde 0 | ganha 0, perde 10 (p = 0,002) | ganha 0, perde 15 (p < 0,001) | ganha 0, perde 7 (p = 0,016) |
| MRR contra o int8 | — | ganha 0, perde 2 (p = 0,500) | ganha 2, perde 20 (p < 0,001) | ganha 0, perde 24 (p < 0,001) | ganha 1, perde 18 (p < 0,001) |
| recall@5, com história (19) | 0,89 | 0,89 | 0,58 | 0,42 | 0,63 |
| recall@5, com sinônimo leigo (28) | 0,89 | 0,89 | 0,61 | 0,43 | 0,68 |
| Latência da busca p50 / p95 (ms) | 300 / 387 | 207 / 397 | 171 / 271 | 101 / 190 | 106 / 200 |
| Disco, modelo e tokenizer (MB) | 330 | 1.255 | 1.127 | 487 | 328 |
| Pico de memória da busca (MB) | 799 | 732 | 2.460 | 1.484 | 1.148 |
| Pico de memória do `indexar` (MB) | 1.553 | 1.842 | 2.504 | 2.106 | 2.785 |
| Tempo do `indexar` (min) | 34 | 30 | 22 | 9 | 19 |
| Trechos | 4.737 | 4.737 | 4.702 | 4.702 | 4.702 |

A tabela completa do `comparar`, com a posição do artigo esperado em cada Pergunta, está em [`dados/avaliacao/resultados/2026-12-16_comparacao-modelos-de-embedding.md`](../../dados/avaliacao/resultados/2026-12-16_comparacao-modelos-de-embedding.md).

## Consequências

- A #46 não se resolve trocando o modelo: as quatro Perguntas que o EmbeddingGemma deixa fora dos 5 primeiros também ficam fora em todos os outros (`retirar-a-queixa-do-soco` e `medida-protetiva-contra-ex-namorado` em nenhum aparecem entre os 20). A resposta fica do lado da Pergunta: reescrita ou busca híbrida, na fase 3.
- A #70 (chunking) e a #71 (corte) partem do EmbeddingGemma int8, e os limites do chunking continuam contados no tokenizer dele. Ajustar os limites a 512 tokens, que só faria sentido com um modelo de contexto curto como o e5, deixa de ser necessário.
- O teto de 512 MB da demo (#50) continua um problema: nenhum dos cinco cabe na busca, e os mais leves na medição foram os dois EmbeddingGemma. O q4 segue como o experimento da fase 5.
- As Indexações 5 a 9 ficam no banco de dev, sem ativar, para que os resultados possam ser refeitos. Elas não vão para a demo.
- O catálogo de modelos continua no código, com os cinco, e o `indexar --modelo` recusa ativar um modelo que não seja o de produção.

## Limites da medição

- As latências foram medidas em momentos diferentes, com outros containers rodando em parte deles, e variam muito com isso: o mesmo EmbeddingGemma int8 deu 110 ms de p50 na linha de base da #67 e 300 ms na Indexação 6. Diferenças entre colunas desta tabela não são conclusivas. Fica só a ordem de grandeza: o e5-small e o Arctic são os mais rápidos para vetorizar a Pergunta.
- O pico de memória é o `ru_maxrss` do processo. Os do e5 são altos para modelos desse tamanho, e o do float32 ficou abaixo do int8. Não investigamos por quê, porque não muda a escolha.
- O Arctic entrou só em int8. No EmbeddingGemma, a quantização não mudou o recall, mas não temos essa medida para o Arctic. Compará-lo com a referência em PyTorch exigiria rodar o código do repositório dele (`trust_remote_code`), o que não fizemos. Uma conferência com frases fixas mostrou o comportamento esperado: os pares certos com a maior similaridade e um texto sem sentido perto de zero.
- O contexto de 512 tokens do e5 corta 111 Trechos do Acervo. Das 10 Perguntas que o e5-base perde, 4 têm o artigo esperado num Trecho cortado. Mesmo que todas as 4 voltassem, ele perderia de 6 a 0 (p = 0,031).
- O e5 foi conferido com a implementação de referência (PyTorch e `transformers`), com os mesmos prompts e o mesmo pooling: os vetores do nosso pipeline diferem dela em no máximo 1,4 × 10⁻⁷. O resultado ruim é do modelo, não da nossa implementação.
