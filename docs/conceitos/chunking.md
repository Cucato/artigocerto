# Chunking

Leitura para a issue #5. O código que você vai escrever é `dividir_em_trechos` em `api/src/artigocerto/busca/chunking.py`: recebe um artigo (com seus Dispositivos vigentes) e devolve os Trechos que vão para a busca.

A seção 5 é da #70: duas estratégias novas ao lado do v1, o ingênuo e o v1 sem cabeçalho, para medir quanto cada decisão do v1 vale. A escolha, com os números, fica no ADR 0008.

## 1. Por que dividir

A busca compara a Pergunta com cada **Trecho** (glossário). O tamanho do Trecho muda o que o vetor representa:

- **Grande demais dilui.** O vetor de um texto é uma espécie de média do sentido. Um artigo com 20 assuntos vira um vetor "perto de tudo e longe de cada um". A Pergunta sobre um dos 20 assuntos não o encontra.
- **Pequeno demais perde o sentido.** O inciso "IV - prevalecer-se da fraqueza ou ignorância do consumidor…" (art. 39 do CDC) sozinho não diz que isso é uma **prática abusiva vedada**. Quem diz é o caput: "É vedado ao fornecedor… dentre outras práticas abusivas:".

O chunking v1 (decidido na entrevista de design, Q12) equilibra os dois.

## 2. O chunking v1

1. **Um Trecho por artigo** (caput, parágrafos, incisos e alíneas vigentes). O artigo é a unidade da Citação, então é a unidade natural da busca.
2. **Artigos longos viram janelas.** Acima de `limite_artigo` (800 tokens), o artigo é cortado em janelas de Dispositivos consecutivos de cerca de `tamanho_janela` (400 tokens), **cada uma começando pelo caput**. O caput repetido é a sobreposição que mantém o sentido.
3. **Nunca cortar um Dispositivo.** Um inciso com suas alíneas é indivisível: a alínea "a)" sem o inciso perde o sentido do mesmo jeito que o inciso sem o caput. Pelo mesmo motivo, um parágrafo leva junto os incisos que ele introduz (o § 1º do art. 52 da LGPD, com 11 incisos). A janela é repartida em **unidades**: cada inciso do caput e cada parágrafo, com tudo o que vem abaixo dele.
4. **Cabeçalho de contexto** no começo do texto: Norma › hierarquia › artigo. Ele ajuda a busca a casar "lei do consumidor" ou "contrato" mesmo quando o artigo não usa essas palavras.
5. **Cada Trecho informa os Dispositivos que cobre** (`id_local`). É isso que permite validar as Citações: o LLM só pode citar Dispositivos que estavam nos Trechos recuperados. O `indexar` rejeita Trecho vazio ou que aponte Dispositivo de outro artigo.

O que entra: só Dispositivos **vigentes**, já sem as Notas de alteração (o parser separou). O `ArtigoParaChunking` já chega filtrado e em ordem de leitura, começando pelo caput.

## 3. Tokens, não caracteres

Os limites são em **tokens do tokenizer do modelo de embedding**, porque é o que o modelo enxerga (e ele corta tudo depois de 2.048 tokens). `contar_tokens` é passado como parâmetro: no `indexar` é `Embedder.contar_tokens`; nos seus testes, pode ser uma função simples (contar palavras, por exemplo), o que deixa os testes rápidos e previsíveis.

## 4. Números reais do CDC

Tamanho dos 118 artigos vigentes do CDC, em tokens do EmbeddingGemma:

| | tokens |
|---|---|
| mediana | 93 |
| maior (art. 51, cláusulas abusivas) | 626 |
| art. 104-A (superendividamento) | 558 |
| art. 18 (vício do produto) | 512 |
| menor (art. 119, "Revogam-se as disposições em contrário.") | 10 |

**Nenhum artigo do CDC passa de 800 tokens.** A tabela mede só o texto dos Dispositivos; o Trecho de verdade leva também o cabeçalho e os rótulos ("I -", "§ 1º"), e é ele que entra na conta. Com isso o art. 51 vai a 773 tokens, perto do limite, e a mediana dos Trechos do CDC fica em 165.

No resto do Acervo da fase 1 o ramo das janelas já roda: na primeira Indexação, os arts. 5º, 52 e 55-J da LGPD e o art. 23 da Lei do Inquilinato viraram de 3 a 5 janelas cada. Ele importa de verdade com a CF na fase 2 (o art. 5º tem cerca de 13,5 mil caracteres).

## 5. Comparar estratégias (#70)

Não dá para saber olhando se o v1 ficou bom: é para isso que existe o Conjunto de avaliação. O v1 tomou duas decisões que custam código: **respeitar os Dispositivos** (um Trecho por artigo, janelas que nunca cortam um inciso, caput repetido) e **pôr o cabeçalho de contexto**. A #70 mede quanto cada uma vale, tirando uma de cada vez.

### 5.1 As três estratégias

| Estratégia | Nome na Indexação | O que muda em relação ao v1 |
| --- | --- | --- |
| v1 | `v1` | nada: a de produção (seção 2) |
| v1 sem cabeçalho | `v1-sem-cabecalho` | tira o cabeçalho de contexto; o resto igual |
| ingênuo | `ingenuo` | ignora os Dispositivos: corta o texto corrido da Norma em janelas fixas de tokens, sem cabeçalho |

O ingênuo também não tem cabeçalho. Assim, cada par mede uma coisa só:

- **v1 contra v1 sem cabeçalho:** quanto vale o cabeçalho.
- **v1 sem cabeçalho contra ingênuo:** quanto vale respeitar os Dispositivos, sem o cabeçalho no meio.
- **v1 contra ingênuo:** as duas decisões juntas, que é a pergunta de entrevista "por que não cortar em pedaços de tamanho fixo?".

### 5.2 v1 sem cabeçalho

O mesmo `dividir_em_trechos`, sem a primeira linha. O Trecho do art. 487 da CLT no v1 começa assim:

```text
Decreto-Lei nº 5.452, de 01 de maio de 1943 (CLT) › TÍTULO IV - DO CONTRATO INDIVIDUAL DO TRABALHO › CAPÍTULO VI - DO AVISO PRÉVIO › Art. 487.
Não havendo prazo estipulado, a parte que, sem justo motivo, quiser rescindir o contrato, deverá avisar a outra [...]
```

Sem cabeçalho, começa direto em "Não havendo prazo estipulado". Some tudo o que a primeira linha trazia: o nome da Norma, o apelido, a hierarquia e o rótulo do artigo. As palavras "aviso prévio" só estavam no cabeçalho.

Os limites continuam contando o texto que o modelo lê. Sem o cabeçalho, sobra espaço: um artigo que passava de 800 tokens por causa do cabeçalho pode caber inteiro, e uma janela pode levar uma unidade a mais. Por isso o número de Trechos pode mudar um pouco, e a comparação o registra.

### 5.3 Ingênuo: janelas fixas de tokens

É o que um tutorial de RAG faz com um PDF: junta o texto e corta a cada N tokens, com uma sobreposição entre uma janela e a seguinte para não perder o que cai na emenda.

1. **O texto corrido da Norma.** Os artigos vigentes, na ordem, com os mesmos Dispositivos vigentes que o v1 usa, um Dispositivo por linha, como a lei se lê: "Art. 49. O consumidor pode desistir [...]", "Parágrafo único. Se o consumidor exercitar [...]", "Art. 50. [...]". O rótulo do artigo vai no começo da primeira linha dele. Sem títulos e capítulos, porque eles são a hierarquia do cabeçalho.
2. **Janelas de 200 tokens com 50 de sobreposição.** A primeira janela vai do token 1 ao 200, a segunda do 151 ao 350, e assim por diante: um passo de 150. A última termina no fim da Norma e pode ser menor.
3. **Por Norma.** Uma janela nunca junta duas Normas: cada Trecho pertence a uma Norma, e a Citação aponta a Norma.
4. **Tokens do modelo de embedding**, como no v1: o tokenizer do EmbeddingGemma diz onde cada token começa e termina no texto, e a janela é o texto entre o começo do primeiro token e o fim do último. Ela pode começar ou terminar no meio de uma palavra ("desist|ir"): é o comportamento de um corte por tokens, e faz parte do que se mede.

**Por que 200 e 50.** Um Trecho do v1 tem, em média, 192 tokens na Indexação 4 (cabeçalho incluído). Com janelas do mesmo tamanho, a comparação não mistura duas coisas: onde cortar e quanto texto cada Trecho leva. Uma janela de 800 tokens, por exemplo, diluiria o sentido (seção 1) e perderia por isso, e não por ignorar os Dispositivos. A sobreposição de um quarto fica perto do exemplo clássico de 1.000 caracteres com 200. O texto corrido das 19 Normas tem uns 575 mil tokens, o que dá cerca de 3.800 janelas, contra uns 4.740 Trechos do v1.

**Quais Dispositivos a janela cobre.** Todo Dispositivo de que a janela tem pelo menos um token, mesmo que só um pedaço. Exemplo ilustrativo: uma janela que começa no meio do caput do art. 48 do CDC, pega o art. 49 inteiro e termina no rótulo "Art. 50." e no começo do caput dele cobre `art48_cpt`, `art49_cpt`, `art49_par1u` e `art50_cpt`. Por quê:

- A Citação só pode apontar o que o LLM viu (seção 2, item 5). Um Dispositivo pela metade foi visto, em parte; deixá-lo de fora faria uma Citação legítima virar inválida.
- É o lado generoso. Um critério mais duro ("pelo menos metade do Dispositivo") exigiria um número arbitrário e esconderia que a janela, de fato, mostrou aquele texto.

O rótulo do artigo não é um Dispositivo que a janela cubra (o `indexar` rejeita o artigo como Dispositivo coberto): ele faz parte da primeira linha do artigo. Uma janela que só pega "Art. 50." no fim não cobre o art. 50.

**O artigo da janela (`trecho.artigo_id`).** A coluna é obrigatória e aponta um artigo só. No ingênuo, é **o artigo de que a janela mostra mais texto**; no empate, o primeiro. No exemplo acima, o art. 49. Ele serve para o cartão e o prompt, que mostram o rótulo e a hierarquia de um artigo. As métricas não dependem dele (seção 5.4).

O ingênuo é uma linha de base, não um candidato à produção: o cartão de Citação e o prompt supõem um artigo por Trecho, e o `indexar` se recusa a ativá-lo.

### 5.4 O artigo esperado numa janela de vários artigos

O recall@5 e o MRR perguntam se o Trecho é de um artigo esperado (`avaliacao.md`, seção 3). Até a #70, isso era o artigo do Trecho. No v1, todo Trecho tem um artigo só, e a pergunta tem uma resposta só. Numa janela do ingênuo, não: a do exemplo mostra o art. 49 inteiro, mas o artigo dela também poderia ser o 48.

A regra passa a ser: **o Trecho é de um artigo esperado se o artigo dele, ou o artigo de algum Dispositivo que ele cobre, for esperado.** No v1, nada muda, porque todos os Dispositivos de um Trecho são do artigo dele: os resultados antigos dão os mesmos números. No ingênuo, a janela do exemplo acerta uma Pergunta que espera o art. 48, o 49 ou o 50.

Essa regra também é generosa com o ingênuo: uma janela que só toca o fim do art. 48 conta como Trecho do art. 48, e cinco janelas cobrem mais artigos que cinco Trechos do v1. Se o ingênuo perder mesmo assim, a conclusão é segura. Se ele ganhar, é preciso olhar a regra dura também: o ADR mostra o recall@5 do ingênuo contando só o artigo da janela.

### 5.5 O que se espera de cada uma

Na linha de base (Indexação 4, 34 respondíveis), o v1 põe o artigo esperado nos 5 primeiros em 30 Perguntas.

- **v1 sem cabeçalho: uma perda pequena, talvez nenhuma.** O cabeçalho ajuda quando a palavra da Pergunta está só nele: "aviso" no art. 487 da CLT ("CAPÍTULO VI - DO AVISO PRÉVIO"), "Maria da Penha" ou "Código de Trânsito" em Perguntas que citam a lei pelo nome. Mas a #46 já mostrou que tirar o cabeçalho quase não mexeu na posição do art. 4º da Lei do Inquilinato, e o cabeçalho também tem um custo: os 2.000 artigos do Código Civil começam com o mesmo nome, e o nome pesa mais num artigo curto do que no longo. Espera-se o mesmo recall@5, com algumas Perguntas trocando de lugar para os dois lados, e um MRR um pouco menor.
- **Ingênuo: perde, principalmente no MRR.** Uma janela que junta o fim de um artigo com o começo de outro vira um vetor "no meio" dos dois assuntos (seção 1). Um inciso cortado longe do caput perde o "é vedado" que lhe dá sentido. Nos artigos curtos, que são a maioria, a janela de 200 tokens leva dois ou três artigos, e o artigo certo divide o vetor com os vizinhos. Com a regra generosa da seção 5.4, o recall@5 pode cair pouco; o MRR deve cair mais, porque o artigo certo chega, mas atrás. Contra o v1 sem cabeçalho, a diferença mede só o corte.

### 5.6 Como a comparação é feita

Como na comparação de modelos (`modelos-de-embedding.md`, seção 6), muda só o chunking:

- **O mesmo modelo:** o EmbeddingGemma 300M int8 (ADR 0006), com os limites contados no tokenizer dele.
- **O mesmo Acervo: as 19 Normas.** A Lei 12.506/2011 (#91) entrou no Acervo depois da Indexação 4, e o Conjunto da fase 2 espera `aviso-previo:art1` numa Pergunta. A #70 carrega só essa Norma no banco de dev (as outras 18 e os Trechos das Indexações 1 a 9 ficam como estão) e cria **três Indexações novas, sem ativar**: o v1, o v1 sem cabeçalho e o ingênuo. O v1 entra de novo porque a Indexação 4 não tem a Lei 12.506. A Indexação ativa continua a 4: a Indexação final, ativa, é da #74.
- **O mesmo Conjunto:** `conjunto-fase-2.yaml`, 43 Perguntas, 35 respondíveis, com `avaliar --indexacao N --so-recuperacao` e sem o corte de similaridade (`CORTE_DISTANCIA=2`), como na #69.
- **A tabela do `comparar`,** com o v1 na primeira coluna: cada estratégia contra ele, Pergunta por Pergunta, com o teste de sinal (`modelos-de-embedding.md`, seção 7). Uma segunda tabela põe o v1 sem cabeçalho na primeira coluna, para o par v1 sem cabeçalho contra ingênuo.
- **O número de Trechos e o tamanho médio** de cada Indexação, porque a quantidade de texto por Trecho também muda a busca.

Com 35 respondíveis, uma estratégia só é melhor ou pior com segurança se ganhar (ou perder) pelo menos 6 Perguntas a 0, ou algo equivalente. Quando a diferença não é significativa, fica o v1: ele é o que já está em produção, e o cabeçalho é o que a Citação mostra.

## 6. Casos de borda

No v1 (o que observar ao implementar):

- Artigo só com caput.
- Artigo que cabe inteiro (o caso de quase todo o CDC).
- Artigo longo: toda janela começa pelo caput? Algum Dispositivo ficou de fora, ou em duas janelas?
- Um inciso com alíneas que, sozinho, já passa de `tamanho_janela`.
- O cabeçalho entra na conta de tokens? Sem cabeçalho, a conta é só do texto, e o mesmo artigo pode deixar de virar janelas.

No ingênuo:

- **Norma menor que uma janela** (a Lei 12.506, com uns 170 tokens): uma janela só, com a Norma inteira.
- **A última janela** termina no fim da Norma e é menor que 200. Ela nunca fica contida na anterior: começa um passo depois dela e vai até o fim.
- **Janela que começa ou termina no meio de um Dispositivo:** cobre o Dispositivo (seção 5.3).
- **Janela que começa no meio de uma palavra:** o texto começa onde o token começa ("ir do contrato [...]").
- **Janela que só pega a quebra de linha entre dois Dispositivos, ou só o rótulo de um artigo**, sem texto de nenhum Dispositivo: só acontece com janelas minúsculas; não vira Trecho, porque um Trecho sem Dispositivo é inválido.
- **Janela que termina no rótulo do artigo seguinte** (o fim do caput do art. 48 e depois "Art. 49."): não cobre o caput dele, porque o rótulo do artigo não é de nenhum Dispositivo. O rótulo de um parágrafo ou de um inciso ("Parágrafo único.", "IV -") é do próprio Dispositivo.
- **Artigo sem caput** (o primeiro Dispositivo vigente é um parágrafo): o rótulo do artigo vai no começo da linha do parágrafo.
- **Empate no artigo da janela:** o primeiro, na ordem da Norma.
- **Sobreposição maior ou igual ao tamanho:** o passo seria zero ou negativo, e a janela nunca andaria. É erro.

## 7. O que a medição mostrou

Os números completos e a decisão estão no ADR 0008; a tabela do `comparar`, com a posição do artigo esperado em cada Pergunta, em `dados/avaliacao/resultados/2026-12-16_comparacao-estrategias-de-chunking.md`. As Indexações são a 10 (v1), a 11 (v1 sem cabeçalho) e a 13 (ingênuo), sem ativar.

| | v1 | v1 sem cabeçalho | ingênuo |
| --- | ---: | ---: | ---: |
| recall@5 | 0,89 | 0,86 | 0,89 |
| MRR | 0,84 | 0,81 | 0,69 |
| MRR contra o v1 | — | ganha 2, perde 4 (p = 0,688) | ganha 4, perde 11 (p = 0,118) |
| Artigos diferentes nos 5 primeiros Trechos (média) | 4,6 | 4,6 | 9,5 |
| Trechos | 4.739 | 4.683 | 3.834 |

Contra o que a seção 5.5 esperava:

- **O cabeçalho é maior do que parecia.** Ele tem, em média, 75 tokens: o nome oficial, o apelido e a hierarquia inteira ("LIVRO I - PARTE GERAL › TÍTULO II - DOS DIREITOS FUNDAMENTAIS › CAPÍTULO IV - DO DIREITO À EDUCAÇÃO › Art. 28."). Sem ele, o Trecho médio cai de 192 para 117 tokens, e o `indexar` vetoriza 40% menos texto (547 mil tokens contra 911 mil). São 56 Trechos a menos, de artigos que, sem o cabeçalho, cabem em menos janelas ou numa só.
- **v1 sem cabeçalho: como esperado.** Uma Pergunta saiu dos 5 primeiros e nenhuma entrou; no MRR, 2 sobem e 4 descem. Nada disso é significativo. A que saiu é `taxa-extra-para-aluno-autista`, do 1º para o 19º lugar: a Pergunta fala de "escola" e "matrícula", e o art. 28 do Estatuto da Pessoa com Deficiência só diz "educação" no cabeçalho ("CAPÍTULO IV - DO DIREITO À EDUCAÇÃO"). É o caso em que o cabeçalho foi pensado para ajudar.
- **Ingênuo: o recall@5 empatou, e o MRR caiu, como esperado.** O empate no recall@5 é a regra generosa da seção 5.4 trabalhando: cada janela leva, em média, 2,5 artigos, e os 5 primeiros Trechos cobrem 9,5 artigos, contra 4,6 no v1. O artigo certo chega, mas atrás: em 11 Perguntas ele desce, e em 4 sobe. Contando só o artigo da janela (a regra dura), o ingênuo cai para 0,77 de recall@5 e 0,60 de MRR, e a perda no MRR passa a ser significativa (sobe em 3, desce em 14, p = 0,013).
- **Onde o ingênuo ganhou, a regra generosa explica.** Em `fiador-do-primo`, a 1ª janela do ingênuo começa assim: " de fiança concedida em contrato de locação.", as últimas palavras do inciso VII do art. 3º da Lei do Bem de Família, e segue com o art. 4º inteiro. Pela regra generosa, ela é do art. 3º, e a Pergunta acerta em 1º lugar (no v1, em 4º). Mas a janela não tem o caput, que diz que essas são as exceções à impenhorabilidade ("salvo se movido:"): é o inciso sem o caput da seção 1. Pela regra dura, o art. 3º fica em 11º.
- **E onde o v1 perdeu, foi pela janela repetida.** Em `carencia-do-auxilio-doenca`, as 4 primeiras posições do v1 são janelas do art. 60 da Lei de Benefícios, todas começando pelo caput, que fala do auxílio-doença ("O auxílio-doença será devido ao segurado [...]"). O caput repetido, que mantém o sentido de cada janela, também faz as janelas do mesmo artigo ocuparem o topo juntas (`avaliacao.md`, seção 3). O ingênuo, sem caput repetido, pôs em 4º uma janela com os arts. 24 e 25, a definição de carência e a tabela dos prazos.
- **A #46 também não se resolve pelo chunking.** `retirar-a-queixa-do-soco` e `medida-protetiva-contra-ex-namorado` ficam fora dos 20 nas três estratégias.

## 8. Para conseguir explicar numa entrevista

- Por que Trechos grandes diluem e pequenos perdem o sentido?
- Por que repetir o caput em vez de usar sobreposição de N caracteres?
- Por que limites em tokens do modelo de embedding, e não em caracteres?
- Para que serve o cabeçalho de contexto?
- Por que o Trecho precisa saber quais Dispositivos cobre?
- Por que comparar três estratégias, e não só o v1 contra o ingênuo? O que cada par isola?
- Por que o ingênuo usa janelas do tamanho médio de um Trecho do v1?
- Uma janela corta um parágrafo ao meio: quais Dispositivos ela cobre, e por quê? Qual é o artigo dela?
- Por que a regra "o Trecho é do artigo esperado se cobre algum Dispositivo dele" não muda os números do v1?
- Se a regra é generosa com o ingênuo, por que isso deixa a conclusão mais segura, e não menos?
- Quando duas estratégias empatam, qual fica, e por quê?
- Por que o ingênuo empatou no recall@5 e perdeu no MRR? O que a regra dura mostra?
- O caput repetido ajuda e atrapalha: em que Pergunta do Conjunto cada coisa aconteceu?
