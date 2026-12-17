# O chunking v1 continua, com o cabeçalho de contexto

Na #70 medimos o chunking v1 contra duas estratégias que tiram, cada uma, uma decisão dele: o **v1 sem cabeçalho** e o **ingênuo**, janelas fixas de 200 tokens com 50 de sobreposição sobre o texto corrido de cada Norma, ignorando os Dispositivos (`docs/conceitos/chunking.md`, seção 5). As três rodaram com o EmbeddingGemma int8 (ADR 0006), o Conjunto da fase 2 (43 Perguntas, 35 respondíveis), sem corte de similaridade e com o mesmo Acervo de 19 Normas: a Lei 12.506 foi carregada sozinha no banco de dev, e o v1 ganhou uma Indexação nova, porque a 4 não tem essa lei. Nenhuma das duas estratégias ganhou do v1. O ingênuo empatou no recall@5 só porque cada janela leva vários artigos, e perdeu no MRR; contando só o artigo da janela, a perda no MRR é significativa. Sem o cabeçalho, uma Pergunta saiu dos 5 primeiros e nenhuma entrou, sem significância. Decidimos manter o v1 como está, com o cabeçalho: tirá-lo não melhora nada que medimos, e a única Pergunta que mudou no recall@5 é justamente o caso para o qual ele foi pensado.

| | v1 | v1 sem cabeçalho | ingênuo |
| --- | ---: | ---: | ---: |
| Indexação (sem ativar) | 10 | 11 | 13 |
| recall@5 | 0,89 | 0,86 | 0,89 |
| MRR | 0,84 | 0,81 | 0,69 |
| recall@5 contra o v1 | — | ganha 0, perde 1 (p = 1,000) | ganha 1, perde 1 (p = 1,000) |
| MRR contra o v1 | — | ganha 2, perde 4 (p = 0,688) | ganha 4, perde 11 (p = 0,118) |
| recall@5 / MRR, só o artigo da janela | — | — | 0,77 / 0,60 |
| ... contra o v1 | — | — | recall@5: ganha 1, perde 5 (p = 0,219); MRR: ganha 3, perde 14 (p = 0,013) |
| recall@5, com história (19) | 0,89 | 0,84 | 0,89 |
| MRR, com história (19) | 0,86 | 0,80 | 0,74 |
| recall@5, com sinônimo leigo (28) | 0,89 | 0,86 | 0,89 |
| MRR, com sinônimo leigo (28) | 0,86 | 0,82 | 0,68 |
| Artigos diferentes nos 5 primeiros Trechos (média) | 4,6 | 4,6 | 9,5 |
| Trechos | 4.739 | 4.683 | 3.834 |
| Tokens por Trecho, média (mediana) | 192 (148) | 117 (68) | 200 (200) |
| Tokens vetorizados pelo `indexar` | 911 mil | 547 mil | 766 mil |
| Tempo do `indexar` (min) | 30 | 18 | 25 |

A tabela completa do `comparar`, com a posição do artigo esperado em cada Pergunta, está em [`dados/avaliacao/resultados/2026-12-16_comparacao-estrategias-de-chunking.md`](../../dados/avaliacao/resultados/2026-12-16_comparacao-estrategias-de-chunking.md); o par v1 sem cabeçalho contra ingênuo, que isola o corte, em [`2026-12-16_comparacao-chunking-sem-cabecalho-e-ingenuo.md`](../../dados/avaliacao/resultados/2026-12-16_comparacao-chunking-sem-cabecalho-e-ingenuo.md) (MRR: ganha 5, perde 10, p = 0,302; só o artigo da janela: ganha 4, perde 13, p = 0,049). As linhas "só o artigo da janela", os artigos diferentes nos 5 primeiros e os tokens não saem do `comparar`: foram calculados a partir dos `resultados.json` e do banco, e também estão na seção 7 do conceito.

## Por que o ingênuo não serve, mesmo empatando no recall@5

- **O empate é da regra, não da busca.** Uma janela do ingênuo leva, em média, 2,5 artigos, e o Trecho conta como de um artigo esperado se cobre qualquer Dispositivo dele (`docs/conceitos/avaliacao.md`, seção 3). Os 5 primeiros Trechos cobrem 9,5 artigos, contra 4,6 no v1. Com a regra dura, o ingênuo cai para 0,77.
- **O artigo certo chega atrás.** O MRR cai de 0,84 para 0,69. A posição importa, porque a montagem do prompt corta pelo orçamento de tokens a partir do mais relevante (`docs/conceitos/montagem-do-prompt.md`).
- **O acerto pode vir sem o sentido.** Em `fiador-do-primo`, a janela que acerta em 1º lugar começa nas últimas palavras do inciso VII do art. 3º da Lei do Bem de Família, sem o caput que diz que os incisos são exceções à impenhorabilidade. É o "pequeno demais perde o sentido" do conceito, seção 1.
- **A Citação supõe um artigo por Trecho.** O cartão e o prompt mostram o rótulo e a hierarquia de um artigo; uma janela de três artigos não cabe nisso sem mudar os dois.

## Consequências

- O v1 continua o chunking de produção, com os limites de 800 e 400 tokens. A Indexação ativa continua a 4. A #74 cria a Indexação final, ativa, com o v1, o EmbeddingGemma int8 e as 19 Normas; a Indexação 10 tem essa mesma configuração e as mesmas posições da 4 em 41 das 42 Perguntas antigas (a 42ª, `pedi-as-contas-e-o-aviso`, ganhou um Trecho da Lei 12.506 entre os 20).
- As Indexações 10, 11 e 13 ficam no banco de dev, sem ativar, para que os resultados possam ser refeitos. Elas não vão para a demo. A 12 também fica: é o ingênuo de antes da revisão, em que o rótulo "Art. N." contava como parte do caput; o texto e os vetores das janelas são os mesmos da 13, e 229 das 3.834 janelas cobriam um Dispositivo a mais. As posições do artigo esperado não mudaram em nenhuma Pergunta.
- O ingênuo e o v1 sem cabeçalho ficam no código (`indexar --chunking`), como linha de base. O `indexar` se recusa a ativar o ingênuo.
- A regra "o Trecho é do artigo esperado se cobre algum Dispositivo dele" fica: no v1, ela dá os mesmos números da regra antiga, conferido refazendo a tabela da #69.
- O caput repetido tem um custo que apareceu: as janelas de um artigo longo ocupam o topo juntas (`carencia-do-auxilio-doenca`, com 4 janelas do art. 60 da Lei de Benefícios nas 4 primeiras posições). Agrupar as janelas do mesmo artigo na busca fica como ideia para a fase 3, junto com o reranking.
- A #46 não se resolve pelo chunking: `retirar-a-queixa-do-soco` e `medida-protetiva-contra-ex-namorado` ficam fora dos 20 nas três estratégias, como ficaram nos cinco modelos do ADR 0006.

## Limites da medição

- **Um só tamanho de janela no ingênuo.** 200 tokens é o tamanho médio de um Trecho do v1 contando o cabeçalho. Sem ele, o Trecho do v1 tem 117 tokens de lei, e a janela do ingênuo leva mais texto que isso. O par v1 sem cabeçalho contra ingênuo mistura, portanto, onde cortar com quanto texto cada Trecho leva. Não medimos outros tamanhos.
- **O cabeçalho foi tirado inteiro.** Nome da Norma, hierarquia e rótulo do artigo saíram juntos; não sabemos qual parte pesa mais. A Pergunta que mudou (`taxa-extra-para-aluno-autista`) depende da hierarquia ("DO DIREITO À EDUCAÇÃO").
- **Latência.** A busca é a mesma consulta nos três, e a diferença de p95 (587, 462 e 1.000 ms) vem de outros processos na máquina, não do chunking. O `indexar` do v1 dividiu a máquina com os testes durante parte do tempo; o tempo do ingênuo é o da Indexação 12, sem os testes.
- **Uma execução por estratégia.** A busca é determinística para a mesma Indexação; o que pode variar é o vetor de um Trecho de uma Indexação para outra, e isso não foi medido aqui.
