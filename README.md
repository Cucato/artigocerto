# ArtigoCerto

Perguntas sobre leis federais brasileiras, em linguagem do dia a dia, com uma Resposta curta que cita o artigo de cada afirmação e mostra o texto oficial logo abaixo. É um RAG feito à mão, sem framework: embedding em processo com ONNX, busca exata no pgvector, prompt montado com orçamento de tokens, Citações validadas contra o que foi recuperado, e uma avaliação versionada que mede cada etapa.

<p align="center">
  <img src="docs/demo.gif" width="300" alt="No celular, a Pergunta sobre devolver um liquidificador comprado por aplicativo recebe uma Resposta que cita o art. 49 do CDC, com o texto do artigo e o link para a fonte oficial logo abaixo.">
  <br>
  <sub>No iPhone, pelo Tailscale Funnel. A espera do LLM, de uns 13 s, está acelerada 8 vezes.</sub>
</p>

O Acervo tem 19 Normas, agrupadas por assunto: consumo, trabalho e previdência, moradia e família, saúde, direitos de grupos, trânsito, internet e dados, e acesso à Justiça ([`dados/normas.yaml`](dados/normas.yaml)). A fase 1 montou o RAG de ponta a ponta com 4 delas ([issue #1](https://github.com/Cucato/artigocerto/issues/1)); a fase 2 trouxe as outras 15, um Conjunto de avaliação de 43 Perguntas e uma escolha medida para o modelo de embedding, o índice, o chunking, o corte de similaridade e o prompt ([issue #56](https://github.com/Cucato/artigocerto/issues/56)). O vocabulário está em [GLOSSARY.md](GLOSSARY.md) e os conceitos do núcleo do RAG, com exemplos do próprio Acervo, em [`docs/conceitos/`](docs/conceitos/).

## Como funciona

```mermaid
flowchart LR
    subgraph ingestao["Ingestão (CLI, uma vez por versão das Normas)"]
        direction TB
        N["normas.leg.br<br/>API pública"] --> P["parsers<br/>HTML e estruturado"]
        P --> S["snapshot versionado<br/>1 Dispositivo por linha"]
        S --> C["chunking v1<br/>artigo inteiro ou janelas"]
        C --> E1["EmbeddingGemma 300M<br/>ONNX int8"]
    end

    subgraph pergunta["Pergunta (API)"]
        direction TB
        Q["Pergunta"] --> E2["mesmo embedding<br/>em processo"]
        E2 --> B["busca exata<br/>20 Trechos mais próximos"]
        B --> K{"corte de<br/>similaridade"}
        K -- "nenhum passa" --> R["Recusa<br/>sem chamar o LLM"]
        K --> M["montagem do prompt<br/>3.500 tokens de contexto"]
        M --> L["qwen3 8B<br/>no Ollama"]
        L --> V["validação das Citações<br/>contra o recuperado"]
        V --> T["Resposta com cartões<br/>ou Recusa"]
    end

    E1 --> DB[("PostgreSQL<br/>+ pgvector")]
    DB --> B
```

No navegador, o front (React) e a API (FastAPI) ficam na mesma origem, atrás do nginx: a página em `/` e a API em `/api`. O LLM roda no Ollama, nativo no Windows, para usar a GPU; o embedding roda dentro da API, para que a Pergunta e os Trechos passem exatamente pelo mesmo modelo.

## Resultados da avaliação

Números da Indexação ativa ao fim da fase 2, a 14: EmbeddingGemma 300M int8, chunking v1, 19 Normas em 4.739 Trechos, corte de similaridade de 0,75, prompt `base` e qwen3 8B no Ollama local. Execuções de 2026-12-21 no [Conjunto da fase 2](dados/avaliacao/resultados/2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_conjunto-fase-2/resultados.md) (43 Perguntas: 35 respondíveis e 8 que devem terminar em Recusa, 2 de cada Tipo de pergunta) e na [fumaça](dados/avaliacao/resultados/2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_corte-0.75_fumaca/resultados.md) (11 Perguntas: 7 respondíveis e 4 não respondíveis):

| Métrica | Conjunto | Fumaça | O que mede |
| --- | ---: | ---: | --- |
| recall@5 | 0,89 | 0,71 | o artigo esperado aparece entre os 5 primeiros Trechos |
| MRR | 0,84 | 0,64 | em que posição o primeiro artigo esperado aparece |
| Acerto de artigo | 0,86 | 0,86 | a Resposta cita um artigo esperado |
| Acerto de Dispositivo | 0,69 | 0,43 | a Resposta cita o parágrafo ou inciso exato |
| Citações inválidas | 1 | 1 | ids inventados pelo LLM, descartados pela validação |
| Respostas fora do formato | 1 | 0 | ids no texto, marcador sem Citação ou sem marcador |
| Recusa correta | 1,00 | 1,00 | as não respondíveis terminaram em Recusa |
| Recusa indevida | 0,03 | 0,14 | 1 respondível terminou em Recusa, nos dois |
| Respostas contrárias aos decisivos | 8 de 25 | — | a Resposta diz o contrário do Dispositivo que decide a dúvida ([#44](https://github.com/Cucato/artigocerto/issues/44)) |
| Busca p50 / p95 | 106 / 126 ms | 98 / 166 ms | embedding da Pergunta e busca exata |
| LLM p50 / p95 | 14,2 / 16,5 s | 12,5 / 15,3 s | só as Perguntas em que o LLM foi chamado |

A Indexação 14 tem a mesma configuração da 10, onde rodaram os experimentos, mais as Correções de fonte das duas rodadas da fase 2 (#89 e #95), que mudaram o texto dos Trechos de 63 artigos (contados no banco, comparando os Trechos das duas). As métricas são as mesmas nas duas, e 41 das 43 Respostas do Conjunto se repetiram palavra por palavra ([comparação](dados/avaliacao/resultados/2026-12-21_comparacao-indexacao-final-conjunto.md)). Métricas e decisões de cálculo em [`docs/conceitos/avaliacao.md`](docs/conceitos/avaliacao.md).

### Da fase 1 para a fase 2

Só as Perguntas de fumaça atravessam as duas fases ([comparação](dados/avaliacao/resultados/2026-12-21_comparacao-fase-1-fase-2-fumaca.md)), e mesmo elas mudaram: `aviso-previo-na-demissao` era de Norma não ingerida e virou respondível pela CLT, e entrou `furto-de-celular`, sobre o Código Penal.

| | Fase 1 | Fase 2 |
| --- | ---: | ---: |
| Normas / Trechos | 4 / 301 | 19 / 4.739 |
| Perguntas de fumaça (respondíveis) | 10 (6) | 11 (7) |
| recall@5 | 0,67 (4 de 6) | 0,71 (5 de 7) |
| MRR | 0,62 | 0,64 |
| Acerto de artigo | 0,83 (5 de 6) | 0,86 (6 de 7) |
| Acerto de Dispositivo | 0,50 (3 de 6) | 0,43 (3 de 7) |
| Recusa correta | 1,00 | 1,00 |
| Recusa indevida | 0,17 (1 de 6) | 0,14 (1 de 7) |
| Busca p95 | 448 ms | 166 ms |
| LLM p50 | 13,7 s | 12,5 s |

Com o Acervo 16 vezes maior, a busca não piorou nas Perguntas antigas, mas também não melhorou: o artigo esperado ficou na mesma posição em 5 das 6 respondíveis da fase 1, e `celular-parado-na-assistencia` caiu de 2º para 4º. A diferença no recall@5 é a Pergunta do aviso prévio, que antes não tinha resposta. O ganho da fase 2 é de cobertura e de escolhas justificadas, não de qualidade da busca. As latências foram medidas com cargas diferentes na máquina: fica só a ordem de grandeza.

### O que cada experimento decidiu

Todos no Conjunto da fase 2, com uma variável por vez, cada alternativa numa Indexação ao lado da ativa ([ADR 0004](docs/adr/0004-indexacoes-lado-a-lado.md)). "Ganhar" e "perder" contam as Perguntas em que uma alternativa fica melhor ou pior que a outra, com a chance de ser acaso pelo teste de sinal.

| Escolha | Comparada com | O que decidiu | ADR |
| --- | --- | --- | --- |
| EmbeddingGemma 300M int8 | o mesmo em float32, multilingual-e5 base e small, Arctic Embed M v2.0 | recall@5 de 0,88, igual ao float32, medido com 18 Normas; os outros ficaram de 0,44 a 0,68 e perderam de 7 a 15 Perguntas, sem ganhar nenhuma (p ≤ 0,016) | [0006](docs/adr/0006-embeddinggemma-int8-continua.md) |
| Busca exata | índice HNSW do pgvector | a exata leva 24 ms no p95 e acerta sempre; o HNSW economiza uns 20 ms numa Resposta de 15 s | [0007](docs/adr/0007-busca-exata-sem-indice-hnsw.md) |
| Chunking v1 | v1 sem cabeçalho; ingênuo, janelas de 200 tokens | sem cabeçalho, o recall@5 cai de 0,89 para 0,86; o ingênuo empata no recall@5, mas põe o artigo certo mais atrás (MRR de 0,84 para 0,69) e corta o sentido | [0008](docs/adr/0008-chunking-v1-continua.md) |
| Corte de 0,75 | 7 cortes e 5 limites da diferença entre o 1º e o 10º Trecho | nenhuma regra separa respondível de não respondível sem barrar respondível; sem corte, o LLM recusou as 11 não respondíveis, e o corte fica como economia | [0009](docs/adr/0009-corte-de-similaridade-continua-em-0-75.md) |
| Prompt `base` | `base` com a regra dos limites | 8 contrárias caíram para 6 (p = 0,625), mas a variante respondeu uma Pergunta de manipulação | [0010](docs/adr/0010-prompt-base-continua.md) |

Os números de cada alternativa, no Conjunto da fase 2, sem corte e só com a busca:

| Modelo de embedding | recall@5 | MRR |
| --- | ---: | ---: |
| EmbeddingGemma 300M int8 | 0,88 | 0,83 |
| EmbeddingGemma 300M float32 | 0,88 | 0,83 |
| Arctic Embed M v2.0 int8 | 0,68 | 0,51 |
| multilingual-e5-base | 0,59 | 0,44 |
| multilingual-e5-small | 0,44 | 0,34 |

| Chunking | recall@5 | MRR |
| --- | ---: | ---: |
| v1 | 0,89 | 0,84 |
| v1 sem cabeçalho | 0,86 | 0,81 |
| ingênuo, janelas de 200 tokens | 0,89 | 0,69 |

Tabelas completas, com a posição do artigo esperado em cada Pergunta: [modelos de embedding](dados/avaliacao/resultados/2026-12-16_comparacao-modelos-de-embedding.md), [chunking](dados/avaliacao/resultados/2026-12-16_comparacao-estrategias-de-chunking.md), [calibração do corte](dados/avaliacao/resultados/2026-12-17_calibracao-do-corte.md), [prompt](dados/avaliacao/resultados/2026-12-19_comparacao-prompt-conjunto.md) e [HNSW](dados/avaliacao/resultados/2026-12-21_indexacao-14_embeddinggemma-300m-int8_v1_conjunto-fase-2_hnsw-m16-efc200/hnsw.md).

### Limites desses números

- **O Conjunto só detecta diferenças grandes.** Com 35 respondíveis, cada Pergunta vale 3 pontos percentuais, e o teste de sinal precisa de 6 a 0 para ficar abaixo de 5%. "Continua" nos cinco ADRs quer dizer que nenhuma alternativa ganhou de forma detectável, não que a escolha atual seja a melhor possível.
- **O mesmo Conjunto escolheu e mediu.** Não há um conjunto separado só para o número final. Como as escolhas mantiveram o que já existia, o risco de ajustar ao Conjunto é pequeno, mas os números tendem a ser otimistas para Perguntas novas.
- **As Respostas contrárias vêm de uma revisão cega feita por um subagente do Claude Code** em 19/12, na Indexação 10, ainda a conferir por uma pessoa. Na Indexação 14, os vereditos foram copiados para as 24 Respostas idênticas, e a que mudou de redação foi revisada às cegas na #110 (`revisao.yaml`, ao lado de cada resultado).

### O que continua aberto

- Uma Resposta pode contrariar a lei citando artigos válidos: 8 das 25 Respostas com decisivo, na revisão de 19/12. Em 6, o decisivo estava no prompt e o LLM respondeu o contrário; em 2, a busca não o trouxe. Fica para a fase 3 ([#44](https://github.com/Cucato/artigocerto/issues/44)). O raciocínio do qwen3 e a ordem inversa do contexto não ajudaram ([ADR 0012](docs/adr/0012-sem-raciocinio-e-ordem-do-contexto-continua.md)).
- A busca se prende à história contada na Pergunta, e não à dúvida. Nem o modelo de embedding nem o chunking resolveram, e a busca híbrida, medida na fase 3, piorou a busca ([ADR 0011](docs/adr/0011-busca-continua-so-vetorial.md)). A reescrita da Pergunta pelo qwen3 tira a história, mas não troca o vocabulário leigo pelo da lei, e não entrou ([ADR 0014](docs/adr/0014-reescrita-da-pergunta-nao-entra.md)). Um reranker (o bge-reranker-v2-m3) sobe as Perguntas com história, mas tira o 1º lugar de outras e também não entrou ([ADR 0013](docs/adr/0013-reranker-nao-entra.md)). O problema continua aberto ([#46](https://github.com/Cucato/artigocerto/issues/46)).
- A API chega a 692 MB de memória numa Pergunta, acima dos 512 MB da demo grátis da fase 5 ([#50](https://github.com/Cucato/artigocerto/issues/50)).

## Decisões

| ADR | Decisão |
| --- | --- |
| [0001](docs/adr/0001-fastapi-em-vez-de-django.md) | FastAPI em vez de Django para a API |
| [0002](docs/adr/0002-sql-a-mao-sem-orm.md) | SQL escrito à mão com psycopg 3, sem ORM |
| [0003](docs/adr/0003-normas-leg-br-com-correcoes-de-fonte.md) | normas.leg.br como fonte, com Correções de fonte manuais |
| [0004](docs/adr/0004-indexacoes-lado-a-lado.md) | Indexações lado a lado numa coluna `vector` sem dimensão |
| [0005](docs/adr/0005-embedding-em-processo-com-onnx.md) | Embedding dentro do processo com ONNX Runtime, não no Ollama |
| [0006](docs/adr/0006-embeddinggemma-int8-continua.md) | O EmbeddingGemma 300M int8 continua como modelo de embedding, medido contra o float32, o multilingual-e5 e o Arctic Embed |
| [0007](docs/adr/0007-busca-exata-sem-indice-hnsw.md) | Busca exata, sem índice HNSW, enquanto ela couber no orçamento |
| [0008](docs/adr/0008-chunking-v1-continua.md) | O chunking v1 continua, com o cabeçalho de contexto |
| [0009](docs/adr/0009-corte-de-similaridade-continua-em-0-75.md) | O corte de similaridade continua em 0,75, como economia e não como defesa |
| [0010](docs/adr/0010-prompt-base-continua.md) | O prompt `base` continua; a regra dos limites fica medida e guardada |
| [0011](docs/adr/0011-busca-continua-so-vetorial.md) | A busca continua só vetorial: a léxica do PostgreSQL e a fusão RRF não acham o que a vetorial perde |
| [0012](docs/adr/0012-sem-raciocinio-e-ordem-do-contexto-continua.md) | Sem o raciocínio do qwen3, e o contexto continua do mais relevante para o menos relevante |
| [0013](docs/adr/0013-reranker-nao-entra.md) | O reranker não entra: os três cross-encoders medidos perdem da busca vetorial no MRR e passam de 1 s na busca |
| [0014](docs/adr/0014-reescrita-da-pergunta-nao-entra.md) | A reescrita da Pergunta pelo LLM não entra: o qwen3 8B tira a história, mas não troca o vocabulário, e estoura a latência |

## Como rodar

Requisitos: Docker com Docker Compose.

```sh
cp .env.example .env   # portas, segredo dos limites e outras opções
docker compose up -d --build
```

Abra http://127.0.0.1:8080 (a porta só escuta no próprio PC). A API fica na mesma origem, sob `/api` (ex.: `/api/saude`).

O PostgreSQL usa a porta 5433 no host, para não colidir com outro PostgreSQL local. O Ollama roda nativo no Windows (fora do Compose) e a API o encontra em `host.docker.internal:11434`.

Depois de subir a stack, prepare o modelo de embedding e o Acervo:

```sh
cd api
uv run python -m artigocerto baixar-modelo   # EmbeddingGemma ONNX int8 (~310 MB), hashes conferidos, e o grafo derivado
uv run python -m artigocerto carregar        # Acervo a partir do snapshot versionado, sem rede
uv run python -m artigocerto indexar         # Trechos + embeddings → nova Indexação ativa
docker compose restart api                   # a API só tenta carregar o modelo ao subir
```

`/api/pronto` responde 200 quando o modelo de embedding terminou de carregar na API.

## No celular, pelo Tailscale Funnel

O [Tailscale Funnel](https://tailscale.com/kb/1223/funnel) publica a porta 8080 do PC num endereço HTTPS público (`https://<máquina>.<tailnet>.ts.net`). Como a página e a API estão na mesma origem, basta expor essa porta: nada de CORS nem de segunda URL.

1. Instale o [Tailscale para Windows](https://tailscale.com/download/windows) e entre na sua conta.
2. Suba a stack (seção acima), com o Ollama aberto. Confira que http://127.0.0.1:8080/api/pronto responde `{"status":"pronto"}`: a página abre mesmo com a API ainda sem o modelo.
3. Num terminal:

   ```sh
   tailscale funnel --bg 8080
   ```

   Use a mesma porta de `PORTA_WEB`, se tiver mudado. Na primeira vez, o comando mostra um link para ligar o HTTPS e o Funnel no painel do Tailscale; aprove e espere o comando terminar. Ele imprime o endereço público. Se o Funnel não ligar, confira na política do tailnet (Access controls) se a máquina tem o atributo `funnel`.
4. Abra o endereço no celular. O nome público pode levar alguns minutos para começar a resolver.

`tailscale funnel status` mostra o que está publicado; `tailscale funnel reset` tira do ar.

Os limites contra abuso valem para quem chega pelo Funnel: 5 Perguntas por minuto e 50 por dia por IP. A porta só escuta no localhost, e o nginx confia no `X-Forwarded-For` de quem chega pela rede do Docker, que é o caminho do Funnel. Se o Tailscale mandar ali o IP de quem acessa, cada pessoa tem o próprio limite. Se não mandar, ou mandar um endereço do próprio Tailscale, todo acesso pelo Funnel divide o mesmo limite: a 6ª Pergunta do minuto, de quem for, recebe 429. Ainda não conferimos qual dos dois acontece. Para os contadores não zerarem a cada reinício da API, defina `SEGREDO_LIMITES` no `.env`.

## Acervo

As Normas do Acervo estão listadas em [`dados/normas.yaml`](dados/normas.yaml). O texto vigente vem da API pública do [normas.leg.br](https://normas.leg.br) e vira um snapshot versionado em [`dados/snapshot/`](dados/snapshot/): um JSON com a Norma e um JSONL com um Dispositivo por linha.

```sh
cd api
uv run python -m artigocerto ingerir              # baixa do normas.leg.br e regenera o snapshot
uv run python -m artigocerto ingerir --sem-rede   # reprocessa as respostas brutas já baixadas
uv run python -m artigocerto carregar             # snapshot + Correções de fonte → banco
```

O snapshot guarda o texto da fonte, sem ajuste. Quando a fonte atrasa ou erra, a Correção de fonte entra em [`dados/correcoes.yaml`](dados/correcoes.yaml), com a Norma que causou a mudança e a referência consultada, e é aplicada no `carregar` ([ADR 0003](docs/adr/0003-normas-leg-br-com-correcoes-de-fonte.md), [`docs/conceitos/correcoes-de-fonte.md`](docs/conceitos/correcoes-de-fonte.md)).

Para descobrir o que precisa virar Correção, o `verificar` compara o Acervo (o snapshot com as Correções de fonte) com a página compilada do Planalto de cada Norma (`planalto_url` do manifesto), Dispositivo a Dispositivo:

```sh
cd api
uv run python -m artigocerto verificar             # baixa as 19 páginas do Planalto, uma a cada 6 s
uv run python -m artigocerto verificar --sem-rede  # compara de novo com as páginas já baixadas
```

O relatório vai para [`dados/divergencias.md`](dados/divergencias.md), versionado: um resumo por Norma e uma tabela por tipo de Divergência (texto, Situação, numeração, Dispositivo só de um lado, só forma), mostrando só o trecho que muda. Cada linha é uma candidata: o HTML do Planalto é heterogêneo e gera falsos positivos, e o próprio Planalto erra. O comando não corrige nada nem toca no banco; quem decide o que vira Correção de fonte é uma pessoa, lendo o relatório. Como a comparação funciona e como ler o relatório: seção 9 de [`docs/conceitos/correcoes-de-fonte.md`](docs/conceitos/correcoes-de-fonte.md).

As respostas brutas ficam em `dados/brutos/`, fora do git (inclusive as páginas do Planalto, em `dados/brutos/<slug>/planalto.html`), assim como o modelo em `dados/modelos/`.

Conceitos do núcleo do RAG, com exemplos do próprio Acervo: [`docs/conceitos/`](docs/conceitos/).

## Avaliação

```sh
cd api
uv run python -m artigocerto avaliar --so-recuperacao   # só embedding e busca, sem o LLM
uv run python -m artigocerto avaliar                    # completo, com o Ollama
```

Sem `--conjunto`, o `avaliar` roda as Perguntas de fumaça ([`dados/avaliacao/fumaca.yaml`](dados/avaliacao/fumaca.yaml)): as 10 da fase 1, mais uma da fase 2, mantidas num arquivo próprio para comparar as fases. Os resultados vão para `dados/avaliacao/resultados/`, num diretório com a data, a Indexação, o modelo de embedding, o chunking, o corte de similaridade e o Conjunto. O `avaliar` não sobrescreve um diretório que já existe e confere isso antes de rodar as Perguntas: para rodar de novo no mesmo dia, como num experimento de prompt, use `--rotulo` (ex.: `--rotulo prompt-44`), que entra no fim do nome. Além das métricas, cada execução grava as distâncias da busca por Pergunta e por Tipo de pergunta, para calibrar o corte. Conceitos e métricas em [`docs/conceitos/avaliacao.md`](docs/conceitos/avaliacao.md).

```sh
uv run python -m artigocerto comparar ../dados/avaliacao/resultados/<execução> ../dados/avaliacao/resultados/<outra>
uv run python -m artigocerto completar-distancias ../dados/avaliacao/resultados/<execução antiga> --corte 0.75
```

O `comparar` junta várias execuções numa tabela Markdown, uma coluna por execução, com a configuração e as métricas de cada uma; é a tabela dos ADRs dos experimentos. Além das métricas, ela mostra o recall@5 e o MRR das Perguntas com história e com sinônimo leigo, quantas Perguntas cada coluna ganha e perde da primeira (com a chance de ser acaso) e a posição do artigo esperado em cada Pergunta. O `completar-distancias` grava as distâncias num resultado de antes delas, refazendo só a busca, sem o LLM; ele confere que o corte informado é compatível com os Trechos gravados e só acrescenta campos.

Para comparar modelos de embedding ([ADR 0006](docs/adr/0006-embeddinggemma-int8-continua.md), [`docs/conceitos/modelos-de-embedding.md`](docs/conceitos/modelos-de-embedding.md)), cada modelo do catálogo ganha uma Indexação ao lado da ativa, sem trocá-la:

```sh
uv run python -m artigocerto baixar-modelo --modelo multilingual-e5-base
uv run python -m artigocerto indexar --modelo multilingual-e5-base --sem-ativar
uv run python -m artigocerto avaliar --conjunto ../dados/avaliacao/conjunto-fase-2.yaml --so-recuperacao --indexacao <N>
```

O `avaliar --indexacao` mede qualquer Indexação, ativa ou não, e vetoriza a Pergunta com o modelo que ela registrou. O `indexar --modelo` só aceita um modelo que não seja o de produção junto com `--sem-ativar`, porque a API vetoriza com o de produção.

Para comparar estratégias de chunking ([ADR 0008](docs/adr/0008-chunking-v1-continua.md), [`docs/conceitos/chunking.md`](docs/conceitos/chunking.md), seção 5), o `indexar --chunking` escolhe a estratégia: `v1` (a de produção, o padrão), `v1-sem-cabecalho` ou `ingenuo`, janelas fixas de 200 tokens com 50 de sobreposição que ignoram os Dispositivos. O ingênuo só roda com `--sem-ativar`, porque o cartão de Citação supõe um artigo por Trecho:

```sh
uv run python -m artigocerto indexar --chunking ingenuo --sem-ativar
```

```sh
uv run python -m artigocerto medir-hnsw --m 16 --ef-construction 200
```

O `medir-hnsw` mede o índice HNSW contra a busca exata, com as Perguntas do Conjunto da fase 2 como consultas: o recall dos 20 primeiros e a latência p50 e p95 para cada `ef_search`. Ele constrói o índice numa transação desfeita no fim, sem mudar o banco, e grava `hnsw.md` e `hnsw.json` num diretório de resultados com `hnsw-m16-efc200` no nome. A API usa a busca exata (ADR 0007); o conceito está em [`docs/conceitos/hnsw.md`](docs/conceitos/hnsw.md).

```sh
CORTE_DISTANCIA=2 uv run python -m artigocerto avaliar --conjunto ../dados/avaliacao/conjunto-fase-2.yaml --so-recuperacao --indexacao <N>
uv run python -m artigocerto calibrar-corte ../dados/avaliacao/resultados/<execução sem corte> ../dados/avaliacao/resultados/<outra> --saida calibracao.md
```

O `calibrar-corte` simula regras de Recusa sobre as distâncias gravadas, sem o banco e sem o LLM: o corte pela distância do 1º Trecho, o limite da diferença entre o 1º e o 10º e os dois juntos. Para cada regra, conta as não respondíveis e as respondíveis barradas e as respondíveis que passam sem o artigo esperado; também mostra a distribuição das duas medidas por Tipo de pergunta. Ele junta execuções da mesma Indexação, cada Pergunta uma vez, e recusa uma execução com corte menor que o maior candidato (0,75), porque os Trechos acima do corte dela não foram gravados: rode o `avaliar` sem corte (`CORTE_DISTANCIA=2`). Ele também recusa execuções da léxica, da híbrida e da reescrita, que não trazem os Trechos mais próximos da Pergunta. O corte continua em 0,75 (ADR 0009); o conceito está em [`docs/conceitos/corte-de-similaridade.md`](docs/conceitos/corte-de-similaridade.md).

O `avaliar --busca` mede outra busca no lugar da vetorial, sem mudar a da API: `lexica`, a busca textual do PostgreSQL em português (o OU das palavras da Pergunta, ordenado pelo `ts_rank`), ou `hibrida`, as duas listas de 20 Trechos fundidas pela Reciprocal Rank Fusion. O corte de similaridade continua valendo para cada Trecho pela distância vetorial, e o nome do diretório ganha `busca-lexica` ou `busca-hibrida`. A busca continua só vetorial ([ADR 0011](docs/adr/0011-busca-continua-so-vetorial.md)); o conceito está em [`docs/conceitos/busca-lexica-e-rrf.md`](docs/conceitos/busca-lexica-e-rrf.md).

```sh
uv run python -m artigocerto avaliar --conjunto ../dados/avaliacao/conjunto-fase-2.yaml --so-recuperacao --busca hibrida
```

O `avaliar --reescrita` pede ao LLM, antes da busca, a dúvida da Pergunta com as palavras da lei: `so` busca só com a consulta reescrita, e `fusao` funde pelo RRF a busca da Pergunta e a da reescrita. A Resposta continua vendo a Pergunta original, o corte mede a distância até ela, e uma saída inválida do LLM volta para a busca sem reescrita. Ela roda também com `--so-recuperacao`, e aí o LLM só reescreve. O resultado grava a consulta e a latência da reescrita de cada Pergunta, e o nome do diretório ganha `reescrita-so` ou `reescrita-fusao`. A reescrita não entrou ([ADR 0014](docs/adr/0014-reescrita-da-pergunta-nao-entra.md)); o conceito está em [`docs/conceitos/reescrita-da-pergunta.md`](docs/conceitos/reescrita-da-pergunta.md).

```sh
uv run python -m artigocerto avaliar --conjunto ../dados/avaliacao/conjunto-fase-2.yaml --so-recuperacao --reescrita fusao
```

```sh
uv run python -m artigocerto baixar-modelo --reranker mmarco-mminilmv2-l12-h384-v1-int8
uv run python -m artigocerto avaliar --conjunto ../dados/avaliacao/conjunto-fase-2.yaml --so-recuperacao --rerank mmarco-mminilmv2-l12-h384-v1-int8
```

O `avaliar --rerank` reordena, com um cross-encoder em ONNX, os Trechos que passaram do corte; o corte e a Recusa continuam sobre a distância vetorial. O catálogo tem o mMiniLMv2 do mMARCO, o bge-reranker-v2-m3 e o gte-multilingual-reranker-base, cada um em int8 e em float32, e o `baixar-modelo --reranker` confere o hash de cada arquivo. Com `--uma-janela-por-artigo`, as outras janelas de um artigo vão para o fim da lista. O nome do diretório ganha `rerank-<apelido>`. A API não usa reranker (ADR 0013); o conceito está em [`docs/conceitos/reranking.md`](docs/conceitos/reranking.md).

```sh
uv run python -m artigocerto avaliar --conjunto ../dados/avaliacao/conjunto-fase-2.yaml --llm gemini-3.5-flash-lite
uv run python -m artigocerto avaliar --retomar ../dados/avaliacao/resultados/<diretório>
```

O `avaliar --llm` responde com um LLM por API, no lugar do qwen3 do Ollama: o Gemini 3.5 Flash-Lite e o 3.8 Flash, pela cota gratuita do Google AI Studio, e o Nemotron 3 Ultra e o GLM 5.3, pelos modelos `:free` do OpenRouter. As chaves ficam no `.env` da raiz (`GEMINI_API_KEY` e `OPENROUTER_API_KEY`; veja o `.env.example`), e só elas são lidas de lá. O cliente espaça as chamadas pelo limite por minuto de cada modelo e tenta de novo numa sobrecarga. Uma saída que não passa na validação vira Falha do LLM daquela Pergunta, e a coleta segue. Uma cota do dia esgotada, ou um provedor fora do ar, para a coleta: o resultado fica gravado como incompleto, sem métricas, e o `--retomar` roda só as Perguntas que faltam, com as opções gravadas. O resultado grava os tokens e o custo de tabela de cada Pergunta (os tokens vezes o preço pago do mesmo modelo, com a data do preço), e o nome do diretório ganha `llm-<apelido>`. A API continua com o qwen3; o conceito está em [`docs/conceitos/llm-por-api.md`](docs/conceitos/llm-por-api.md).

O workflow [Avaliação noturna](.github/workflows/avaliacao.yml) roda o modo só de recuperação toda noite (03:00 em Brasília) e também à mão (*Run workflow* na aba Actions): carrega o snapshot num banco vazio, indexa com a configuração de produção, roda o Conjunto da fase 2 e a fumaça, e põe as tabelas de métricas no resumo da execução. Para não vetorizar o Acervo inteiro a cada noite, ele usa `indexar --cache-embeddings`: cada vetor fica guardado sob o hash do texto do Trecho, num arquivo por modelo, e só Trechos novos ou alterados passam pelo modelo.

## Desenvolvimento

Requisitos: [uv](https://docs.astral.sh/uv/), Node 24 e pnpm 10. Os testes da API usam o PostgreSQL do Compose (`docker compose up -d db`).

API:

```sh
cd api
uv sync
uv run python -m pytest
uv run ruff check . && uv run ruff format --check . && uv run mypy
```

Front:

```sh
cd web
pnpm install
pnpm dev     # http://127.0.0.1:5173, com /api encaminhado para a API em 127.0.0.1:8000
pnpm test && pnpm lint && pnpm build
```

Ponta a ponta (Playwright com axe), contra a stack do Compose com o LLM roteirizado (`compose.e2e.yaml`, sem Ollama). Precisa do modelo de embedding baixado (`python -m artigocerto baixar-modelo`); a stack sobe do zero com o Acervo indexado e é derrubada no fim:

```sh
cd web
pnpm exec playwright install chromium   # uma vez
pnpm e2e
```

`E2E_MANTER=1` deixa a stack de pé no fim; `E2E_URL=http://127.0.0.1:8081` reusa uma stack já de pé. Numa worktree sem `dados/modelos`, aponte `DIRETORIO_MODELOS` para o do clone principal.

Para rodar a API fora do Compose: `uv run uvicorn --factory artigocerto.web.app:criar_app --reload`.

### Notas para Windows

- Use `127.0.0.1` em vez de `localhost` nas URLs de banco: `localhost` tenta IPv6 primeiro e a conexão fica pendurada até o timeout.
- Se o Controle de Aplicativo do Windows bloquear executáveis do `.venv` (como `pytest.exe`), chame os módulos pelo Python: `uv run python -m pytest`.

## Licença e fontes

Código sob [licença MIT](LICENSE).

O texto das Normas vem do [normas.leg.br](https://normas.leg.br), portal do Congresso Nacional, sob a licença [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.pt_BR). O snapshot em `dados/snapshot/` é uma adaptação: separa cada Dispositivo, sua situação e suas notas de alteração. A fonte oficial prevalece.

O modelo de embedding é o [EmbeddingGemma 300M](https://huggingface.co/onnx-community/embeddinggemma-300m-ONNX), baixado pelo `baixar-modelo` e não distribuído neste repositório. Gemma is provided under and subject to the Gemma Terms of Use found at [ai.google.dev/gemma/terms](https://ai.google.dev/gemma/terms). O uso também segue a [Gemma Prohibited Use Policy](https://ai.google.dev/gemma/prohibited_use_policy).

O LLM é o [Qwen3 8B](https://ollama.com/library/qwen3), sob a licença Apache 2.0, rodando no Ollama.
