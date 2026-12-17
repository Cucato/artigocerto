# Busca exata e EXPLAIN ANALYZE

Leitura para a issue #6. O código que você vai escrever é `buscar_similares` em `api/src/artigocerto/busca/consultas.py`: dado o vetor da Pergunta, devolve os 20 Trechos mais próximos da Indexação ativa. Leia antes `embeddings-e-cosseno.md`.

## 1. Busca exata

**Busca exata** (ou *k-NN exato*) calcula a distância da Pergunta para **todos** os Trechos e devolve os k menores. O resultado é perfeito, por definição. O custo cresce em linha reta com o número de Trechos.

Para o tamanho do ArtigoCerto, isso basta: o CDC gera da ordem de 120 Trechos; o Acervo completo da fase 2, algumas dezenas de milhares. Calcular dezenas de milhares de produtos escalares de 768 números leva dezenas de milissegundos, nada perto dos segundos do LLM.

O índice **HNSW** (busca *aproximada*) entra na fase 2, como experimento medido contra a busca exata. Por isso a fase 1 começa sem índice: a busca exata é a **linha de base** e a referência de "resultado certo".

**Depois da medição (#72):** a busca exata ficou. O Acervo da fase 2 tem 4.737 Trechos na Indexação 4, e não dezenas de milhares, e a busca exata leva dezenas de milissegundos. O HNSW, para devolver os mesmos 20 Trechos, precisa de parâmetros que comem boa parte do ganho. Os números estão no ADR 0007, e o HNSW, em `hnsw.md`. Com várias Indexações no banco, o plano da busca exata usa o índice comum `trecho_por_indexacao` para achar os Trechos da Indexação, em vez do `Seq Scan` da seção 3. Continua sendo busca exata: a distância é calculada para todos eles.

## 2. Peças do pgvector que você vai usar

- A coluna `trecho.embedding` é do tipo `vector` **sem dimensão fixa** (ADR 0004), porque Indexações de modelos diferentes convivem na mesma tabela.
- Comparar vetores exige a mesma dimensão. A dimensão da Indexação ativa está em `indexacao.dimensao` (`IndexacaoAtiva.dimensao`). O cast `::vector(N)` fixa a dimensão.
- O índice HNSW da fase 2 vai ser um índice **parcial sobre uma expressão**, por Indexação. O PostgreSQL só usa um índice de expressão quando a consulta escreve **a mesma expressão**. Se a sua consulta já usar o cast e o filtro por Indexação agora, a fase 2 só cria o índice; se não, o PostgreSQL ignora o índice em silêncio.
- O operador de distância de cosseno é `<=>` (tabela em `embeddings-e-cosseno.md`).
- A conexão já tem o adaptador do pgvector registrado: o vetor numpy da Pergunta pode ir direto como parâmetro da consulta. Nunca monte o SQL concatenando o vetor como texto.

## 3. EXPLAIN ANALYZE

`EXPLAIN` mostra o **plano** que o PostgreSQL escolheu para uma consulta; `EXPLAIN ANALYZE` executa a consulta de verdade e mostra, para cada passo, quantas linhas passaram e quanto tempo levou. Um exemplo no próprio banco do ArtigoCerto:

```sql
EXPLAIN ANALYZE
SELECT id_local FROM dispositivo WHERE situacao = 'vigente' ORDER BY ordem LIMIT 5;
```

Saída real (03/12/2026, CDC carregado):

```text
Limit  (cost=71.65..71.66 rows=5 width=15) (actual time=0.481..0.483 rows=5 loops=1)
  ->  Sort  (cost=71.65..73.02 rows=547 width=15) (actual time=0.481..0.481 rows=5 loops=1)
        Sort Key: ordem
        Sort Method: top-N heapsort  Memory: 25kB
        ->  Seq Scan on dispositivo  (cost=0.00..62.56 rows=547 width=15) (actual time=0.011..0.412 rows=547 loops=1)
              Filter: (situacao = 'vigente'::text)
              Rows Removed by Filter: 58
Planning Time: 0.790 ms
Execution Time: 0.516 ms
```

Como ler, de baixo para cima (os passos mais indentados rodam primeiro):

- **Seq Scan**: leu a tabela inteira, linha a linha. Na busca exata é exatamente isso que você deve ver: sem índice, todo Trecho é visitado.
- **Filter / Rows Removed by Filter**: o `WHERE` aplicado durante a leitura.
- **Sort … top-N heapsort**: para um `ORDER BY … LIMIT k`, o PostgreSQL não ordena tudo; mantém só os k melhores. É o mesmo que acontece ao ordenar por distância com `LIMIT 20`.
- **actual time / rows**: o que de fato aconteceu. `cost` e o `rows` estimado são a previsão do planejador; quando a previsão erra muito, o plano pode ser ruim.

Na fase 2, depois de criar o HNSW, o mesmo `EXPLAIN ANALYZE` da sua consulta deve trocar o `Seq Scan` por um `Index Scan` usando o índice. Um teste com `EXPLAIN` vai garantir isso (issue da fase 2), e é por isso que a expressão da consulta importa desde já.

## 4. O que observar enquanto implementa

- Só Trechos da Indexação pedida. Com duas Indexações no banco, a consulta não pode misturar.
- Ordem: do mais próximo ao mais distante; a distância devolvida é a de cosseno (0 = idêntico).
- `limite` respeitado; com menos Trechos que o limite, devolve os que houver.
- Rode o `EXPLAIN ANALYZE` da sua consulta e confira o `Seq Scan` e o top-N.

## 5. Para conseguir explicar numa entrevista

- O que é busca exata, quanto ela custa, e quando ela deixa de bastar?
- Por que começar sem índice?
- Por que o cast para `vector(N)` e o filtro por Indexação, e o que isso tem a ver com o índice da fase 2?
- Como ler um `EXPLAIN ANALYZE`, e o que muda entre `Seq Scan` e `Index Scan`?
- Por que o vetor vai como parâmetro, e não concatenado no SQL?
