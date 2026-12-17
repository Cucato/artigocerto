# Índice HNSW: busca aproximada

Leitura para a issue #72. O código é `recall_contra_exata` e `medir_hnsw` em `api/src/artigocerto/avaliacao/hnsw.py`, o comando `medir-hnsw`, e `consulta_de_similares` e `comando_do_indice_hnsw` em `api/src/artigocerto/busca/consultas.py`. Leia antes `busca-exata.md` e o ADR 0004.

## 1. O problema que o HNSW resolve

A busca exata calcula a distância da Pergunta para **todos** os Trechos da Indexação (`busca-exata.md`). Na Indexação 4, a ativa em dez/2026, são 4.737 Trechos de 768 números cada: o PostgreSQL lê os 4.737 vetores, calcula 4.737 distâncias e guarda as 20 menores. Leva de 12 a 26 ms no banco de dev.

O custo cresce em linha reta. O dobro de Trechos, o dobro do tempo. Com milhões de Trechos, seriam segundos por Pergunta. Um **índice vetorial** evita olhar tudo: ele olha só uma parte dos Trechos, escolhida para estar perto da Pergunta.

O preço é que o resultado deixa de ser garantido. Por isso o índice se chama **aproximado** (*ANN*, *approximate nearest neighbors*), e a busca exata vira a referência que diz o quanto ele erra.

## 2. Como o HNSW encontra os vizinhos

HNSW quer dizer *Hierarchical Navigable Small World*. São duas ideias.

**Um grafo de vizinhos.** Cada Trecho é um nó, ligado aos Trechos mais parecidos com ele. O art. 49 do CDC (arrependimento) fica ligado ao art. 5º do Decreto do Comércio Eletrônico, que fala do mesmo direito. Para buscar, o HNSW começa num nó qualquer e anda de vizinho em vizinho, sempre para o que está mais perto da Pergunta. Para quando nenhum vizinho está mais perto que os que ele já tem.

**Camadas.** Andar só de vizinho em vizinho seria lento para atravessar o Acervo inteiro, da CLT ao Código Civil. Por isso o grafo tem camadas, como um mapa: a de cima tem poucos nós e ligações longas (as rodovias), e cada camada de baixo tem mais nós e ligações mais curtas (as avenidas, depois as ruas). A busca começa no topo, chega perto da região certa com poucos saltos e desce até a camada de baixo, que tem todos os Trechos. Cada Trecho sobe até uma camada sorteada na construção, e é por isso que dois índices construídos do mesmo jeito não são idênticos.

## 3. O que é aproximado, e por quê

O HNSW não olha todos os Trechos. Se o caminho pelo grafo não passa perto de um Trecho, ele não entra no resultado, mesmo que esteja entre os 20 mais próximos. Não há erro nem aviso: a busca devolve 20 Trechos, só que não exatamente os 20 certos.

Isso acontece quando a busca para cedo, numa região que parece boa, mas não é a melhor (um **mínimo local**). É mais provável quando a Pergunta não se parece com nenhum Trecho. No ArtigoCerto, isso é comum por dois motivos:

- **A Pergunta e o Trecho são escritos de jeitos diferentes.** O EmbeddingGemma usa prompts de tarefa diferentes para a Pergunta e para o Trecho (`embeddings-e-cosseno.md`, seção 4), e a Pergunta é linguagem de quem conta um caso. O vetor da Pergunta cai numa região do espaço onde não há Trecho nenhum, e o grafo foi construído ligando Trecho com Trecho.
- **Perguntas fora do assunto.** "Qual celular é melhor, iPhone ou Samsung?" fica longe de todos os Trechos, e as distâncias dos 20 primeiros são parecidas entre si. Com tudo parecido, o caminho pelo grafo não tem para onde puxar.

Um teste ajuda a separar os dois problemas. Usando cada Trecho da Indexação 4 como consulta, o HNSW acha o próprio Trecho em primeiro lugar em 4.726 das 4.737 consultas (`ef_search` 40, experimento de 16/12/2026). O grafo está bem ligado. A dificuldade está nas Perguntas, que não se parecem com os Trechos.

## 4. Os três números: `m`, `ef_construction` e `ef_search`

| Parâmetro | O que é | Padrão do pgvector | Muda o quê |
| --- | --- | ---: | --- |
| `m` | Quantos vizinhos cada nó guarda | 16 | Mais vizinhos: grafo mais ligado, recall maior, construção mais lenta |
| `ef_construction` | Quantos candidatos a construção examina para escolher os vizinhos de cada Trecho | 64 | Mais candidatos: vizinhos mais bem escolhidos, construção mais lenta |
| `ef_search` | Quantos candidatos a consulta mantém enquanto anda pelo grafo | 40 | Mais candidatos: recall maior, consulta mais lenta |

Os dois primeiros são do **índice**: mudar exige reconstruí-lo. O `ef_search` é da **consulta**: muda a cada transação, com `SET LOCAL hnsw.ef_search = 100`, sem tocar no índice. Por isso a medição varia o `ef_search` com o índice parado, e repete a medição para cada par de `m` e `ef_construction`.

**O HNSW nunca devolve mais Trechos que o `ef_search`.** A lista de candidatos é o resultado: com `ef_search` 10 e `LIMIT 20`, a busca devolve 10 Trechos. A API pede 20, então o `ef_search` precisa ser pelo menos 20. O pgvector 0.8 tem a varredura iterativa (`hnsw.iterative_scan`), que continua buscando depois do `ef_search`, mas ela vem desligada e não é usada aqui.

## 5. Por que o índice é parcial e tem cast (ADR 0004)

A coluna `trecho.embedding` é `vector` **sem dimensão**, porque Indexações de modelos diferentes convivem na tabela: no banco de dev, a Indexação 4 tem 768 dimensões (EmbeddingGemma) e a 5 tem 384 (multilingual-e5-small, #69). O HNSW exige uma dimensão fixa. A saída é indexar uma **expressão** com cast, só para as linhas de uma Indexação (**índice parcial**):

```sql
CREATE INDEX trecho_hnsw_indexacao_4 ON trecho
USING hnsw ((embedding::vector(768)) vector_cosine_ops)
WITH (m = 16, ef_construction = 64)
WHERE indexacao_id = 4;
```

- **`vector_cosine_ops`:** o índice ordena pela distância de cosseno, o operador `<=>` da consulta. Um índice com `vector_l2_ops` não serviria para `<=>`.
- **O cast:** `embedding::vector(768)` fixa a dimensão. As linhas da Indexação 5 nunca passam por ele, porque o `WHERE` do índice as deixa de fora antes.
- **Parcial, e não um índice para todas as Indexações:** além da dimensão, há o **filtro depois do índice**. Se o índice tivesse os Trechos de todas as Indexações, ele devolveria os 40 candidatos mais próximos de qualquer Indexação, e o `WHERE indexacao_id = 4` jogaria fora os das outras depois. No banco de dev, a Indexação 6 foi feita com o mesmo modelo e o mesmo chunking da 4 (#69): cada Trecho da 4 tem um gêmeo na 6, à distância 0. Dos 40 candidatos, uns 20 seriam da 6, e a busca poderia devolver menos de 20 Trechos. O índice parcial só tem os Trechos da Indexação 4: não há nada para jogar fora.

**Um por Indexação.** Se o índice entrar em produção, cada Indexação ganha o seu, criado pelo `indexar` depois de inserir os Trechos e na mesma transação: construir o grafo com os Trechos já na tabela é mais rápido que inseri-los um a um num índice pronto, e a Indexação nunca aparece sem o seu índice. Um índice só para a Indexação ativa obrigaria a criar e apagar índices a cada troca, e a comparação de modelos (#69) mediria as outras Indexações por outro caminho que o da API.

### 5.1 A consulta precisa escrever a mesma expressão

O PostgreSQL só usa um índice de expressão quando a consulta escreve **a mesma expressão**, e só usa um índice parcial quando consegue **provar** que o filtro da consulta é o do índice. Por isso a consulta da API já tem, desde a fase 1, o cast e o filtro:

```sql
SELECT id, embedding::vector(768) <=> %(pergunta)s AS distancia
FROM trecho
WHERE indexacao_id = 4
ORDER BY distancia
LIMIT %(limite)s
```

O id da Indexação entra como **literal**, e não como parâmetro. Uma consulta repetida na mesma conexão vira consulta preparada, e o PostgreSQL pode planejá-la uma vez só, sem olhar os valores (o **plano genérico**). No plano genérico, `indexacao_id = $3` não prova que a linha é da Indexação 4, e o índice parcial fica de fora, em silêncio. Com o literal, a prova vale para qualquer plano. A dimensão já era literal pelo outro motivo: o modificador de tipo `vector(768)` não aceita parâmetro.

## 6. recall@20 contra a busca exata

O recall@5 da avaliação (`avaliacao.md`, seção 3) compara a busca com o **gabarito**: o artigo esperado apareceu? O recall do HNSW compara a busca aproximada com a **busca exata**: dos 20 Trechos que a exata devolve, quantos o HNSW também devolveu?

```text
recall@20 = Trechos da exata que o HNSW também devolveu / Trechos da exata
```

O HNSW não precisa acertar o artigo: precisa devolver o mesmo que a exata. Se a exata erra, o HNSW pode errar igual e ter recall 1. Assim, o recall do HNSW mede só o que o índice muda, separado da qualidade do modelo e do chunking.

A medição calcula o recall por Pergunta e mostra a média, o mínimo e quantas Perguntas tiveram os 20. A média sozinha esconde o pior caso: um recall médio de 0,95 pode ser uma Pergunta que perdeu os 20 Trechos e várias que não perderam nada. Para a pessoa que fez aquela Pergunta, a busca falhou inteira.

### 6.1 Casos de borda do recall

- **Empate na fronteira.** Se o 20º e o 21º Trecho estão à mesma distância da Pergunta, a exata escolhe um deles, e o HNSW pode escolher o outro. Os dois estão certos. Um Trecho do HNSW que empata (até 0,000001) com o último da exata conta como achado, mas só no lugar de um Trecho empatado que o HNSW deixou de fora. Se o HNSW perdeu um Trecho mais próximo, a 0,45, e trouxe um a mais empatado na fronteira, a 0,50, o empate não cobre a perda.
- **Indexação com menos de 20 Trechos.** O denominador é o que a exata devolveu. Com 4 Trechos, o recall é sobre 4.
- **HNSW devolve menos Trechos.** Os que faltam contam como perdidos. Acontece com `ef_search` abaixo do limite, e a medição recusa esse caso antes de começar.
- **Busca exata sem nenhum Trecho.** Não há o que medir: o recall fica vazio, nunca 0 nem 1.

## 7. Latência: comparar de forma justa

A latência que interessa é a da consulta de similaridade, não a da busca inteira. A "busca" do `avaliar` inclui o embedding da Pergunta, que leva uns 100 ms e não muda com o índice. Medir os dois juntos esconderia a diferença.

Para a comparação ser justa:

- **A mesma consulta.** A busca exata e o HNSW rodam a mesma `buscar_similares` da API. Só muda o que o PostgreSQL pode usar (seção 8).
- **Só a consulta no cronômetro.** Cada variante prepara o terreno com `SET LOCAL` num savepoint, e o cronômetro só pega a chamada a `buscar_similares`. O HNSW leva menos de 1 ms: quatro idas e voltas ao banco a mais, de uns 0,3 ms cada, dobrariam o número dele.
- **Sem consulta preparada.** O psycopg prepara uma consulta repetida na mesma conexão, e o PostgreSQL pode guardar um plano genérico. Um plano guardado não muda quando um `SET LOCAL` muda: a variante do HNSW poderia rodar o plano da exata. A medição desliga a preparação na sua conexão.
- **Variantes intercaladas.** Em cada rodada, a medição passa por todas as variantes, Pergunta por Pergunta. Se outro programa ocupar a CPU no meio, todas as variantes pagam igual. Medir todas as rodadas da exata e depois todas as do HNSW colocaria a interferência numa só.
- **Cache quente.** A passada do recall roda antes e traz o índice e a tabela para a memória.
- **Condições registradas.** CPUs, sistema, versões do PostgreSQL e do pgvector, e o que mais estava rodando. Latência medida com outro container indexando não se compara com latência medida com a máquina parada.

O p50 e o p95 seguem a regra da avaliação (`avaliacao.md`, seção 7): posição mais próxima, sempre uma latência que aconteceu.

## 8. O planejador também escolhe

Criar o índice não obriga o PostgreSQL a usá-lo. O planejador estima o custo de cada caminho e fica com o mais barato. Na Indexação 4, com `ef_search` 40 (experimento de 16/12/2026):

```text
Limit  (cost=835.92..835.97 rows=20)
  ->  Sort
        Sort Method: top-N heapsort
        ->  Index Scan using trecho_por_indexacao on trecho
              Index Cond: (indexacao_id = 4)
```

O HNSW custaria 1.017 nessa conta, e a busca exata, 836. O planejador escolhe a exata, que de fato leva de 12 a 26 ms, enquanto o HNSW forçado leva menos de 1 ms. A estimativa erra porque conta pouco para cada distância de 768 números. Com `ef_search` maior, o custo estimado do HNSW sobe, e o planejador o evita ainda mais.

Duas consequências:

- **Para medir o HNSW, é preciso forçá-lo.** A medição desliga a ordenação (`SET LOCAL enable_sort = off`): o único caminho que entrega os Trechos já ordenados é o índice. Para a referência, desliga os índices (`SET LOCAL enable_indexscan = off`), e o PostgreSQL volta à busca exata. O plano dela usa um `Bitmap Heap Scan` em `trecho_por_indexacao`, e não o `Index Scan` do plano acima, mas lê os mesmos Trechos e faz a mesma conta de distâncias. Uma terceira variante não força nada e mostra o que o planejador escolheria.
- **Com o índice em produção, a troca seria silenciosa.** Quando o Acervo crescer, a busca exata fica mais cara na conta do planejador, e um dia ele passa a usar o HNSW, sem nenhuma mudança no código. Se o recall com aquele `ef_search` for baixo, a qualidade cai sem aviso.

## 9. Construir o índice só para medir

A API não tem índice HNSW (ADR 0007). Para medir, o `medir-hnsw` constrói o índice dentro de uma transação, mede tudo nela e a desfaz no fim (`ROLLBACK`). O banco termina como estava:

- **Ninguém mais vê o índice.** Um índice criado numa transação aberta só existe para ela. O `avaliar` de outro terminal, rodando ao mesmo tempo, continua com a busca exata.
- **Escritas em `trecho` esperam.** O `CREATE INDEX` trava a tabela contra escritas até o fim da transação. Leituras seguem livres. Um `indexar` ou `carregar` de outro terminal fica esperando a medição terminar.
- **Se já existe um índice com o mesmo nome, a medição para.** Com dois índices HNSW para a mesma Indexação, o HNSW forçado poderia usar o outro, de outros parâmetros.

Na Indexação 4, a construção leva de 1 a 5 s, conforme `m` e `ef_construction`.

## 10. Casos de borda

- **`ef_search` abaixo de 20:** o HNSW devolveria menos Trechos que a API pede. A medição recusa antes de começar.
- **`ef_search` acima de 1.000:** o pgvector não aceita. A medição recusa antes de começar.
- **Modelo com mais de 2.000 dimensões:** o HNSW do tipo `vector` não indexa. Seria preciso `halfvec`, que vai até 4.000. Nenhum modelo da #69 passa de 1.024.
- **Pergunta fora do assunto:** é onde o HNSW mais perde (seção 3). Um recall médio bom pode esconder isso, e por isso a tabela por Pergunta existe.
- **Dois índices construídos com os mesmos parâmetros dão recalls diferentes,** porque a camada de cada Trecho é sorteada. Diferenças de 0,01 entre duas construções são ruído.
- **A Indexação pode mudar.** A escolha de modelo (#69) e de chunking (#70) ainda pode trocar a Indexação ativa. O número de Trechos e a forma dos vetores mudam, e a medição precisa ser refeita com a Indexação final (#74). É um comando: `medir-hnsw`.

## 11. Os números da Indexação 4

Medidos em 16/12/2026 com as 43 Perguntas do Conjunto da fase 2 (tabela completa no ADR 0007):

- **Busca exata:** 13 ms no p50 e de 15 a 17 ms no p95.
- **HNSW com os padrões** (`m` 16, `ef_construction` 64, `ef_search` 40): 1,9 ms no p50, mas recall@20 médio de 0,903. `viagem-sozinho-aos-14`, uma Pergunta respondível sobre o ECA, perde 15 dos 20 Trechos.
- **HNSW com os mesmos 20 Trechos em todas as Perguntas:** `ef_construction` 200 e `ef_search` 400, ou `m` 32 e `ef_search` 200. Leva de 4 a 6 ms.
- **O planejador**, com o índice criado e nada forçado, escolhe a busca exata nas três construções.

O ganho do HNSW é de 9 a 15 ms numa Pergunta que gasta uns 100 ms só para virar vetor e uns 15 s no LLM. Por isso a busca exata ficou (ADR 0007).

## 12. O que observar

- O plano do HNSW forçado mostra `Index Scan using trecho_hnsw_indexacao_N` e `Order By`, sem `Sort`.
- O plano da exata mostra `Sort` com `top-N heapsort` e nenhum índice HNSW.
- No plano genérico, só o filtro literal usa o índice parcial (teste em `test_busca_exata.py`).
- Depois da medição, o índice não existe no banco.
- O recall mínimo, e não só o médio.

## 13. Para conseguir explicar numa entrevista

- O que é busca aproximada, o que se ganha e o que se perde em relação à exata?
- Como o HNSW anda pelo grafo, e para que servem as camadas?
- Por que o HNSW perde mais em Perguntas fora do assunto, e por que Pergunta e Trecho caem em regiões diferentes do espaço?
- O que são `m`, `ef_construction` e `ef_search`, e qual deles muda sem reconstruir o índice?
- Por que o `ef_search` não pode ficar abaixo do número de Trechos pedidos?
- Por que o índice é parcial e tem cast, e o que é o problema do filtro depois do índice?
- Por que o id da Indexação vai como literal, e não como parâmetro, e o que é um plano genérico?
- Por que medir o recall contra a busca exata, e não contra o gabarito?
- Por que olhar o recall mínimo e a tabela por Pergunta, e não só a média?
- Por que o planejador escolhe a busca exata mesmo com o índice, e por que isso é um risco se o índice estiver em produção?
- Como medir a latência de duas variantes de forma justa num computador que está fazendo outras coisas?
