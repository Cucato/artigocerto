# Busca léxica e fusão RRF

Leitura para a issue #107, da fase 3 (#105, histórias 2, 5 e 8). O código fica em três lugares: a consulta léxica em `api/src/artigocerto/busca/consultas.py`, a fusão RRF em `api/src/artigocerto/busca/fusao.py`, uma função pura, e a escolha da busca em `recuperar`, em `api/src/artigocerto/resposta/fluxo.py`. Leia antes `embeddings-e-cosseno.md` (a busca vetorial), `corte-de-similaridade.md` (seções 1 e 2) e `avaliacao.md` (seções 3 e 10).

Os exemplos são da Indexação 14, a ativa: EmbeddingGemma int8 (ADR 0006), chunking v1 (ADR 0008), 19 Normas e 4.739 Trechos. As contagens de Trechos por palavra saíram do banco de dev, com `to_tsvector('portuguese', texto)` calculado na própria consulta, sem mudar o esquema.

## 1. Por que procurar por palavras

A busca de hoje é **vetorial**: a Pergunta e cada Trecho viram vetores, e vêm os 20 Trechos de menor distância de cosseno. Ela acha o sentido mesmo sem palavra em comum, mas se prende à história da Pergunta (#46). Em `sair-do-aluguel-antes`, ela casou "dois anos e meio" com "trinta meses", e o artigo certo veio em 16º.

A **busca léxica** faz o contrário: ela procura as palavras da Pergunta no texto dos Trechos e ordena pelos que têm mais delas. É a busca dos mecanismos de busca clássicos. Ela não entende sentido, mas também não se distrai: se a Pergunta diz "multa" e "proporcional", o art. 4º da Lei do Inquilinato tem as duas palavras.

A **busca híbrida** junta as duas listas numa só, pela fusão RRF (seção 5). A ideia é que cada uma cubra o ponto cego da outra.

O risco já está medido na #46: em `fiador-e-deposito-juntos`, a Pergunta diz "fiador" e "depósito", e a lei diz "fiança" e "caução" (art. 37). O art. 62, sobre a ação de despejo, tem literalmente "fiadores" e "depósito". Uma busca por palavras tende a pôr o art. 62 à frente do 37, e não o contrário.

## 2. O `tsvector` em português

O PostgreSQL tem busca textual embutida, sem extensão. Ela tem duas peças:

- **`to_tsvector('portuguese', texto)`** transforma o texto num `tsvector`: a lista dos **lexemas** do texto, com a posição de cada um. Um lexema é a palavra normalizada: em minúsculas, sem as palavras vazias ("o", "de", "que", "não") e reduzida ao radical pelo *stemmer* do português, o Snowball.
- **`tsquery`** é a consulta: lexemas ligados por `&` (E), `|` (OU) e `!` (NÃO). O operador `@@` diz se um `tsvector` casa com uma `tsquery`.

O que o stemmer faz com palavras do Acervo e das Perguntas:

| Palavra | Lexema | Trechos com o lexema |
| --- | --- | ---: |
| demitido, demitir | `demit` | 3 |
| demissão | `demissã` | 6 |
| despedida, despedir | `desped` | 19 |
| mandar embora | `mand` + `embor` | 39 e 33 |
| fiador, fiadores | `fiador` | 32 |
| fiança, fianças | `fianc` | 40 |
| depósito | `depósit` | 118 |
| deposito (sem acento) | `deposit` | — |
| caução | `cauçã` | 21 |
| aluguel | `aluguel` | 42 |
| alugar | `alug` | 23 |
| pode, poderá | `pod` | 1.650 |
| Lei | `lei` | 4.710 |

Três lições saem da tabela:

1. **O stemmer junta flexões, não sinônimos.** "Fiadores" casa com "fiador", e "despedir" com "despedida". Mas "demitido" e "demissão" ficam com radicais diferentes (`demit` e `demissã`), e "fiador" não casa com "fiança" (`fianc`). "Depósito" e "caução", ou "mandar embora" e "despedida", não têm nada em comum. **A história 2 da #105, "depósito → caução", a busca léxica não resolve, por construção.** Ela só pode ajudar quando a Pergunta usa a palavra da lei, ou uma flexão dela.
2. **O acento faz parte do lexema.** "deposito", sem acento, vira `deposit` e não casa com `depósit`. Quem escreve no celular costuma omitir acento. Tirar os acentos pede a extensão `unaccent` e uma configuração de busca própria, que ficam fora desta issue. O Conjunto da fase 2 está escrito com acentos, então a medição não vê esse defeito: ele fica registrado como limite.
3. **Algumas palavras estão em quase todo Trecho.** O cabeçalho do chunking v1 (`chunking.md`, seção 2) começa com o nome oficial da Norma, e por isso `lei` está em 4.710 dos 4.739 Trechos, e `art` em todos. "Pode" (`pod`) está em 1.650. Essas palavras casam com tudo e não distinguem nada. Algumas palavras do dia a dia também não são vazias para o stemmer: "pra" e "dá" viram os lexemas `pra` e `dá`.

O `tsvector` é calculado sobre o `texto` do Trecho, o mesmo que o modelo de embedding vetorizou, com o cabeçalho. As duas buscas olham o mesmo texto.

## 3. Qual consulta

O PostgreSQL tem três jeitos de transformar a Pergunta numa `tsquery`:

- **`plainto_tsquery`**: normaliza a Pergunta como o `to_tsvector` e liga todos os lexemas com `&`.
- **`websearch_to_tsquery`**: faz o mesmo, mas entende a sintaxe de um buscador: aspas para frase, `or` e `-` para excluir uma palavra.
- **OU dos lexemas**: os mesmos lexemas do `plainto_tsquery`, ligados por `|`.

O E de todos os termos não serve para uma Pergunta. A de `fiador-e-deposito-juntos` ("O dono do apartamento que quero alugar pede um fiador e também um depósito adiantado. Ele pode cobrar as duas coisas juntas?") vira 13 lexemas: `don & apart & quer & alug & ped & fiador & depósit & adiant & pod & cobr & duas & cois & junt`. Nenhum dos 4.739 Trechos tem os 13. Com o OU, 2.261 Trechos casam com algum deles. Quanto mais longa a Pergunta, e as Perguntas com história são as mais longas, menor a chance de o E casar alguma coisa. O `websearch_to_tsquery` tem o mesmo E e ainda trata o `-` como exclusão: "receita de bolo -cenoura" exclui "cenoura". Quem pergunta não escreve sintaxe de buscador.

**A escolha é o OU dos lexemas**, montado a partir do `plainto_tsquery`, que já faz o trabalho de normalizar e tirar as palavras vazias:

```sql
replace(plainto_tsquery('portuguese', %(texto)s)::text, ' & ', ' | ')::tsquery
```

O texto de uma `tsquery` tem cada lexema entre aspas simples, e um lexema nunca tem espaço, então trocar `' & '` por `' | '` só troca os operadores. Uma palavra com hífen ("ex-namorado") vira três lexemas, `ex-namor`, `ex` e `namor`, e a troca deixa os três no OU.

Com o OU, quase todo Trecho casa com alguma coisa, e o filtro deixa de filtrar. O que decide é a **ordem**.

## 4. A ordem: `ts_rank` não é BM25

O PostgreSQL ordena com o `ts_rank(vetor, consulta, normalizacao)`. Ele soma, para cada lexema da consulta que o Trecho tem, um peso que cresce com quantas vezes o lexema aparece no Trecho. A normalização escolhida é a `1`: divide o resultado por `1 + log(tamanho do Trecho)`. Sem ela, um Trecho longo, como uma janela do art. 5º da Constituição, casa mais lexemas só por ser longo.

A **BM25**, a ordem dos buscadores clássicos (Lucene, Elasticsearch), tem três ingredientes:

1. **IDF** (*inverse document frequency*): um lexema raro no Acervo vale mais que um comum. `cauçã` está em 21 Trechos, e `pod` em 1.650: na BM25, casar "caução" vale muito mais que casar "pode".
2. **Saturação** (o parâmetro `k1`): a 10ª ocorrência de uma palavra no Trecho vale quase nada a mais que a 3ª.
3. **Normalização pelo tamanho médio** (o parâmetro `b`): o Trecho é comparado com o tamanho médio dos Trechos, e não com uma escala fixa.

O `ts_rank` tem uma forma de saturação e de normalização pelo tamanho, mas **não tem IDF**. Ele não sabe quantos Trechos têm cada lexema, porque olha um Trecho de cada vez. Para ele, casar `pod` vale o mesmo que casar `cauçã`.

**Isso importa para o RRF?** Em parte. O RRF usa só a posição de cada Trecho na lista, e não o valor do `ts_rank`. Por isso a escala não importa: o `ts_rank` vai de 0 a algo como 0,1, a distância de cosseno vai de 0 a 2, e não é preciso pôr os dois na mesma régua. Mas a **ordem** importa, e sem IDF ela pode ser pior. Um Trecho com "pode" três vezes pode ficar à frente de um com "caução" uma vez.

Medimos o `ts_rank` como ele é, porque é o que o PostgreSQL tem sem extensão. A BM25 pede uma extensão (como a `pg_search`) ou o IDF calculado à mão com `ts_stat`, e qualquer das duas é outra issue. Se a léxica perder por causa da ordem, a tabela Pergunta por Pergunta deve mostrar Trechos que casam só palavras comuns no topo, e isso fica registrado no ADR.

Empates no `ts_rank` (dois Trechos com o mesmo valor) são desfeitos pelo id do Trecho, para que a busca devolva sempre a mesma lista.

## 5. A fusão RRF

### 5.1 A fórmula

A **Reciprocal Rank Fusion** (Cormack, Clarke e Büttcher, 2009) junta várias listas ordenadas numa só, olhando só as posições:

```text
pontuação(Trecho) = soma, em cada lista em que ele aparece, de 1 / (k + posição)
```

A posição começa em 1. Um Trecho que não está numa lista não ganha nada dela. A lista fundida ordena os Trechos pela pontuação, do maior para o menor, e a busca fica com os 20 primeiros. Cada lista de entrada também tem 20 Trechos: a fusão olha no máximo 40.

### 5.2 O k = 60

O `k` é o valor do artigo original, e o ponto de partida da spec (#105). Ele achata a vantagem das primeiras posições:

| Posição | 1 / (60 + posição) |
| ---: | ---: |
| 1 | 0,0164 |
| 2 | 0,0161 |
| 10 | 0,0143 |
| 20 | 0,0125 |
| 20ª nas duas listas | 0,0250 |

O 1º lugar vale só 31% a mais que o 20º. A consequência é forte: **com k = 60 e listas de 20, um Trecho que está nas duas listas, em qualquer posição, fica à frente de qualquer Trecho que está numa só**, porque o pior caso nas duas (2 × 0,0125 = 0,0250) é maior que o melhor caso numa (0,0164). A lista fundida tem então duas partes: primeiro os Trechos que as duas buscas acharam, pela soma; depois os que só uma achou, intercalados pela posição.

Um `k` pequeno faria o contrário: com `k` = 0, o 1º lugar vale 1 e o 2º, 0,5, e o 1º de uma lista só passaria à frente de quase todo Trecho das duas. Só o `k` = 60 é medido. Mexer nele depois de ver os resultados seria ajustar ao Conjunto.

A previsão para `fiador-e-deposito-juntos`, escrita antes de medir: se o art. 62 está nas duas listas e o art. 37 só na vetorial, o 62 passa à frente do 37 na híbrida, qualquer que seja a posição do 37 na vetorial.

### 5.3 Empate

Dois Trechos podem ter a mesma pontuação. O caso comum é o 1º da vetorial que não está na léxica e o 1º da léxica que não está na vetorial: os dois valem 1/61. **No empate, vem antes o que aparece primeiro na primeira lista, que é a vetorial**; quem não está nela vem depois, na ordem da segunda. A vetorial é a busca de produção, a que foi medida nas fases 1 e 2, e por isso desempata.

### 5.4 Por que posições, e não pontuações

Somar a similaridade de cosseno com o `ts_rank` exigiria pôr os dois na mesma escala, e não há escala natural: o `ts_rank` não tem teto, e uma distância de 0,45 não quer dizer o mesmo em todas as Perguntas. Normalizar cada lista (dividir pelo maior valor, por exemplo) é sensível a um valor extremo. O RRF evita a pergunta, ao custo de jogar fora a informação de quão melhor o 1º é que o 2º.

## 6. O corte e a Recusa

O corte de similaridade (`corte-de-similaridade.md`) é uma distância de cosseno, e a léxica não tem distância. A regra:

- **Todo Trecho tem a sua distância vetorial**, inclusive o que veio só da léxica. A consulta léxica calcula a distância de cada Trecho que devolve, com o vetor da Pergunta, na mesma consulta.
- **O corte vale para cada Trecho**, em qualquer busca: Trecho com distância acima de 0,75 não vai para o prompt. Um Trecho que a léxica achou por uma palavra solta, mas que fala de outro assunto, fica de fora como ficaria na vetorial.
- **A Recusa continua decidida pela distância vetorial**: se nenhum Trecho passa do corte, a Pergunta vira Recusa sem chamar o LLM.

Na híbrida, a Recusa pelo corte é **exatamente** a da vetorial. O 1º da vetorial, o Trecho mais próximo do Acervo inteiro, sempre fica entre os 20 fundidos: para tirá-lo, seriam precisos 20 Trechos com pontuação maior, e só um Trecho das duas listas passa dele, enquanto só há 19 outros Trechos na lista vetorial. Se ele passa do corte, a Pergunta passa; se não passa, nenhum Trecho do Acervo passa.

Na léxica sozinha, a Recusa é a de cada Trecho: se os 20 que ela achou estão todos acima de 0,75, a Pergunta vira Recusa, mesmo que algum outro Trecho estivesse abaixo.

### 6.1 O que o `avaliar` grava

O `avaliar` grava as distâncias de tudo o que a busca devolveu, antes do corte (`avaliacao.md`, seção 10), e calcula a partir delas a distância do 1º Trecho e a diferença entre o 1º e o 10º. As duas supunham a lista em ordem de distância. A decisão:

- **`distancias`** continua sendo a distância vetorial de cada Trecho devolvido, **na ordem da busca**. Na vetorial, nada muda.
- **A distância do 1º Trecho passa a ser a menor das distâncias.** Na vetorial, é a mesma de antes, e os resultados antigos não mudam. Na híbrida, é a mesma da vetorial, pelo argumento acima. Em qualquer busca, é ela que decide a Recusa pelo corte.
- **A diferença entre o 1º e o 10º** é calculada sobre as distâncias em ordem crescente. Na vetorial, é a mesma de antes. Na léxica e na híbrida, ela mede o espalhamento dos Trechos devolvidos, e não o pico ou o platô da busca vetorial (`avaliacao.md`, seção 10.2): os números não se comparam com os da vetorial.
- **O `calibrar-corte` só aceita execuções da busca vetorial**, porque a calibração supõe os 20 Trechos mais próximos da Pergunta.
- O resultado grava o nome da busca, e o nome do diretório ganha `busca-lexica` ou `busca-hibrida` no fim, antes do rótulo. A vetorial não entra no nome, para que os nomes antigos continuem valendo.

## 7. Casos de borda

- **Pergunta sem nenhum termo do Acervo** (um texto sem sentido, como "xyzw blablabla"): a léxica devolve uma lista vazia, sem erro. A híbrida fica igual à vetorial. Uma Pergunta fora do assunto nem sempre cai aqui: "Qual a receita de bolo de cenoura?" vira `receit | bol | cenour`, e 24 Trechos, de sete Normas (o ECA, a CLT, o FGTS, a LGPD…), têm `receit`, de "receita" no sentido de dinheiro arrecadado. Esses Trechos ficam acima do corte, e a Recusa não muda (seção 6).
- **Pergunta só com palavras vazias** ("o que ele tem com isso?"): o `plainto_tsquery` devolve uma `tsquery` vazia, o PostgreSQL avisa (um `NOTICE`, não um erro), e nenhum Trecho casa. Mesmo resultado do caso anterior. A lista de palavras vazias do PostgreSQL é curta: "é" não está nela, e "Isso é para quem?" vira `é`, que está em 670 Trechos.
- **Trecho numa lista só:** ganha a pontuação de uma lista só. Pela seção 5.2, fica atrás de todo Trecho das duas.
- **As duas listas vazias:** a fusão devolve uma lista vazia. Na prática não acontece, porque a vetorial sempre devolve 20 Trechos.
- **O mesmo Trecho duas vezes na mesma lista:** é erro da busca, e a fusão recusa (`ValueError`), em vez de somar duas vezes.
- **Trecho da léxica acima do corte:** sai, como na vetorial.
- **Pergunta sem acento:** não casa com a palavra acentuada (seção 2). Limite registrado.
- **Empate no `ts_rank`:** desfeito pelo id do Trecho. **Empate no RRF:** desfeito pela ordem da vetorial (seção 5.3).

## 8. Como medir

Na Indexação 14, com o corte de 0,75 e só a recuperação (`avaliar --so-recuperacao`), no Conjunto da fase 2 (35 respondíveis) e na fumaça (7 respondíveis):

```sh
uv run python -m artigocerto avaliar --conjunto ../dados/avaliacao/conjunto-fase-2.yaml --so-recuperacao
uv run python -m artigocerto avaliar --conjunto ../dados/avaliacao/conjunto-fase-2.yaml --so-recuperacao --busca lexica
uv run python -m artigocerto avaliar --conjunto ../dados/avaliacao/conjunto-fase-2.yaml --so-recuperacao --busca hibrida
```

E o mesmo na fumaça. O `comparar` põe a vetorial como 1ª coluna: ele conta, Pergunta por Pergunta, quantas a léxica e a híbrida ganham e perdem no recall@5 e no MRR, com o teste de sinal (`modelos-de-embedding.md`, seção 7). As Perguntas da #46 têm destaque: `sair-do-aluguel-antes`, `fiador-e-deposito-juntos`, `retirar-a-queixa-do-soco`, `medida-protetiva-contra-ex-namorado` e `cpf-na-farmacia-para-propaganda`.

As Perguntas não respondíveis não entram na decisão: na híbrida, a Recusa pelo corte é a mesma da vetorial (seção 6). Se a híbrida virar candidata, o efeito dela na Resposta e na Recusa do LLM é medido na combinação final da fase 3, com o LLM.

A latência da busca é registrada, mas, neste experimento, a léxica calcula o `tsvector` de 4.739 Trechos a cada Pergunta (a estimativa, antes de medir, era de uns 300 ms; o `avaliar` mediu de 440 a 550 ms a mais no p50, ADR 0011). Com a coluna gerada e o índice GIN, que entram só se a híbrida for adotada, esse custo some.

### 8.1 Regra de decisão

Escrita em 21/12/2026, antes de rodar qualquer execução da léxica ou da híbrida. As únicas contagens feitas antes dela são as das seções 2 e 3: quantos Trechos têm cada lexema e quantos casam com o E e com o OU de uma Pergunta. Nenhuma diz a posição do artigo esperado.

A **híbrida** segue como candidata para a combinação final da fase 3, e a coluna `tsvector` gerada com o índice GIN entra como migração, se, somando as 42 respondíveis do Conjunto e da fumaça:

1. no MRR, ela ganha da vetorial em mais Perguntas do que perde; **e**
2. no recall@5, ela não perde em mais Perguntas do que ganha.

Se uma das duas falhar, a híbrida não é adotada: sem migração, e a busca de produção continua a vetorial. O código fica como opção do `avaliar`, para que os resultados possam ser refeitos, como ficou o chunking ingênuo (ADR 0008).

A regra não exige significância. Com 42 respondíveis, o teste de sinal precisa de 6 a 0 para ficar abaixo de 5%, e a técnica só vira candidata: a escolha da produção vem no fim da fase 3, com o Conjunto de validação, que não foi usado para escolher nada (#105). O p entra no ADR para dizer o tamanho da evidência.

A **léxica sozinha** é medida como referência, para explicar o que a híbrida faz, e não é candidata em nenhum caso: ela não acha nada numa Pergunta sem palavra do Acervo. Se ela ganhar da vetorial, isso é um achado que pede uma issue própria.

As cinco Perguntas da #46 aparecem no ADR uma a uma, com a posição do artigo esperado nas três buscas, mas não mudam a regra. Elas já estão dentro das 42, e uma regra própria para cinco Perguntas escolhidas por serem difíceis mediria sorte.

## 9. O que a medição mostrou

Os números completos e a decisão estão no ADR 0011; as tabelas do `comparar`, em `dados/avaliacao/resultados/2026-12-21_comparacao-busca-lexica-e-hibrida-conjunto.md` e `..._fumaca.md`.

- **A léxica quase nunca acha o artigo certo.** Nas 42 respondíveis, o recall@5 cai de 0,86 para 0,19, e o artigo esperado só vem entre os 20 em 11 Perguntas. Em 10 delas, a vetorial já o punha em 1º. É a lição 1 da seção 2: o Conjunto foi escrito sem abrir a lei, e a Pergunta diz "site", "CNPJ" e "depósito" onde a lei diz "sítio eletrônico", "Cadastro Nacional de Pessoas Jurídicas" e "caução".
- **A híbrida perde da vetorial.** O MRR cai de 0,81 para 0,56: ganha em 1 Pergunta e perde em 21. O recall@5 cai de 0,86 para 0,74: perde em 5 e não ganha em nenhuma. Pela regra da seção 8.1, ela não é adotada.
- **A seção 5.2 em ação.** Os Trechos que só a léxica acha se intercalam com os que só a vetorial acha, e o artigo certo perde posições. Em `fiador-e-deposito-juntos`, o art. 62 é o 1º nas duas buscas e continua 1º na híbrida, e o art. 37 cai de 7º para 11º. Em `sair-do-aluguel-antes`, o art. 4º sai dos 20.
- **A falta de IDF não explica.** Uma BM25 calculada à mão, depois da medição e fora da regra, melhora um pouco a léxica sozinha (recall@5 de 0,19 para 0,26) e piora a híbrida (MRR 0,52). A seção 4 tinha razão sobre a ordem, mas o problema maior é não haver palavra em comum.
- **A Recusa pelo corte não mudou**, como a seção 6 garantia. As três buscas barram as mesmas 3 Perguntas, as `fora_do_assunto`. A distância do 1º Trecho da híbrida é a da vetorial nas 54 Perguntas, e a da léxica nunca é menor, porque ela nem sempre traz o Trecho mais próximo.

## 10. Para conseguir explicar numa entrevista

- O que o `to_tsvector('portuguese', ...)` faz com "demitido", "demissão" e "fiadores"? Por que ele não resolve "depósito" e "caução"?
- Por que o E de todos os termos não serve para uma Pergunta escrita em linguagem natural?
- O que a BM25 tem que o `ts_rank` não tem? Por que a falta de IDF importa mesmo no RRF, que só olha posições?
- Como o RRF funciona, e o que o k = 60 faz? Por que, com listas de 20, um Trecho nas duas listas sempre ganha de um Trecho numa só?
- Por que fundir posições, e não somar a similaridade de cosseno com o `ts_rank`?
- A léxica não tem distância. Como o corte de similaridade e a Recusa continuam funcionando? Por que a Recusa pelo corte da híbrida é exatamente a da vetorial?
- Por que a regra de decisão foi escrita antes de medir, e por que ela não exige significância estatística?
