# Busca léxica com BM25: diagnóstico exploratório (#107)

Calculado em 21/12/2026, **depois** da medição da léxica e da híbrida com o `ts_rank` e fora da regra de decisão (`docs/conceitos/busca-lexica-e-rrf.md`, seção 8.1). A pergunta era uma só: a léxica perdeu por falta de IDF, que o `ts_rank` não tem (seção 4), ou por falta de palavras em comum?

Na Indexação 14, a mesma consulta (o OU dos lexemas da Pergunta) ordenada por uma BM25 calculada à mão em SQL (k1 = 1,2, b = 0,75; IDF `ln(1 + (N − n + 0,5) / (n + 0,5))`, com N = 4.739 Trechos; tamanho do Trecho em lexemas). A híbrida funde a lista vetorial gravada em `2026-12-21_..._recuperacao/resultados.json` com a da BM25 pelo `fundir_por_rrf` (k = 60), sem o corte de similaridade nos Trechos que vêm só da BM25. O script ficou fora do repositório, como os cálculos de "só o artigo da janela" do ADR 0008.

As 42 respondíveis do Conjunto da fase 2 e da fumaça:

| | recall@5 | MRR | MRR contra a vetorial |
| --- | ---: | ---: | --- |
| vetorial | 0,86 | 0,81 | — |
| léxica, `ts_rank` (a medida) | 0,19 | 0,15 | ganha 0, perde 35 |
| léxica, BM25 | 0,26 | 0,19 | ganha 0, perde 34 |
| híbrida, `ts_rank` (a medida) | 0,74 | 0,56 | ganha 1, perde 21 |
| híbrida, BM25 | 0,74 | 0,52 | ganha 0, perde 24 |

A BM25 põe o artigo esperado nos 20 primeiros em 16 das 42 Perguntas, contra 11 do `ts_rank`, e em todas as 16 a vetorial já o põe em 1º ou 2º. A IDF melhora um pouco a léxica sozinha, mas ela não acha nada que a vetorial não ache, e a híbrida fica pior que com o `ts_rank`: a falta é de palavras em comum, não de ordem.

Posição do artigo esperado (— quando fora dos 20):

| Pergunta | Vetorial | BM25 | Híbrida com BM25 |
| --- | ---: | ---: | ---: |
| `geladeira-com-defeito-e-o-fabricante` | 1 | — | 3 |
| `tenis-que-nao-serviu-na-loja` | 1 | — | 2 |
| `transferido-de-cidade-no-aluguel` | 1 | — | 3 |
| `seis-meses-de-deposito` | 1 | — | 3 |
| `senhorio-vai-vender-o-ape` | 2 | — | 9 |
| `cpf-na-farmacia-para-propaganda` | 18 | — | — |
| `apagar-meus-dados-da-empresa` | 1 | — | 2 |
| `site-sem-cnpj-nem-endereco` | 1 | — | 4 |
| `galhos-da-arvore-do-vizinho` | 1 | 1 | 1 |
| `divida-do-cartao-do-pai-falecido` | 1 | — | 4 |
| `pedi-as-contas-e-o-aviso` | 1 | 1 | 1 |
| `vender-as-ferias-inteiras` | 1 | — | 8 |
| `aviso-previo-com-tres-anos-de-empresa` | 1 | 1 | 1 |
| `duas-cervejas-e-a-blitz` | 1 | — | 1 |
| `pontos-na-carteira` | 2 | 17 | 2 |
| `onibus-de-graca-aos-62` | 1 | — | 1 |
| `plano-de-saude-aos-70` | 1 | 5 | 1 |
| `bico-noturno-aos-15` | 1 | 3 | 1 |
| `viagem-sozinho-aos-14` | 1 | 12 | 3 |
| `taxa-extra-para-aluno-autista` | 1 | 1 | 1 |
| `retirar-a-queixa-do-soco` | — | — | — |
| `medida-protetiva-contra-ex-namorado` | — | — | — |
| `carencia-no-pronto-socorro` | 1 | 6 | 2 |
| `diabetes-antes-do-plano` | 1 | — | 7 |
| `carencia-do-auxilio-doenca` | 13 | — | — |
| `pensao-pela-esposa` | 1 | 3 | 1 |
| `fgts-na-justa-causa` | 1 | 13 | 1 |
| `fgts-na-entrada-do-apartamento` | 1 | — | 3 |
| `espera-para-cancelar-a-internet` | 1 | 1 | 1 |
| `retencao-antes-de-cancelar` | 1 | 15 | 1 |
| `advogado-no-pequenas-causas` | 1 | 3 | 1 |
| `foto-intima-sem-ordem-de-juiz` | 1 | — | 2 |
| `streaming-mais-lento` | 1 | 2 | 1 |
| `casa-unica-e-divida-no-banco` | 1 | — | 2 |
| `fiador-do-primo` | 4 | — | 8 |
| `liquidificador-pelo-aplicativo` (fumaça) | 1 | — | 3 |
| `celular-parado-na-assistencia` (fumaça) | 4 | — | 8 |
| `loja-online-sem-identificacao` (fumaça) | 1 | — | 3 |
| `sair-do-aluguel-antes` (fumaça) | 16 | — | — |
| `fiador-e-deposito-juntos` (fumaça) | 7 | — | 11 |
| `loja-invadida-por-hackers` (fumaça) | 1 | — | 3 |
| `aviso-previo-na-demissao` (fumaça) | 1 | 1 | 1 |

A consulta da BM25, sobre tabelas temporárias com o `tsvector` de cada Trecho (`tv`), um lexema por linha com a frequência (`tl`), o tamanho de cada Trecho (`tam`) e quantos Trechos têm cada lexema (`df`):

```sql
CREATE TEMP TABLE tv AS
SELECT t.id, n.slug || ':' || a.id_local AS artigo, to_tsvector('portuguese', t.texto) AS v
FROM trecho t JOIN dispositivo a ON a.id = t.artigo_id JOIN norma n ON n.id = a.norma_id
WHERE t.indexacao_id = 14;
CREATE TEMP TABLE tl AS
SELECT tv.id, u.lexeme, cardinality(u.positions) AS tf FROM tv, unnest(tv.v) u;
CREATE TEMP TABLE tam AS SELECT id, sum(tf) AS len FROM tl GROUP BY id;
CREATE TEMP TABLE df AS SELECT lexeme, count(*) AS n FROM tl GROUP BY lexeme;

WITH q AS (
  SELECT unnest(tsvector_to_array(to_tsvector('portuguese', :pergunta))) AS lexeme
), media AS (SELECT avg(len) AS m, count(*) AS total FROM tam)
SELECT tl.id,
  sum(ln(1 + (media.total - df.n + 0.5) / (df.n + 0.5))
      * tl.tf * (1.2 + 1) / (tl.tf + 1.2 * (1 - 0.75 + 0.75 * tam.len / media.m))) AS s
FROM q JOIN tl ON tl.lexeme = q.lexeme JOIN df ON df.lexeme = q.lexeme
JOIN tam ON tam.id = tl.id CROSS JOIN media
GROUP BY tl.id ORDER BY s DESC, tl.id LIMIT 20
```
