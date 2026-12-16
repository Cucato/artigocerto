# Comparar modelos de embedding

Leitura para a issue #69. O que é um embedding, a distância de cosseno e os prompts de tarefa estão em `embeddings-e-cosseno.md`; as métricas (recall@5, MRR, latência) em `avaliacao.md`; o campo `casos` do Conjunto em `conjunto-de-avaliacao.md`, seção 6. Este documento explica o que muda de um modelo de embedding para outro, quais modelos entram na comparação, o que se espera de cada um e como a comparação é feita. A escolha, com os números, fica no ADR 0006.

## 1. Por que comparar

A #46 mostrou a busca do EmbeddingGemma int8 errando por causa da redação da Pergunta, não do chunking:

- **Pergunta com história.** Em "Assinei um aluguel de dois anos e meio, mas comprei um apartamento e quero me mudar no décimo mês…", o modelo casou "dois anos e meio" com "trinta meses" (art. 46 da Lei do Inquilinato) e deixou o artigo certo, o art. 4º (multa proporcional), em 16º. Sem a história, o art. 4º vinha em 1º.
- **Sinônimo leigo.** "Fiador e depósito" contra "fiança e caução": o art. 37 veio em 7º, atrás de um artigo que tem literalmente as palavras "fiadores" e "depósito".

Nos dois casos, o cabeçalho do Trecho quase não mudou a posição. A causa está do lado do embedding. Por isso a fase 2 compara modelos antes de mexer na Pergunta (reescrita e reranking são da fase 3).

O ArtigoCerto ganha com um modelo melhor só se a melhora for maior que o custo. A API roda com teto de memória (a demo da fase 5 tem 512 MB, #50), e um modelo maior também deixa a busca mais lenta.

## 2. O que muda de um modelo para outro

### 2.1 Arquitetura

Todo modelo de embedding de texto é um *transformer*: o texto vira tokens, cada token vira um vetor, e camadas de atenção misturam a informação de cada token com a dos outros. O que muda é a família:

- **EmbeddingGemma** vem do Gemma 3, um modelo feito para **gerar** texto, com atenção só para trás (cada token olha os anteriores). O Google o adaptou para embedding com atenção nos dois sentidos, e treinou com dados em mais de 100 línguas. São 24 camadas.
- **multilingual-e5** é um **encoder** clássico: parte do XLM-RoBERTa, treinado desde o início com atenção nos dois sentidos para entender texto em 100 línguas. O e5 continuou o treino com pares (pergunta, passagem) de várias fontes, primeiro centenas de milhões de pares fracos (títulos e textos da Wikipédia, perguntas e respostas de fóruns) e depois conjuntos de busca rotulados, como MS MARCO e MIRACL. São 12 camadas.
- **Arctic Embed M v2.0**, da Snowflake, parte do GTE multilingual, também um encoder de 12 camadas, mas com posição por RoPE, o que permite textos longos (seção 2.5).

### 2.2 Dimensão

O vetor final tem 768 números no EmbeddingGemma, no e5-base e no Arctic, e 384 no e5-small. Mais dimensões cabem mais nuances, mas ocupam mais espaço no banco e deixam a busca exata um pouco mais lenta. Com 4.737 Trechos, a diferença no banco é pequena: 768 números em float32 são 3 KB por Trecho, 14 MB no total.

A coluna `trecho.embedding` não tem dimensão fixa (ADR 0004), e a busca faz o cast para a dimensão da Indexação. Por isso um modelo de 384 dimensões cabe ao lado dos de 768 sem mudar o esquema.

### 2.3 Quantização

Quantizar é guardar os pesos com menos bits. O EmbeddingGemma em float32 ocupa 1,2 GB; em int8, 309 MB (`embeddings-e-cosseno.md`, seção 6). O preço é um pequeno erro em cada peso, que se soma ao longo das camadas e muda um pouco o vetor. Medido em três textos do CDC, o vetor int8 e o vetor float32 do mesmo texto têm cosseno entre 0,994 e 0,996: quase o mesmo vetor, mas não o mesmo.

Por isso o EmbeddingGemma entra duas vezes na comparação: int8 (o atual) e float32 (sem quantização). A diferença entre os dois mede só o efeito da quantização, com o mesmo modelo, o mesmo tokenizer e os mesmos Trechos.

Há dois jeitos de rodar um modelo int8, e eles gastam memória de forma diferente:

- **O int8 do EmbeddingGemma** converte os pesos para float32 na hora de multiplicar (`DequantizeLinear` antes de cada `MatMul`). A conta é em float32; o int8 só economiza disco.
- **O int8 do Arctic** usa `MatMulInteger`: a multiplicação é feita em inteiros, e a tabela de embeddings já é consultada em int8 antes de virar float32 (a ordem que o grafo derivado da #50 criou para o EmbeddingGemma). Economiza disco e memória.

### 2.4 Prompts de tarefa

Todos os candidatos são **assimétricos**: Pergunta e Trecho entram com prefixos diferentes, porque foram treinados assim. Usar o prefixo errado, ou nenhum, piora a busca sem dar erro.

| Modelo | Pergunta | Trecho |
| --- | --- | --- |
| EmbeddingGemma | `task: search result \| query: ` | `title: none \| text: ` |
| multilingual-e5 | `query: ` | `passage: ` |
| Arctic Embed M v2.0 | `query: ` | nenhum |

Os prefixos vêm do cartão de cada modelo, e a Indexação os registra (ADR 0005).

### 2.5 Contexto máximo e truncamento

É o maior número de tokens que o modelo lê. O que passa disso é **cortado** antes do modelo: o fim do Trecho simplesmente não entra no vetor.

| Modelo | Contexto |
| --- | ---: |
| EmbeddingGemma | 2.048 tokens |
| multilingual-e5 | 512 tokens |
| Arctic Embed M v2.0 | 8.192 tokens |

O chunking v1 deixa um artigo inteiro em um Trecho até 800 tokens (`chunking.md`). No Acervo, 137 dos 4.737 Trechos da Indexação 4 passam de 512 tokens no tokenizer do Gemma, e o maior tem 1.280. No e5, esses Trechos perdem o fim. A comparação mede esse custo junto com o resto, porque é assim que o e5 rodaria em produção com o chunking v1. Ajustar os limites do chunking para 512 é da #70.

### 2.6 Pooling: de um vetor por token para um vetor por texto

O transformer devolve um vetor para cada token. O embedding do texto é um resumo deles, e cada modelo foi treinado com um resumo:

- **Média** (*mean pooling*): a média dos vetores dos tokens, sem o enchimento. É o do e5.
- **CLS:** o vetor do primeiro token, um token especial que o treino ensina a resumir o texto. É o do Arctic.
- **Média e camadas densas:** o EmbeddingGemma faz a média e passa o resultado por duas camadas lineares.

Nos exports do EmbeddingGemma e do Arctic, o resumo já está dentro do grafo ONNX, numa saída chamada `sentence_embedding`. Conferido no Arctic: ela é igual ao vetor do primeiro token, com diferença máxima de 1,5 × 10⁻⁸. O export do e5 devolve só os vetores dos tokens (`last_hidden_state`), e a média é feita no Python, com a `attention_mask` para não contar o enchimento.

Errar o pooling não dá erro: dá um vetor pior. No e5, o vetor do primeiro token dá similaridades parecidas com as da média, mas não foi o que o modelo aprendeu a produzir.

### 2.7 Tokenizer

Cada modelo tem o seu vocabulário: 262.144 tokens no Gemma e cerca de 250 mil no do XLM-RoBERTa, que o e5 e o Arctic herdaram. O mesmo texto vira um número diferente de tokens em cada um.

Isso importa no chunking, porque os limites do v1 (800 e 400) são contados no tokenizer do modelo de embedding: é ele que diz o que cabe no contexto. Com outro tokenizer, os 49 artigos longos, que viram janelas, podem ser divididos em pontos um pouco diferentes. Os Dispositivos e o texto de cada um são os mesmos em todas as Indexações; só o recorte desses artigos pode mudar. A comparação registra quantos Trechos cada Indexação tem.

Dois detalhes do tokenizer que só aparecem quando se troca de modelo:

- O `tokenizer.json` do Arctic já vem com truncamento em 512 e enchimento ligados. O `Embedder` desliga o enchimento (ele monta os lotes à mão, `embeddings-e-cosseno.md`, seção 7), troca o truncamento pelo contexto do modelo e desliga o truncamento do contador. Sem isso, o contador diria que um Trecho de 900 tokens tem 512, e o chunking não o dividiria.
- O ONNX do e5-small exige a entrada `token_type_ids`, que o e5-base e os outros não têm. Num modelo com um tipo de token só, ela é toda zero.

## 3. Os candidatos

Conferidos no Hugging Face em 15/12/2026, na revisão fixada de cada repositório. "Export oficial" quer dizer que o arquivo ONNX está no repositório do próprio autor do modelo, e não numa cópia de terceiros.

| | EmbeddingGemma 300M int8 (atual) | EmbeddingGemma 300M | multilingual-e5-base | multilingual-e5-small | Arctic Embed M v2.0 int8 |
| --- | --- | --- | --- | --- | --- |
| Repositório | `onnx-community/embeddinggemma-300m-ONNX` | o mesmo | `intfloat/multilingual-e5-base` | `intfloat/multilingual-e5-small` | `Snowflake/snowflake-arctic-embed-m-v2.0` |
| Arquivo | `onnx/model_quantized.onnx` (+ `_data`) | `onnx/model.onnx` (+ `_data`) | `onnx/model.onnx` | `onnx/model.onnx` | `onnx/model_quantized.onnx` |
| Pesos | int8 | float32 | float32 | float32 | int8 (`MatMulInteger`) |
| Tamanho em disco (modelo + tokenizer) | 330 MB | 1.255 MB | 1.127 MB | 487 MB | 328 MB |
| Parâmetros | ~300 M | ~300 M | 278 M | 118 M | 305 M (113 M fora da tabela de embeddings) |
| Camadas | 24 | 24 | 12 | 12 | 12 |
| Dimensão | 768 | 768 | 768 | 384 | 768 |
| Contexto | 2.048 | 2.048 | 512 | 512 | 8.192 |
| Pooling | dentro do grafo | dentro do grafo | média, no Python | média, no Python | CLS, dentro do grafo |
| Licença | Gemma Terms of Use | Gemma Terms of Use | MIT | MIT | Apache 2.0 |
| Quem publicou o ONNX | onnx-community (Hugging Face) | onnx-community | intfloat, o autor (PR de 2023) | intfloat, o autor | Snowflake, o autor (PR de 2024) |

O tamanho do EmbeddingGemma int8 inclui o grafo derivado da #50 (568 KB). Os parâmetros do e5 e do Arctic são, na maior parte, a tabela de embeddings: 250 mil tokens × 768 números são 192 M dos 278 M do e5-base. A tabela é consultada linha a linha; quem custa tempo de CPU são as camadas.

**O export do EmbeddingGemma não é do Google.** Ele está no `onnx-community`, a organização do Hugging Face que mantém o Transformers.js, e foi a escolha da fase 1 (ADR 0005). O repositório do Google (`google/embeddinggemma-300m`) não tem ONNX. Como o modelo atual já vem dali, a variante float32 vem do mesmo repositório, na mesma revisão. Para a família nova, a exigência é o export do próprio autor.

As licenças permitem o uso no ArtigoCerto. A do Gemma tem uma política de uso proibido (não usar para fins ilegais, por exemplo), que um RAG de legislação não fere. MIT e Apache 2.0 só pedem o aviso de licença.

## 4. O que ficou de fora

| Modelo | Por quê |
| --- | --- |
| Qwen3-Embedding 0.6B | O repositório da Qwen não tem ONNX; o único export é uma cópia do `onnx-community`. Além disso, tem o dobro dos parâmetros do EmbeddingGemma (600 M, 28 camadas): 614 MB em int8 e 2,4 GB em float32, longe do teto da API. Usa o vetor do **último** token, com enchimento à esquerda, outro pooling para implementar. |
| multilingual-e5-large | Export oficial, mas 2,2 GB em float32 (560 M parâmetros, 24 camadas e 1.024 dimensões). |
| BGE-M3 | Export oficial, mas 2,3 GB em float32 (568 M parâmetros). |
| GTE multilingual base | Sem ONNX no repositório da Alibaba. O Arctic M v2.0 parte dele e tem export oficial. |
| Granite Embedding 278M multilingual | Export oficial, licença Apache 2.0, mas é um XLM-RoBERTa base com 512 tokens de contexto, como o e5-base, e sem prompts de tarefa. Ficaria repetido. |
| Jina Embeddings v3 | Licença CC BY-NC 4.0: não comercial. |
| EmbeddingGemma em q4 | Cabe nos 512 MB (197 MB), mas usa outro operador (`MatMulNBits`) e muda os vetores. Fica para a fase 5 (#50), se o modelo escolhido for o EmbeddingGemma. |
| e5 em int8 (`model_qint8_avx512_vnni.onnx`) | Feito para CPUs com AVX-512 VNNI. Se um e5 ganhar, a quantização dele é um experimento à parte. |

## 5. O que se espera nas Perguntas com história e com sinônimo leigo

Os 34 respondíveis do Conjunto da fase 2 quase todos têm um caso difícil: 19 com história e 28 com sinônimo leigo (muitas têm os dois). Só 2 não têm nenhum. Na linha de base (EmbeddingGemma int8), 30 dos 34 têm o artigo esperado entre os 5 primeiros. As 4 que falham têm caso difícil:

| Pergunta | Casos | Posição do artigo esperado |
| --- | --- | --- |
| `cpf-na-farmacia-para-propaganda` | história | 18º |
| `carencia-do-auxilio-doenca` | sinônimo leigo | 13º |
| `retirar-a-queixa-do-soco` | história e sinônimo leigo | fora dos 20 |
| `medida-protetiva-contra-ex-namorado` | sinônimo leigo | fora dos 20 |

O que se espera de cada candidato, antes de medir:

- **EmbeddingGemma float32.** O vetor muda pouco (cosseno de 0,995 com o int8). Onde o artigo certo está bem à frente, nada muda. Onde a busca vê um platô de Trechos quase empatados, como os 20 primeiros da Lei do Inquilinato entre 0,46 e 0,49 na #46, uma diferença de 0,005 pode trocar a ordem de vizinhos, para cima ou para baixo. Não há motivo para esperar que a quantização seja a causa da #46: espera-se o mesmo recall, com uma ou duas Perguntas trocando de lugar.
- **multilingual-e5 (base e small).** Foi treinado justamente com pares (pergunta, passagem), muitos de fóruns, escritos por gente comum. Pode lidar melhor com o sinônimo leigo. Contra ele: o contexto de 512 tokens corta os Trechos longos, e as similaridades do e5 ficam todas espremidas entre 0,7 e 0,9 (seção 6). O small deve ficar abaixo do base: tem a mesma receita de treino e um terço do tamanho.
- **Arctic Embed M v2.0.** É o mais novo e o que o autor mostra melhor em busca multilíngue (MIRACL e CLEF, no cartão do modelo). É a aposta para o sinônimo leigo. Benchmarks não são lei brasileira escrita por leigos, porém, e é para isso que o Conjunto existe.
- **Pergunta com história, em todos.** Nenhum desses modelos foi treinado para ignorar o detalhe de uma história: o vetor da Pergunta resume tudo o que ela diz, inclusive o aniversário e o "estou me sentindo ótimo". Espera-se que nenhum resolva todos os casos com história. Se algum resolver mais que os outros, é sinal de que ele pesa melhor a dúvida dentro do texto; se nenhum resolver, a resposta da #46 está do lado da Pergunta (reescrita, fase 3).

## 6. Como a comparação é feita

O que muda entre as Indexações é **só o modelo**:

- **O mesmo Acervo.** As 18 Normas do banco de dev, sem rodar `carregar` no meio. Cada modelo gera uma Indexação nova, **sem ativá-la** (`indexar --modelo X --sem-ativar`). A Indexação ativa continua a 4 até a #74 trocar o modelo de produção.
- **O mesmo chunking**, v1 com os mesmos limites (800 e 400), contados no tokenizer de cada modelo (seção 2.7).
- **O mesmo Conjunto**, `conjunto-fase-2.yaml`, rodado com `avaliar --indexacao N --so-recuperacao`. O `avaliar` descobre o modelo pela Indexação: procura no catálogo o modelo com o mesmo hash. Sem o LLM, porque ele não muda a posição dos Trechos e levaria horas.
- **Sem o corte de similaridade** (`CORTE_DISTANCIA=2`, o maior valor que a distância de cosseno alcança). O corte de 0,75 foi calibrado para o EmbeddingGemma. O Arctic dá distâncias maiores para os mesmos pares (0,71 para a Pergunta do arrependimento e o art. 49, contra 0,50 no EmbeddingGemma), e um corte de 0,75 cortaria Trechos certos. O corte de cada modelo é calibrado depois da escolha (#71). Com o EmbeddingGemma, os 20 Trechos de toda Pergunta respondível da linha de base ficam abaixo de 0,69: sem o corte, o recall e o MRR são os mesmos.

O que se mede, além de recall@5 e MRR:

- **Latência da busca, p50 e p95:** o tempo de vetorizar a Pergunta e consultar o banco, gravado pelo `avaliar` para cada Pergunta. O modelo pesa aqui: a consulta no banco é a mesma para todos.
- **Tamanho em disco:** os arquivos que o `baixar-modelo` baixa (tabela da seção 3).
- **Pico de memória do `indexar` e da busca:** cada comando roda num container `python:3.13-slim` com 4 CPUs, como no #83, e o pico é o `ru_maxrss` do processo, lido por quem o iniciou. O pico da busca é o do `avaliar --so-recuperacao`: carregar o modelo e vetorizar as 42 Perguntas, uma por vez, como a API faz.
- **Tempo do `indexar`:** quanto leva para vetorizar o Acervo inteiro.

Um `indexar` por vez, para que dois não disputem as CPUs e a memória.

As distâncias de modelos diferentes não se comparam (`avaliacao.md`, seção 10.4). Medido nos mesmos três textos: no e5-base, a Pergunta do arrependimento fica a 0,176 do art. 49 e a 0,179 do art. 42 (o certo ganha por 0,003); no EmbeddingGemma, a 0,499 e a 0,730. O e5 ordena certo, mas com tudo espremido. O que conta para a busca é a ordem.

## 7. Quando uma diferença é de verdade

São 34 Perguntas respondíveis. Cada uma vale 1/34 do recall@5, cerca de 3 pontos percentuais. Um modelo com recall de 0,91 contra 0,88 acertou **uma** Pergunta a mais. Isso pode ser acaso: a Pergunta estava num platô, e qualquer mudança no vetor a faria subir ou descer.

O jeito de saber é comparar Pergunta por Pergunta, já que os dois modelos responderam as mesmas. Só importam as Perguntas em que eles **discordam**: o modelo A acerta e o B erra, ou o contrário. Se os dois modelos fossem igualmente bons, cada discordância seria uma moeda: 50% para cada lado. O teste exato de McNemar pergunta qual é a chance de a moeda dar um resultado tão desequilibrado quanto o observado.

- B ganha 2 e perde 0: a chance de 2 caras seguidas é 1/4, e, contando o desequilíbrio para o outro lado, 1/2. Nada se conclui.
- B ganha 6 e perde 0: 2 × (1/2)⁶ = 0,03. Aí é difícil ser acaso.
- B ganha 8 e perde 1: a chance de 1 coroa ou menos em 9 lances é 10/2⁹; o dobro dá 0,039. Também.

Com o Conjunto de 34, um modelo só é melhor com segurança (chance de acaso abaixo de 5%) se acertar pelo menos 6 Perguntas que o outro erra, sem perder nenhuma, ou algo equivalente. Na linha de base, só 4 Perguntas ficam fora dos 5 primeiros: nenhum modelo tem espaço para ganhar de forma significativa no recall@5. Ele pode, porém, **perder** de forma significativa.

No MRR, o raciocínio é o mesmo, com o sinal: em quantas Perguntas o artigo esperado subiu e em quantas desceu.

Quando a diferença não é significativa, a escolha fica com o custo: tamanho, memória e latência. Um modelo que empata na qualidade e cabe no teto da API vence um que empata e não cabe.

## 8. Casos de borda

- **Indexação de outro modelo.** O `avaliar` escolhe o modelo pelo hash da Indexação. Se o hash não estiver no catálogo, ele para com um erro, em vez de vetorizar a Pergunta com o modelo errado (ADR 0005).
- **Indexação sem ativar.** A API continua usando a ativa; uma Indexação de experimento não muda nada para quem pergunta.
- **O apelido do modelo** é o mesmo no diretório do modelo (`dados/modelos/<apelido>`) e no nome do diretório de resultados (`avaliacao.md`, seção 11.1). Um ponto no nome do repositório vira hífen: `snowflake-arctic-embed-m-v2.0` com `model_quantized.onnx` vira `snowflake-arctic-embed-m-v2-0-int8`.
- **O hash da identidade** continua sendo o dos arquivos baixados, e não o do grafo que roda. Para o EmbeddingGemma int8, ele não muda, e a Indexação 4 continua valendo.
- **Trecho maior que o contexto.** O tokenizer corta no contexto do modelo (512 no e5). O `trecho.tokens` grava o número de tokens antes do corte, para que se saiba quantos Trechos perderam o fim.

## 9. O que a medição mostrou

Os números completos e a decisão estão no ADR 0006; a tabela do `comparar`, com a posição do artigo esperado em cada Pergunta, em `dados/avaliacao/resultados/2026-12-16_comparacao-modelos-de-embedding.md`. Contra o que a seção 5 esperava:

- **EmbeddingGemma float32: como esperado.** O mesmo recall@5 (0,88) e o mesmo MRR (0,83). Duas Perguntas trocaram de lugar com vizinhos de platô e desceram uma posição cada (`cpf-na-farmacia-para-propaganda` de 18º para 20º, `fiador-do-primo` de 4º para 5º). A quantização não é a causa da #46.
- **multilingual-e5: bem pior que o esperado.** O base fez 0,59 de recall@5 e o small, 0,44. Contra o int8, o base perde 10 Perguntas e não ganha nenhuma (p = 0,002). Não foi o pooling nem o prefixo: os vetores do nosso pipeline são os da implementação de referência (diferença máxima de 1,4 × 10⁻⁷). Também não foi só o contexto de 512 tokens: das 10 perdidas, só 4 têm o artigo esperado num Trecho cortado, e 6 têm o artigo inteiro em menos de 400 tokens. O que se vê é a compressão da seção 6: a diferença entre o 1º e o 10º Trecho é de 0,012 no e5-base, contra 0,073 no EmbeddingGemma. Com tudo tão perto, uma palavra da história desempata para o lado errado.
- **Arctic Embed M v2.0: a aposta não se confirmou.** 0,68 de recall@5, e 0,68 também nas Perguntas com sinônimo leigo, contra 0,89 do EmbeddingGemma. Ele perde 7 Perguntas e não ganha nenhuma (p = 0,016). O melhor resultado em benchmarks multilíngues não se transferiu para leigos perguntando sobre lei brasileira, que é o que a seção 5 advertia.
- **Pergunta com história: nenhum resolve.** As quatro Perguntas que o EmbeddingGemma deixa fora dos 5 primeiros ficam fora em todos os outros também. `retirar-a-queixa-do-soco` e `medida-protetiva-contra-ex-namorado` não aparecem entre os 20 em nenhum modelo. Como a seção 5 previa para esse caso, a resposta da #46 está do lado da Pergunta (fase 3).

O custo não chegou a decidir nada, porque a qualidade não empatou. O único empate foi entre o int8 e o float32, e aí o int8 vence pelo disco (330 MB contra 1.255 MB).

## 10. Para conseguir explicar numa entrevista

- O que muda entre dois modelos de embedding além do "tamanho"? Arquitetura, dimensão, quantização, prompts, contexto, pooling e tokenizer: o que cada um afeta?
- Por que comparar o mesmo modelo em int8 e em float32? O que essa diferença isola?
- Por que o int8 do EmbeddingGemma não economiza memória como o do Arctic?
- Por que errar o prefixo ou o pooling não dá erro, e o que acontece com a busca?
- Por que um Trecho de 800 tokens é um problema para o e5 e não para o EmbeddingGemma?
- Por que medir a busca sem o corte de similaridade, e por que o corte de um modelo não serve para outro?
- Com 34 Perguntas, por que uma diferença de 3 pontos no recall pode ser acaso? Como o teste de McNemar decide?
- Por que um modelo melhor nos benchmarks públicos pode não ser melhor no ArtigoCerto?
- Quando a qualidade empata, o que decide a escolha?
- Por que o e5 perdeu mesmo com Trechos que cabem no contexto dele? O que a diferença entre o 1º e o 10º Trecho mostra?
- Como saber se um resultado ruim é do modelo ou de um erro na implementação?
