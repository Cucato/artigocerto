# A busca continua só vetorial: a léxica e a fusão RRF não acham o que a vetorial perde

Na #107 medimos a busca léxica do PostgreSQL (`to_tsvector('portuguese', ...)`, o OU dos lexemas da Pergunta, ordem pelo `ts_rank`) e a busca híbrida, que funde a lista vetorial e a léxica, de 20 Trechos cada, pela Reciprocal Rank Fusion com k = 60 (`docs/conceitos/busca-lexica-e-rrf.md`). As três buscas rodaram na Indexação 14, a ativa (EmbeddingGemma int8, chunking v1, 19 Normas, 4.739 Trechos), com o corte de 0,75 e só a recuperação, no Conjunto da fase 2 (35 respondíveis) e na fumaça (7 respondíveis). O corte vale para cada Trecho pela distância vetorial, também para os que vêm só da léxica, e a Recusa pelo corte da híbrida é, por construção, a da vetorial (seção 6 do conceito).

A regra de decisão foi escrita antes de qualquer execução da léxica ou da híbrida (seção 8.1 do conceito): somando as 42 respondíveis, a híbrida seguiria como candidata para a combinação final da fase 3 se ganhasse da vetorial no MRR em mais Perguntas do que perde **e** não perdesse no recall@5 em mais Perguntas do que ganha. Ela falhou nas duas: no MRR, ganha em 1 e perde em 21 (p < 0,001); no recall@5, ganha em 0 e perde em 5 (p = 0,062). **A híbrida não é adotada**: a coluna `tsvector` e o índice GIN não entram, e a busca da API continua a vetorial.

| | vetorial | léxica | híbrida |
| --- | ---: | ---: | ---: |
| recall@5, Conjunto (35) | 0,89 | 0,20 | 0,77 |
| MRR, Conjunto | 0,84 | 0,15 | 0,60 |
| recall@5, fumaça (7) | 0,71 | 0,14 | 0,57 |
| MRR, fumaça | 0,64 | 0,14 | 0,33 |
| recall@5, as 42 | 0,86 | 0,19 | 0,74 |
| MRR, as 42 | 0,81 | 0,15 | 0,56 |
| recall@5 contra a vetorial, as 42 | — | ganha 0, perde 28 (p < 0,001) | ganha 0, perde 5 (p = 0,062) |
| MRR contra a vetorial, as 42 | — | ganha 0, perde 35 (p < 0,001) | ganha 1, perde 21 (p < 0,001) |
| recall@5 / MRR, com história (19, Conjunto) | 0,89 / 0,86 | 0,32 / 0,20 | 0,79 / 0,64 |
| recall@5 / MRR, com sinônimo leigo (28, Conjunto) | 0,89 / 0,86 | 0,14 / 0,10 | 0,79 / 0,57 |
| Artigo esperado entre os 20, as 42 | 40 | 11 | 38 |
| Busca p50 / p95, Conjunto (ms) | 144 / 316 | 697 / 1.318 | 586 / 1.369 |

As cinco Perguntas da #46, com a posição do artigo esperado ("fora" quando não vem entre os 20):

| Pergunta | vetorial | léxica | híbrida |
| --- | ---: | ---: | ---: |
| `sair-do-aluguel-antes` (fumaça) | 16 | fora | fora |
| `fiador-e-deposito-juntos` (fumaça) | 7 | fora | 11 |
| `retirar-a-queixa-do-soco` | fora | fora | fora |
| `medida-protetiva-contra-ex-namorado` | fora | fora | fora |
| `cpf-na-farmacia-para-propaganda` | 18 | fora | fora |

As tabelas completas do `comparar`, com a posição do artigo esperado em cada Pergunta, estão em [`dados/avaliacao/resultados/2026-12-21_comparacao-busca-lexica-e-hibrida-conjunto.md`](../../dados/avaliacao/resultados/2026-12-21_comparacao-busca-lexica-e-hibrida-conjunto.md) e [`2026-12-21_comparacao-busca-lexica-e-hibrida-fumaca.md`](../../dados/avaliacao/resultados/2026-12-21_comparacao-busca-lexica-e-hibrida-fumaca.md). As linhas "as 42" somam as duas tabelas, sem Pergunta repetida: `furto-de-celular`, a única nos dois arquivos, é não respondível.

## Por que a híbrida perde

- **A léxica quase nunca acha o artigo certo.** Ele vem entre os 20 da léxica em 11 das 42 respondíveis, e em 10 delas a vetorial já o punha em 1º. A exceção é `carencia-do-auxilio-doenca`, 13º na vetorial e 14º na léxica, a única Pergunta em que a híbrida ganha (11º). A léxica não traz nada que a vetorial não traga.
- **As Perguntas usam outras palavras que a lei.** O Conjunto foi escrito sem abrir a lei, e 28 das 35 respondíveis têm sinônimo leigo. O stemmer junta flexões, não sinônimos (seção 2 do conceito): "depósito" não casa com "caução", nem "site" (`sit`) com "sítio eletrônico" (`síti`). Em `site-sem-cnpj-nem-endereco`, a lei escreve "Cadastro Nacional de Pessoas Jurídicas" por extenso, e o art. 2º do decreto do comércio eletrônico fica em 780º no `ts_rank`, atrás de artigos do Código Civil sobre "lugar" e "domicílio".
- **Pela fusão, a léxica tira lugar do artigo certo.** Com k = 60 e listas de 20, um Trecho nas duas listas fica à frente de qualquer Trecho numa só, e os Trechos de uma lista só se intercalam (seção 5.2 do conceito). O artigo certo, quando só a vetorial o acha, divide as posições com os Trechos errados da léxica e cai: em `fiador-e-deposito-juntos`, de 7º para 11º; em `sair-do-aluguel-antes`, de 16º para fora dos 20.
- **O caso do fiador saiu como a #46 previa.** O art. 62 (ação de despejo), que tem "fiadores" e "depósito", é o 1º nas duas buscas e continua 1º na híbrida. O art. 37, que diz "fiança" e "caução", só a vetorial acha.
- **Não é só a falta de IDF.** Depois da medição, fora da regra, ordenamos a mesma consulta por uma BM25 calculada em SQL ([`2026-12-21_busca-lexica-bm25-exploratoria.md`](../../dados/avaliacao/resultados/2026-12-21_busca-lexica-bm25-exploratoria.md)). A léxica melhora um pouco (recall@5 de 0,19 para 0,26, nas 42), mas a híbrida com a BM25 fica pior que com o `ts_rank` (MRR 0,52, ganha 0 e perde 24 contra a vetorial). O que falta são palavras em comum, não uma ordem melhor.

## Consequências

- A busca da API continua a vetorial, como está desde a fase 1. Nada muda em produção.
- Não há migração: sem a coluna `tsvector` nem o índice GIN, o esquema do banco não muda. A consulta léxica calcula o `tsvector` na hora, e isso acrescentou de 440 a 550 ms à busca no p50 do Conjunto. Numa tabela temporária com a coluna e o índice GIN, a mesma consulta levou de 17 a 29 ms, e a coluna e o índice ocupam 3,7 MB e 1,4 MB por Indexação. Esses números ficam para o caso de a léxica voltar.
- A léxica e a híbrida ficam no código como `avaliar --busca lexica|hibrida`, para refazer a medição, como ficou o chunking ingênuo (ADR 0008). A fusão `fundir_por_rrf` é uma função pura e serve também para a variante da reescrita que funde a busca da Pergunta original com a da reescrita (#108).
- O `avaliar` grava a busca no resultado e no nome do diretório (`busca-lexica`, `busca-hibrida`). A distância do 1º Trecho passou a ser a menor das distâncias, e a diferença 1º–10º usa as distâncias ordenadas: na vetorial, os números não mudam. O `calibrar-corte` só aceita a vetorial.
- A #46 continua aberta. A busca por palavras não é o caminho para ela, e ficam a reescrita da Pergunta (#108) e o reranking (#109). A reescrita ataca justamente o que a léxica não consegue: trocar "depósito" por "caução" antes da busca.

## Limites da medição

- **O Conjunto é leigo de propósito.** Uma Pergunta escrita com os termos da lei ("art. 49 do CDC", "caução", "Lei 8.245") pode se sair melhor na léxica, e o Conjunto quase não tem dessas. Elas seriam de quem já conhece a lei, que não é o público do ArtigoCerto.
- **Uma configuração da léxica.** Medimos o OU dos lexemas com o `ts_rank` e a normalização 1, k = 60 e 20 Trechos por lista. Pesos diferentes para as duas listas no RRF, outro `k`, a extensão `unaccent` ou um dicionário de sinônimos não foram medidos. O dicionário de sinônimos ("fiador → fiança") resolveria os casos conhecidos, mas seria escrito olhando o Conjunto, que é sobreajuste.
- **Só a recuperação.** O efeito da híbrida na Resposta não foi medido, porque ela não passou da recuperação. A Recusa pelo corte é a mesma da vetorial por construção.
- **Latência.** A máquina não estava dedicada: outro experimento usava o Ollama ao mesmo tempo. As latências da léxica e da híbrida mostram o custo de calcular o `tsvector` na hora, não o de uma busca léxica com índice.
