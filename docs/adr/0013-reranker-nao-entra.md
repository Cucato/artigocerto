# O reranker não entra: os três cross-encoders perdem da busca vetorial

Na #109 medimos três cross-encoders multilingues em ONNX, rodando dentro do processo e reordenando os Trechos que passam do corte de 0,75: o mMiniLMv2 do mMARCO, o gte-multilingual-reranker-base e o bge-reranker-v2-m3, em int8, e o bge também em float32 (`docs/conceitos/reranking.md`). Mediu-se na Indexação 14, com o Conjunto da fase 2 e a fumaça, só a recuperação, contra a busca vetorial sem reranker. Nenhum passou na regra escrita antes de medir (seção 11 do conceito). Todos perdem no MRR em mais Perguntas do que ganham, e todos passam de 1 s no p95 da busca. **A busca continua só vetorial, sem reranker.** O código fica como opção do `avaliar` (`--rerank`), para refazer a medição.

O resultado tem duas faces. O bge resolve o que a #46 pedia nas Perguntas com história: `sair-do-aluguel-antes` sobe de 16º para 6º, `cpf-na-farmacia-para-propaganda` de 18º para 5º, e, das 10 Perguntas em que a vetorial não punha o artigo certo em 1º, as 8 que estão entre os 20 sobem todas. Mas a vetorial já põe o artigo certo em 1º em 32 das 42 respondíveis, e o bge tira o 1º lugar de 14 delas. No placar, isso pesa mais.

## Números

As 42 respondíveis (35 do Conjunto + 7 da fumaça), na Indexação 14, com o corte de 0,75. "Ganha" e "perde" contam Perguntas contra a vetorial, com a chance de ser acaso pelo teste de sinal.

| | vetorial | mMiniLMv2 int8 | gte int8 | bge int8 | bge float32 | bge float32, uma janela por artigo |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| recall@5 | 0,86 | 0,74 | 0,71 | 0,79 | 0,83 | 0,86 |
| MRR | 0,81 | 0,54 | 0,56 | 0,61 | 0,62 | 0,62 |
| MRR contra a vetorial | — | ganha 3, perde 21 (p < 0,001) | ganha 4, perde 19 (p = 0,003) | ganha 8, perde 15 (p = 0,210) | ganha 8, perde 14 (p = 0,286) | ganha 8, perde 14 (p = 0,286) |
| recall@5 contra a vetorial | — | ganha 1, perde 6 (p = 0,125) | ganha 0, perde 6 (p = 0,031) | ganha 2, perde 5 (p = 0,453) | ganha 2, perde 3 (p = 1,000) | ganha 3, perde 3 (p = 1,000) |
| Artigo certo em 1º, das 32 que a vetorial põe em 1º | 32 | 15 | 17 | 17 | 18 | 18 |
| Das 8 que a vetorial não põe em 1º: sobem / descem | — | 3 / 4 | 4 / 4 | 8 / 0 | 8 / 0 | 8 / 0 |
| Busca p50 / p95, Conjunto (ms) | 115 / 228 | 1.258 / 2.059 | 3.338 / 8.506 | 5.606 / 10.639 | 10.683 / 14.796 | 14.432 / 32.454 |
| Busca p50 / p95, fumaça (ms) | 114 / 1.684 | 5.321 / 11.454 | 1.669 / 2.585 | 3.561 / 5.208 | 14.040 / 22.980 | 15.273 / 23.698 |
| Pico de memória do processo, Conjunto (MB) | 803 | 1.011 | 1.385 | 1.771 | 2.319 | 2.318 |
| Disco do reranker, modelo e tokenizer (MB) | — | 136 | 358 | 588 | 2.289 | 2.289 |

Pela regra, cada reranker precisava ganhar no MRR em mais Perguntas do que perde (item 1), com significância ou sem perder no recall@5 (item 2), e ficar abaixo de 1 s no p95 (item 3). Os quatro candidatos falham no item 1 e no item 3. A variante agrupada, medida no reranker de maior MRR (o bge em float32), ganha dele em 1 Pergunta e não perde nenhuma (`carencia-do-auxilio-doenca`, de 8º para 4º), mas só entraria junto com ele.

As Perguntas da #46 (posição do artigo esperado):

| Pergunta | vetorial | mMiniLMv2 int8 | gte int8 | bge int8 | bge float32 | bge float32, uma janela por artigo |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `sair-do-aluguel-antes` | 16 | 17 | 13 | 6 | 6 | 6 |
| `fiador-e-deposito-juntos` | 7 | 9 | 11 | 5 | 5 | 5 |
| `cpf-na-farmacia-para-propaganda` | 18 | 3 | 11 | 5 | 5 | 5 |
| `retirar-a-queixa-do-soco` | fora | fora | fora | fora | fora | fora |
| `medida-protetiva-contra-ex-namorado` | fora | fora | fora | fora | fora | fora |

Por conjunto, o MRR da vetorial é 0,84 no Conjunto e 0,64 na fumaça; o do bge em float32, 0,65 e 0,49. As tabelas do `comparar`, com a posição do artigo esperado em cada Pergunta, estão em [`dados/avaliacao/resultados/2026-12-21_comparacao-reranking-conjunto.md`](../../dados/avaliacao/resultados/2026-12-21_comparacao-reranking-conjunto.md) e [`..._fumaca.md`](../../dados/avaliacao/resultados/2026-12-21_comparacao-reranking-fumaca.md).

## Por que perde

- **Ele mexe em tudo, e não só nos casos difíceis.** A regra mede as 42 respondíveis, e a vetorial acerta o 1º lugar em 32. O reranker não sabe quais são as fáceis: ele reordena as 20 de toda Pergunta.
- **Ele parece gostar da palavra igual.** Em `site-sem-cnpj-nem-endereco` ("Comprei num site que não mostra CNPJ nem endereço…"), o bge põe em 1º o art. 42-A do CDC, que pede "o nome, o endereço e o número de inscrição no … CNPJ" nos documentos de **cobrança**, à frente do art. 2º do decreto do comércio eletrônico, que a vetorial punha em 1º. Em `geladeira-com-defeito-e-o-fabricante`, o art. 12 (o fabricante responde pelo defeito) passa à frente do art. 18 (a loja responde junto com o fabricante), que é a resposta. O mMiniLMv2 foi treinado no MS MARCO traduzido, e os outros dois, em pares de busca de vários tipos; nesses dados, repetir as palavras da pergunta costuma ser sinal de relevância. Na lei, muitos artigos usam as mesmas palavras para regras diferentes. É uma leitura de dois exemplos, e não uma medida.
- **O int8 não é o culpado.** O bge em float32, que dá as pontuações da referência, tem o mesmo placar do int8 (MRR de 0,62 contra 0,61). A diferença de logit da quantização (seção 7.1 do conceito) troca vizinhos, mas não muda o quadro.
- **Nenhum reranker traz o que a busca não trouxe.** `retirar-a-queixa-do-soco` e `medida-protetiva-contra-ex-namorado` continuam fora dos 20.

## Consequências

- A API e a produção não mudam. O `recuperar` e o `avaliar` ganham o `--rerank` e o `--uma-janela-por-artigo`; o `baixar-modelo --reranker` baixa os seis do catálogo com o hash conferido. O CI não baixa nenhum reranker: o teste de consistência pula sem eles, e os testes com o reranker falso continuam. Em troca, uma mudança no `reranking.py` pode quebrar o pipeline real sem o CI ver; quem mexer nele roda a consistência com os modelos baixados (seção 9 do conceito).
- **A #46 fica com um número novo.** O bge sobe as três Perguntas com história que estão entre os 20 (16º → 6º, 18º → 5º, 7º → 5º), sem resolver as duas que estão fora. A complementaridade sugere uma fusão das duas ordens, por exemplo pelo RRF da #107, que só tiraria o 1º da vetorial quando o reranker discordasse muito. Isso não foi medido: escolhida depois de ver estes números, a ideia teria de ser medida no Conjunto de validação, ou com uma regra própria, numa issue nova.
- **Memória.** O reranker mais leve acrescenta uns 210 MB ao processo (1.011 contra 803 MB); o bge em int8, uns 970 MB. Com a API já acima dos 512 MB da fase 5 (#50), nenhum caberia sem um plano próprio.
- **Latência.** Mesmo o mMiniLMv2, o menor, leva mais de 1 s no p95, porque são 20 inferências por Pergunta, uma por par (seção 7.1 do conceito). Em lote, o float32 seria mais rápido, mas o float32 é o maior em memória.
- As execuções com o reranker ficam versionadas. O `calibrar-corte` as recusa, porque a ordem dos Trechos não é a da busca vetorial.

## Limites da medição

- **Latência com outra carga na máquina.** Outro agente rodava a #110 ao mesmo tempo, com o Ollama na GPU e execuções do `avaliar` em containers (o `docker ps` antes de uma das execuções mostrou outro `python:3.13-slim`). Por isso a latência do `avaliar` oscila: a fumaça do mMiniLMv2 deu 5,3 s no p50, contra 1,3 s no Conjunto, e a vetorial sem reranker passou de 1 s no p95 da fumaça (1.684 ms), contra 228 ms no Conjunto. Uma medição à parte, em que cada Pergunta passa por todas as configurações em rodízio, no mesmo processo, deu a mesma ordem: 183, 1.412, 2.524, 5.301 e 14.167 ms no p50, da vetorial ao bge em float32. O veredito não depende da latência, porque todos já falham no MRR. Pico de memória, latência intercalada e condições em [`dados/avaliacao/resultados/2026-12-21_reranking-memoria-e-latencia.md`](../../dados/avaliacao/resultados/2026-12-21_reranking-memoria-e-latencia.md).
- **Sem limite de CPU.** As execuções rodaram num container `python:3.13-slim` sem `--cpus`, nas 12 CPUs da máquina. Com `--cpus=4`, como na #69, o ONNX Runtime abre 12 threads para 4 CPUs, e tudo fica de 3 a 10 vezes mais lento: a vetorial deu 304 ms no p50 e o mMiniLMv2, 3.401 ms. Essas execuções foram descartadas (seção 12 do conceito).
- **O pico de memória é do `avaliar`,** como no ADR 0006: os dois modelos carregados e as Perguntas uma a uma. A API tem o servidor por cima.
- **512 tokens por par.** O reranker vê o cabeçalho e o começo de cada Trecho; nos 162 Trechos com mais de 480 tokens, o fim fica de fora. O bge e o gte aceitam mais, a um custo maior de latência e memória. Não medimos.
- **Um só Conjunto, que também escolheu.** A regra não depende de significância, e o placar não é apertado: o melhor perde 14 Perguntas para ganhar 8.
