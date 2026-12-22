# Reranking com cross-encoder

Leitura para a issue #109. A busca vetorial, a distância de cosseno e os prompts de tarefa estão em `embeddings-e-cosseno.md`; o corte de similaridade em `corte-de-similaridade.md`; as métricas (recall@5, MRR, latência) e o teste de sinal em `avaliacao.md` e `modelos-de-embedding.md`, seção 7. Este documento explica o que um reranker faz, por que ele pode ajudar onde o modelo de embedding falha, quais modelos entram na medição, quanto eles custam e como decidir. A decisão, com os números, fica no ADR 0013.

## 1. Por que reordenar

A busca devolve os 20 Trechos mais próximos da Pergunta. A ordem deles importa duas vezes:

- **Nas métricas.** O recall@5 olha os 5 primeiros, e o MRR, a posição do primeiro Trecho do artigo esperado.
- **Na Resposta.** O prompt tem um orçamento de 3.500 tokens e para no primeiro Trecho que não cabe (`montagem-do-prompt.md`). Cabem uns 11 artigos. Um artigo certo em 16º lugar não chega ao LLM.

A #46 mostrou a busca vetorial errando essa ordem por causa da redação da Pergunta. Nem outro modelo de embedding (ADR 0006), nem outro chunking (ADR 0008), nem a busca léxica (ADR 0011) resolveram. Na Indexação 14, a final da fase 2:

| Pergunta | Posição do artigo esperado | O que atrapalha |
| --- | ---: | --- |
| `sair-do-aluguel-antes` | 16º | a história: "dois anos e meio" casa com "trinta meses" do art. 46 |
| `cpf-na-farmacia-para-propaganda` | 18º | a história |
| `fiador-e-deposito-juntos` | 7º | o vocabulário: "fiador" e "depósito" contra "fiança" e "caução" |
| `retirar-a-queixa-do-soco` | fora dos 20 | história e vocabulário |
| `medida-protetiva-contra-ex-namorado` | fora dos 20 | vocabulário |

Um reranker é um segundo modelo, mais caro e mais atento, que olha só os 20 que a busca trouxe e os põe em outra ordem. Ele **não traz Trecho novo**: nas duas últimas Perguntas da tabela, o artigo certo não está entre os 20, e nenhum reranker o encontra.

## 2. Bi-encoder × cross-encoder

O modelo de embedding é um **bi-encoder**: Pergunta e Trecho passam pelo modelo **separados**, cada um vira um vetor, e a busca compara os vetores.

```
Pergunta ──► modelo ──► vetor ─┐
                               ├─► cosseno
Trecho   ──► modelo ──► vetor ─┘
```

A vantagem é o custo. Os 4.739 Trechos da Indexação 14 foram vetorizados uma vez, no `indexar`. A cada Pergunta, o modelo roda uma vez só, e o banco compara um vetor com 4.739 em 14 ms (ADR 0007).

A desvantagem é que a Pergunta inteira vira **um** vetor de 768 números **antes** de o modelo ver qualquer Trecho. Em `sair-do-aluguel-antes` ("Assinei um aluguel de dois anos e meio, mas comprei um apartamento e quero me mudar no décimo mês. Quanto tenho que pagar ao dono para sair antes?"), o vetor resume tudo: a duração do contrato, a compra do apartamento, a mudança e a dúvida. O art. 46 da Lei do Inquilinato fala de "prazo igual ou superior a trinta meses", e o resumo casa com ele.

O **cross-encoder** lê Pergunta e Trecho **juntos**, como um texto só, e devolve um número: quão bem esse Trecho responde a essa Pergunta.

```
[início] Pergunta [separador] Trecho [fim] ──► modelo ──► pontuação
```

Dentro do modelo, a atenção liga cada palavra da Pergunta a cada palavra do Trecho. "Quanto tenho que pagar … para sair antes" pode olhar direto para "o locatário, todavia, poderá devolvê-lo, pagando a multa pactuada, proporcional ao período de cumprimento do contrato", do art. 4º. O modelo foi treinado com pares (pergunta, passagem) marcados como relevantes ou não, para dar nota alta ao par em que a passagem **responde** à pergunta, e não ao par que só fala do mesmo assunto.

O preço é que nada se calcula antes: a pontuação depende da Pergunta. São 20 inferências por Pergunta, cada uma com os tokens dos dois textos. Por isso o cross-encoder não substitui a busca. Ele reordena o que ela trouxe: a busca, barata, separa 20 de 4.739; o reranker, caro, ordena os 20.

| | Bi-encoder (busca) | Cross-encoder (reranker) |
| --- | --- | --- |
| Entrada | um texto por vez | o par Pergunta + Trecho |
| Saída | um vetor | uma pontuação |
| Trechos pré-calculados | sim, no `indexar` | não |
| Inferências por Pergunta | 1 | 20 |
| Vê a relação entre as palavras dos dois textos | não, só os resumos | sim |

## 3. Onde ele entra

```
Pergunta → embedding → busca (20) → corte de 0,75 → reranker → hidratação → prompt
```

O reranker recebe os Trechos que passaram do corte, na ordem da busca, e devolve os mesmos Trechos em outra ordem. O texto que ele lê é o texto do Trecho gravado na Indexação (`trecho.texto`), o mesmo que foi vetorizado, com o cabeçalho `Norma › hierarquia › artigo`. O cabeçalho ajuda: "Lei do Inquilinato › … › Da locação em geral › Art. 4º" diz ao modelo de que trata o artigo antes do texto dele.

Ele é uma **opção** do `recuperar` e do `avaliar` (`--rerank <apelido>`), desligada por padrão. A API não muda. O nome do reranker entra no nome do diretório de resultados (`..._recuperacao_rerank-<apelido>`), como a busca entrou na #107.

### 3.1 Empate

Dois Trechos com a mesma pontuação ficam na ordem da busca vetorial. A ordenação é estável: ordenar pela pontuação, do maior para o menor, mantém a ordem de chegada entre os iguais. Assim, a mesma Pergunta dá sempre a mesma lista, e um reranker que devolve tudo igual não muda nada.

### 3.2 A pontuação

Os três candidatos devolvem um *logit*, um número sem limite (de uns −10 a +10). Os autores sugerem a sigmoide para levá-lo a [0, 1], mas a sigmoide não muda a ordem, e a ordem é tudo o que o reranker decide aqui. O `avaliar` não grava a pontuação: ela não se compara entre modelos, e a ordem já está nos Trechos gravados.

## 4. Por que o reranker não decide a Recusa

O corte de similaridade continua sobre a distância de cosseno da busca vetorial, em 0,75 (ADR 0009):

- **A escala é outra.** O corte foi calibrado nas distâncias do EmbeddingGemma, com as Perguntas não respondíveis acima de 0,78 e as respondíveis abaixo de 0,75. O logit do reranker não tem essa calibração. Um corte sobre ele exigiria outra calibração, com o mesmo Conjunto pequeno, e outra issue.
- **O reranker só ordena o que entrou.** Ele roda depois do corte. Se nenhum Trecho passou (`bolo-de-cenoura`, `iphone-ou-samsung`), não há o que reordenar, e a Pergunta vira Recusa sem chamar o reranker nem o LLM. Se algum passou, os mesmos Trechos chegam ao prompt, em outra ordem.
- **A Recusa pelo corte é idêntica, por construção.** O conjunto de Trechos depois do reranker é o mesmo de antes. A distância do 1º Trecho e a diferença do 1º ao 10º saem de `distancias`, gravadas na ordem da busca vetorial, antes do reranker. Mesmo assim, o `calibrar-corte` recusa execuções com reranker: a poda do contexto que ele simula procura o primeiro Trecho do artigo esperado em `trechos`, supondo a ordem da busca vetorial, e o reranker muda essa ordem.

O que o reranker pode mudar é a **Recusa do LLM**: com outra ordem, outros artigos cabem no orçamento, e o LLM pode achar ou não a base. Isso só se mede com o LLM, na combinação final da fase 3, como na #107.

## 5. Os candidatos

Conferidos no Hugging Face em 21/12/2026, na revisão fixada de cada repositório. Todos são multilingues, têm export ONNX e são modelos de classificação de sequência com uma saída (`logits`).

| | mMiniLMv2 mMARCO | bge-reranker-v2-m3 | gte-multilingual-reranker-base |
| --- | --- | --- | --- |
| Apelido | `mmarco-mminilmv2-l12-h384-v1-int8` | `bge-reranker-v2-m3-int8` | `gte-multilingual-reranker-base-int8` |
| Repositório do ONNX | `cross-encoder/mmarco-mMiniLMv2-L12-H384-v1` | `onnx-community/bge-reranker-v2-m3-ONNX` | `onnx-community/gte-multilingual-reranker-base` |
| Modelo original | o mesmo | `BAAI/bge-reranker-v2-m3` | `Alibaba-NLP/gte-multilingual-reranker-base` |
| Quem publicou o ONNX | os autores (a organização `cross-encoder`, do sentence-transformers) | onnx-community (conversão automática) | onnx-community |
| Arquivo | `onnx/model_quint8_avx2.onnx` | `onnx/model_quantized.onnx` | `onnx/model_quantized.onnx` |
| Pesos | uint8 (`MatMulInteger`) | int8 | int8 |
| Tamanho em disco (modelo + tokenizer) | 136 MB | 588 MB | 358 MB |
| Parâmetros | 118 M | 568 M | 306 M |
| Camadas × largura | 12 × 384 | 24 × 1.024 | 12 × 768 |
| Arquitetura | XLM-RoBERTa destilado (MiniLMv2) | XLM-RoBERTa large (do bge-m3) | GTE (RoPE) |
| Contexto do modelo | 512 tokens | 8.192 | 8.192 |
| Português | sim: treinado no mMARCO, o MS MARCO traduzido para 14 línguas, com o português entre elas | "multilingual" no cartão, herdado do bge-m3 (100+ línguas) | sim: mais de 70 línguas, com o português na lista do cartão |
| Licença | Apache 2.0 | Apache 2.0 (a do original) | Apache 2.0 |

O tamanho é o dos arquivos que o `baixar-modelo` baixa. Os tokenizers dos três são o do XLM-RoBERTa, com uns 250 mil tokens: só o `tokenizer.json` tem 17 MB.

Os mesmos repositórios têm o export em float32, na mesma revisão: 488 MB no mMiniLMv2, 2.289 MB no bge (`model.onnx` com `model.onnx_data`) e 1.275 MB no gte, com o tokenizer. Eles entram no catálogo, sem o `-int8` no apelido, pelo motivo da seção 7.1.

**Por que esses três.** O mMiniLMv2 é o menor reranker multilingue com ONNX do próprio autor, e o único treinado com dados em português de busca (o mMARCO foi traduzido pela Unicamp). O bge-reranker-v2-m3 é o reranker multilingue mais usado, e serve de teto: se nem ele ganhar, o problema não é o tamanho do modelo. O gte fica no meio, em tamanho e em custo.

**O export de terceiros.** O bge e o gte não têm ONNX no repositório do autor. Os do `onnx-community` são a mesma origem do EmbeddingGemma em produção (ADR 0005). O do bge foi convertido por um espaço automático. Por isso a conferência com a implementação de referência (seção 9) vale para os três, e não só para o de produção.

### 5.1 O que ficou de fora

| Modelo | Por quê |
| --- | --- |
| Jina Reranker v2 base multilingual | Licença CC BY-NC 4.0: **não comercial**. Tem ONNX oficial, 278 M. Descartado. |
| Jina Reranker v3 | CC BY-NC 4.0 também, e sem ONNX. Descartado. |
| Qwen3-Reranker 0.6B | Apache 2.0, mas sem ONNX no repositório da Qwen. É um LLM de 600 M que pontua pela probabilidade do token "yes", outro jeito de rodar. |
| mxbai-rerank-base-v2 | Apache 2.0, multilingue, mas sem ONNX e com 500 M (base Qwen2). |
| mMiniLM do mMARCO em português (`unicamp-dl/mMiniLM-L6-v2-pt-v2`) | MIT, treinado só em português, mas sem ONNX. Exportar seria um passo nosso, sem a conferência do autor. |
| ms-marco-MiniLM (L6, L12) | Só inglês. |
| Granite reranker, Ettin rerankers | Só inglês. |
| `Horizon-Labs/multilingual-reranker-small` | Apache 2.0 e ONNX, 268 MB em int8, sobre o mmBERT-small. Ficou de fora para limitar a medição a três; ele ocupa a faixa de tamanho do gte. |

## 6. Memória e o teto de 512 MB

A demo pública da fase 5 roda num container de 512 MB (#50). A API já passa disso sem reranker: 692 MB numa Pergunta, medidos em 10/12 (`test_memoria.py`). O reranker vem por cima, porque fica carregado ao lado do modelo de embedding.

Estimativa antes de medir, para o processo: os pesos int8 ficam na memória mais ou menos do tamanho do arquivo, e o tokenizer do XLM-RoBERTa ocupa algumas dezenas de MB. Por cima, as ativações de um par (seção 7). O mMiniLMv2 deve acrescentar uns 150 a 250 MB; o gte, uns 400 a 500 MB; o bge, uns 650 a 800 MB. Em float32, os pesos ocupam quatro vezes isso.

Nenhum cabe junto com a API nos 512 MB de hoje. A decisão 4 da #106 (o que fazer com uma técnica que passa do teto) está em aberto. Por isso, aqui a memória é **medida e registrada**, e não decide: uma técnica que passe do teto só fica se a fase 5 tiver um plano para ela (#105).

## 7. Contexto e truncamento

O par tem os tokens da Pergunta mais os do Trecho. O mMiniLMv2 lê no máximo 512. O bge e o gte leem até 8.192, mas os exemplos de uso dos dois autores usam `max_length=512`, e a memória da atenção cresce com o quadrado do comprimento. Para medir os três nas mesmas condições, **os três leem no máximo 512 tokens por par**.

O que passa disso é cortado **só do Trecho** (`only_second`): a Pergunta entra inteira. Uma Pergunta tem no máximo 500 caracteres, cerca de 130 tokens, e sobram uns 380 para o Trecho. Na Indexação 14, 162 dos 4.739 Trechos têm mais de 480 tokens no tokenizer do Gemma. Nesses, o reranker vê o cabeçalho e o começo do artigo, que é o caput, e perde o fim. O custo fica medido junto com o resto, como o contexto do e5 na #69.

Os 20 pares de uma Pergunta passam pelo modelo um por vez (seção 7.1).

### 7.1 O int8 dinâmico

Os três exports int8 são quantizados de forma **dinâmica**: os pesos ficam em int8 no arquivo, e a ativação que entra em cada multiplicação é convertida para int8 na hora, pelo `DynamicQuantizeLinear`, com uma escala calculada a partir dos valores daquele tensor. É o `MatMulInteger` do Arctic (`modelos-de-embedding.md`, seção 2.3), e não o int8 do EmbeddingGemma, que converte os pesos para float32 antes de multiplicar.

Duas coisas apareceram na implementação, antes de rodar qualquer reranker no Conjunto:

- **A pontuação dependia do lote.** A escala é uma só para o tensor inteiro, e num lote o tensor tem todos os pares e o enchimento. A mesma Pergunta com o mesmo Trecho dava notas diferentes conforme os vizinhos: até 0,14 no mMiniLMv2, 0,2 no bge e 0,6 no gte. A ordem de dois Trechos poderia mudar só porque um terceiro veio junto. Por isso o reranker roda **um par por inferência**, sem lote e sem enchimento. O custo é perder o paralelismo do lote; o ONNX Runtime ainda usa vários núcleos dentro de cada inferência.
- **O int8 se afasta da referência.** Nos seis pares da seção 9, o logit do int8 difere do da referência em float32 em até 0,74 no mMiniLMv2, 0,30 no bge e 0,94 no gte (no gte, 0,60 contra 1,55 no par do arrependimento com o art. 49). A ordem dos Trechos de cada Pergunta foi a mesma nos seis pares, mas eles são poucos. O export float32 do mesmo repositório, no mesmo pipeline, bate com a referência em até 1,5 × 10⁻⁵: o erro é da quantização, e não do nosso código.

No EmbeddingGemma, o int8 deu o mesmo recall@5 que o float32 (ADR 0006). Num reranker, a quantização pesa de outro jeito: ele decide a ordem por diferenças de logit entre Trechos parecidos, e um erro de 0,7 é do tamanho dessas diferenças. Por isso o float32 do int8 de maior MRR também é medido (seção 11).

**Latência, antes de medir.** O custo cresce com parâmetros × tokens. São uns 20 × 300 = 6.000 tokens por Pergunta. Pelo tempo do EmbeddingGemma, que vetoriza uma Pergunta de umas 60 posições em uns 100 ms com 24 camadas de 768, a estimativa grosseira é de umas centenas de milissegundos para o mMiniLMv2, uns segundos para o gte e uns 10 s para o bge. O int8 com `MatMulInteger` pode baixar isso. É a medição que diz.

## 8. Agrupar as janelas do mesmo artigo

O chunking v1 divide um artigo longo em janelas, e cada janela repete o caput (`chunking.md`). O ADR 0008 viu o custo: em `carencia-do-auxilio-doenca`, quatro janelas do art. 60 da Lei de Benefícios ocupavam as quatro primeiras posições. Ele deixou para a fase 3 a ideia de agrupar as janelas do mesmo artigo.

Na busca vetorial da Indexação 14, isso quase não pesa. Contando só artigos distintos, a posição do artigo esperado muda numa Pergunta só, `carencia-do-auxilio-doenca`: de 13º para 9º, ainda fora dos 5 primeiros. Com o reranker, pode pesar mais: as janelas de um artigo repetem o caput e o cabeçalho, e um cross-encoder que gosta do caput tende a dar nota alta a todas elas juntas.

A variante, **"uma janela por artigo no topo"**: depois do reranker, a melhor janela de cada artigo fica na posição dela, e as outras janelas do mesmo artigo vão para o fim da lista, na ordem do reranker. Os 5 primeiros passam a ter 5 artigos diferentes.

O risco: o prompt já junta as janelas do mesmo artigo num bloco só (`montar_prompt`), mas o orçamento conta Trecho por Trecho. Com a variante, a 2ª janela de um artigo longo vai para o fim e pode ficar fora do orçamento, levando junto o parágrafo que responde. Isso só se mede com o LLM.

A variante é medida no reranker de maior MRR (seção 11), com uma execução a mais por Conjunto. Sem reranker, ela não é medida: a conta acima mostra que não mudaria nada no recall@5.

## 9. Conferir com a implementação de referência

Errar o formato do par, o token separador ou a saída não dá erro: dá uma ordem pior. Por isso, como o ADR 0006 fez com o e5, as pontuações do nosso pipeline (ONNX Runtime e `tokenizers`) são comparadas com as da implementação de referência de cada modelo: `transformers` com PyTorch, `AutoModelForSequenceClassification` e o modelo original em float32, com o tokenizer do próprio modelo.

As pontuações de referência foram calculadas uma vez (transformers 5.27.1, torch 2.16.0, CPU), para seis pares com textos da Indexação 14, e ficam numa fixture pequena (`tests/fixtures/reranking_referencia.json`):

| Pergunta | Trecho |
| --- | --- |
| "Comprei um fone pela internet e me arrependi no dia seguinte. Posso devolver?" | CDC, art. 49 (arrependimento) |
| a mesma | CDC, art. 42 (cobrança de dívidas) |
| `sair-do-aluguel-antes` | Lei do Inquilinato, art. 4º (a multa proporcional) |
| a mesma | art. 46 (os trinta meses) |
| a mesma | art. 59, com 682 tokens: o par passa de 512, e o fim do Trecho é cortado |
| "Qual é a receita de bolo de cenoura com cobertura de chocolate?" | CDC, art. 49 |

O teste confere, para cada modelo do catálogo:

- **a mesma ordem** dos Trechos de cada Pergunta que a referência;
- **a mesma pontuação**, com tolerância de 10⁻⁴ no float32 e, no int8, uma tolerância acima da diferença medida na seção 7.1 (1,0 no mMiniLMv2, 0,5 no bge, 1,2 no gte), gravada na fixture;
- que a pontuação de um par não depende dos outros pares da mesma chamada.

Como no embedding (`test_embedding.py`), o teste pula sem o modelo baixado, e `EXIGIR_RERANKERS` (uma lista de apelidos) transforma a ausência em falha. O CI não baixa nenhum reranker: como ele não entra (ADR 0013), os 600 MB por execução não se pagam. Os testes com o reranker falso continuam no CI. Quem mexer no `reranking.py` roda a consistência na própria máquina, com os modelos baixados; o float32 do mMiniLMv2 confere o pipeline com a tolerância de 10⁻⁴.

## 10. O que se espera, antes de medir

- **`sair-do-aluguel-antes` (16º) e `cpf-na-farmacia-para-propaganda` (18º).** São o caso do cross-encoder: o artigo certo está entre os 20, e o erro é de ordem, causado pela história. Espera-se que os três subam o artigo certo. Se nem o bge subir, a história engana também quem lê os dois textos juntos.
- **`fiador-e-deposito-juntos` (7º).** O art. 62 tem "fiadores" e "depósito" literalmente. Um cross-encoder treinado no MS MARCO pode gostar das palavras iguais, como a busca léxica gostou (ADR 0011). Aqui não há aposta.
- **`retirar-a-queixa-do-soco` e `medida-protetiva-contra-ex-namorado`.** Fora dos 20: nada muda, em nenhum reranker.
- **As Perguntas que a vetorial já acerta em 1º.** São a maioria (o MRR da vetorial é 0,84 no Conjunto). O reranker pode tirar o artigo certo do 1º lugar. É aqui que um reranker fraco perde: ele mexe em tudo, e não só nos casos difíceis.
- **mMiniLMv2 contra o bge.** O bge tem cinco vezes os parâmetros e um treino mais recente; espera-se que ordene melhor. O mMiniLMv2 viu português de busca no treino, mas traduzido por máquina, e de perguntas da web, não de lei.
- **Latência.** Seção 7: o mMiniLMv2 deve caber em 1 s; o bge, não.

## 11. Regra de decisão

Escrita em 21/12/2026, antes de rodar qualquer reranker sobre o Conjunto ou a fumaça. Os únicos números olhados antes dela são os da vetorial, já versionados pela #74, e a conta da seção 8, feita sobre eles.

Cada reranker é comparado com a busca vetorial sem reranker, Pergunta por Pergunta, somando as 42 respondíveis do Conjunto da fase 2 (35) e da fumaça (7). Ele segue como **candidato** para a combinação final da fase 3 se:

1. no **MRR**, ganha da vetorial em mais Perguntas do que perde; **e**
2. ou essa vantagem no MRR é significativa pelo teste de sinal (p < 0,05), ou, no **recall@5**, ele não perde em mais Perguntas do que ganha; **e**
3. a **latência da busca** com o reranker fica abaixo de 1 s no p95, em cada uma das duas execuções (Conjunto e fumaça), medida como na seção 12.

Se mais de um passar, fica o de maior MRR nas 42; no empate, o de menor p95.

A **memória** é medida e registrada no ADR, contra o teto de 512 MB, mas não decide (seção 6).

O **float32** do int8 de maior MRR é medido também, como um quarto candidato, sob a mesma regra (seção 7.1). Este parágrafo foi acrescentado em 21/12/2026, depois da conferência com a referência e antes de rodar qualquer reranker sobre o Conjunto ou a fumaça.

A **variante agrupada** (seção 8) é medida no reranker de maior MRR, passe ele ou não na regra. Ela entra junto com ele só se ele passar e se, contra ele sem a variante, cumprir os itens 1 e 2.

"Candidato" quer dizer que a API continua igual nesta issue. A escolha de produção vem no fim da fase 3, com o Conjunto de validação, que não foi usado para escolher nada (#105). Se nenhum passar, o reranker não é adotado, e o código fica como opção do `avaliar`, para refazer a medição, como a busca léxica ficou (ADR 0011).

As cinco Perguntas da #46 aparecem no ADR uma a uma, mas não mudam a regra: elas já estão dentro das 42, e uma regra para cinco Perguntas escolhidas por serem difíceis mediria sorte.

## 12. Como medir

Na Indexação 14, com o corte de 0,75 e só a recuperação, no Conjunto da fase 2 e na fumaça:

```sh
uv run python -m artigocerto avaliar --conjunto ../dados/avaliacao/conjunto-fase-2.yaml --so-recuperacao --rotulo sem-rerank
uv run python -m artigocerto avaliar --conjunto ../dados/avaliacao/conjunto-fase-2.yaml --so-recuperacao --rerank <apelido>
```

E o mesmo na fumaça. A linha de base sem reranker é rodada de novo, nas mesmas condições, para a latência e a memória se compararem. O rótulo `sem-rerank` só evita o mesmo nome de diretório da linha de base da #107, gravada no mesmo dia.

- **Latência da busca, p50 e p95:** o `avaliar` grava, para cada Pergunta, o tempo de vetorizar, buscar, reordenar e hidratar. Com o reranker, entra a consulta dos textos dos Trechos e as 20 inferências.
- **Pico de memória:** cada execução roda num container `python:3.13-slim`, e o pico é o `ru_maxrss` do processo, lido por quem o iniciou. É o pico do `avaliar --so-recuperacao`: os dois modelos carregados e as Perguntas uma a uma, como a API faria. A API tem por cima o FastAPI e o resto do servidor.
- **O `comparar`**, com a vetorial sem reranker como 1ª coluna, conta Pergunta por Pergunta quantas cada reranker ganha e perde, com o teste de sinal.

**Sem limite de CPU.** A #69 rodou com `--cpus=4`, e a primeira execução desta medição também. Ela mostrou um problema do limite, e não do reranker: o ONNX Runtime não enxerga a cota do container e abre uma thread por CPU da máquina (12), que disputam 4 CPUs. Num teste à parte, os 20 pares do mMiniLMv2 levaram 3,0 s com `--cpus=4` e 1,1 s sem limite, e o embedding da Pergunta, 288 ms contra 98 ms. Com `--cpuset-cpus`, ele tenta fixar as 12 threads em CPUs que não existem, e fica pior. As execuções valem, então, sem limite, nas 12 CPUs da máquina, como a API roda hoje no Compose. A troca veio depois da primeira execução do mMiniLMv2 no Conjunto, e não mudou a regra: as execuções com 4 CPUs foram descartadas, e o ADR registra o número delas. A demo de 512 MB terá poucas CPUs, e ali o número de threads precisa ser fixado (`intra_op_num_threads`); isso é da fase 5.

Uma execução por vez, para que duas não disputem as CPUs. Outros processos da máquina podem pesar na latência; o ADR registra quais estavam rodando.

## 13. O que a medição mostrou

Os números completos e a decisão estão no ADR 0013; as tabelas do `comparar`, em `dados/avaliacao/resultados/2026-12-21_comparacao-reranking-conjunto.md` e `..._fumaca.md`. Contra o que a seção 10 esperava:

- **`sair-do-aluguel-antes` e `cpf-na-farmacia-para-propaganda`: como esperado, mas só no bge.** Ele sobe o art. 4º de 16º para 6º e os arts. 6º a 8º da LGPD de 18º para 5º. O mMiniLMv2 deixa o primeiro em 17º e acerta o segundo (3º); o gte sobe pouco (13º e 11º).
- **`fiador-e-deposito-juntos`: o bge sobe o art. 37 de 7º para 5º**, os outros dois o descem. Não havia aposta.
- **As duas fora dos 20 continuam fora**, como a seção 1 dizia.
- **As que a vetorial acerta em 1º: foi aqui que todos perderam.** São 32 das 42 respondíveis. O melhor, o bge em float32, mantém o 1º lugar em 18 delas. É o risco da seção 10: o reranker mexe em tudo.
- **O mMiniLMv2 é o pior**, e não o mais próximo do bge: MRR de 0,54 contra 0,81 da vetorial. Ter visto português de busca no treino não bastou.
- **O int8 e o float32 do bge empatam** (MRR de 0,61 e 0,62). A diferença de logit da seção 7.1 é real, mas pequena perto do que separa o reranker da vetorial.
- **Latência: nenhum cabe em 1 s.** Nem o mMiniLMv2, que leva mais de 1 s para os 20 pares.
- **A variante agrupada** muda só `carencia-do-auxilio-doenca`, de 8º para 4º, como a seção 8 previa: as janelas do art. 60 da Lei de Benefícios ocupavam o topo juntas.
- **A Recusa pelo corte não mudou**, como a seção 4 garantia: as distâncias e as Perguntas barradas são as mesmas em todas as colunas.

Nenhum reranker passou na regra da seção 11. A busca continua só vetorial.

## 14. Para conseguir explicar numa entrevista

- Qual a diferença entre um bi-encoder e um cross-encoder? Por que o cross-encoder costuma ordenar melhor, e por que ele não substitui a busca?
- Por que o reranker só olha os 20 primeiros? O que acontece com uma Pergunta cujo artigo certo está em 25º?
- Por que o reranker não decide a Recusa? O que mudaria se o corte fosse sobre a pontuação dele?
- Como o reranker pode piorar uma Pergunta que a busca já acertava?
- Por que conferir as pontuações com a implementação de referência, se o modelo "roda"?
- Por que o mesmo limite de 512 tokens para os três candidatos, e por que cortar o Trecho e não a Pergunta?
- O que é a quantização dinâmica, e por que ela fazia a nota de um par depender dos outros do lote?
- O que é a ordenação estável, e por que ela importa no empate?
- Por que agrupar as janelas do mesmo artigo pode ajudar o recall@5 e atrapalhar a Resposta?
- Por que a regra de decisão foi escrita antes de medir?
- Quanto custa o reranker em latência e em memória, e o que isso significa para a demo de 512 MB?
