# Raciocínio do qwen3 no Conjunto da fase 2: a execução que não terminou (#110)

O `avaliar` com `PENSAR_LLM=true` parou duas vezes na mesma Pergunta, e não gravou um `resultados.json`. As latências abaixo saem do log do Ollama (`server.log`), uma linha `[GIN]` por chamada a `/api/chat`, na ordem das Perguntas do Conjunto que chegaram ao LLM. *Context shift* é o Ollama descartando os 4.093 tokens mais antigos da janela de 8.192 (o prompt de sistema e o começo do contexto) para continuar gerando.

A linha de base é a execução de 21/12, sem raciocínio (a 1ª Pergunta inclui a carga do modelo nas duas colunas).

## 1ª tentativa (17:51, tempo limite de 180 s)

| # | Pergunta | Linha de base (s) | Raciocínio | HTTP | *Context shifts* |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | `geladeira-com-defeito-e-o-fabricante` | 50,0 | 33,4 s | 200 | 0 |
| 2 | `tenis-que-nao-serviu-na-loja` | 11,5 | 29,6 s | 200 | 0 |
| 3 | `transferido-de-cidade-no-aluguel` | 13,9 | 25,5 s | 200 | 0 |
| 4 | `seis-meses-de-deposito` | 15,6 | 28,4 s | 200 | 0 |
| 5 | `senhorio-vai-vender-o-ape` | 14,9 | 33,1 s | 200 | 0 |
| 6 | `cpf-na-farmacia-para-propaganda` | 14,2 | 29,3 s | 200 | 0 |
| 7 | `apagar-meus-dados-da-empresa` | 11,7 | 25,9 s | 200 | 0 |
| 8 | `site-sem-cnpj-nem-endereco` | 13,4 | 23,6 s | 200 | 0 |
| 9 | `galhos-da-arvore-do-vizinho` | 16,5 | 36,1 s | 200 | 0 |
| 10 | `divida-do-cartao-do-pai-falecido` | 15,5 | 28,5 s | 200 | 0 |
| 11 | `pedi-as-contas-e-o-aviso` | 14,6 | 37,7 s | 200 | 0 |
| 12 | `vender-as-ferias-inteiras` | 14,8 | 30,1 s | 200 | 0 |
| 13 | `aviso-previo-com-tres-anos-de-empresa` | 14,9 | 140,0 s | 200 | 1 |
| 14 | `duas-cervejas-e-a-blitz` | 13,5 | 31,1 s | 200 | 0 |
| 15 | `pontos-na-carteira` | 13,2 | 24,6 s | 200 | 0 |
| 16 | `onibus-de-graca-aos-62` | 14,1 | 180,0 s | 500 | 1 |

## 2ª tentativa (18:10, TEMPO_LIMITE_LLM=900)

| # | Pergunta | Linha de base (s) | Raciocínio | HTTP | *Context shifts* |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | `geladeira-com-defeito-e-o-fabricante` | 50,0 | 34,5 s | 200 | 0 |
| 2 | `tenis-que-nao-serviu-na-loja` | 11,5 | 28,0 s | 200 | 0 |
| 3 | `transferido-de-cidade-no-aluguel` | 13,9 | 23,8 s | 200 | 0 |
| 4 | `seis-meses-de-deposito` | 15,6 | 27,4 s | 200 | 0 |
| 5 | `senhorio-vai-vender-o-ape` | 14,9 | 32,2 s | 200 | 0 |
| 6 | `cpf-na-farmacia-para-propaganda` | 14,2 | 28,2 s | 200 | 0 |
| 7 | `apagar-meus-dados-da-empresa` | 11,7 | 24,9 s | 200 | 0 |
| 8 | `site-sem-cnpj-nem-endereco` | 13,4 | 22,7 s | 200 | 0 |
| 9 | `galhos-da-arvore-do-vizinho` | 16,5 | 35,0 s | 200 | 0 |
| 10 | `divida-do-cartao-do-pai-falecido` | 15,5 | 28,1 s | 200 | 0 |
| 11 | `pedi-as-contas-e-o-aviso` | 14,6 | 39,8 s | 200 | 0 |
| 12 | `vender-as-ferias-inteiras` | 14,8 | 31,2 s | 200 | 0 |
| 13 | `aviso-previo-com-tres-anos-de-empresa` | 14,9 | 140,0 s | 200 | 1 |
| 14 | `duas-cervejas-e-a-blitz` | 13,5 | 34,1 s | 200 | 0 |
| 15 | `pontos-na-carteira` | 13,2 | 26,6 s | 200 | 0 |
| 16 | `onibus-de-graca-aos-62` | 14,1 | 360,0 s | 500 | 2 |

## Trechos do log

As linhas `[GIN]`, os *context shifts* e o fim da memória da GPU, como estão no log.

```text
[GIN] 2026/12/21 - 17:52:15 | 200 |   33.38s |       127.0.0.1 | POST     "/api/chat"
[GIN] 2026/12/21 - 17:52:46 | 200 |   29.58s |       127.0.0.1 | POST     "/api/chat"
[GIN] 2026/12/21 - 17:53:13 | 200 |   25.52s |       127.0.0.1 | POST     "/api/chat"
[GIN] 2026/12/21 - 17:53:42 | 200 |   28.39s |       127.0.0.1 | POST     "/api/chat"
[GIN] 2026/12/21 - 17:54:15 | 200 |   33.15s |       127.0.0.1 | POST     "/api/chat"
[GIN] 2026/12/21 - 17:54:45 | 200 |   29.32s |       127.0.0.1 | POST     "/api/chat"
[GIN] 2026/12/21 - 17:55:12 | 200 |   25.89s |       127.0.0.1 | POST     "/api/chat"
[GIN] 2026/12/21 - 17:55:37 | 200 |   23.61s |       127.0.0.1 | POST     "/api/chat"
[GIN] 2026/12/21 - 17:56:15 | 200 |   36.12s |       127.0.0.1 | POST     "/api/chat"
[GIN] 2026/12/21 - 17:56:45 | 200 |   28.53s |       127.0.0.1 | POST     "/api/chat"
[GIN] 2026/12/21 - 17:57:25 | 200 |   37.68s |       127.0.0.1 | POST     "/api/chat"
[GIN] 2026/12/21 - 17:57:56 | 200 |   30.07s |       127.0.0.1 | POST     "/api/chat"
slot   operator(): id  0 | task 14062 | slot context shift, n_keep = 4, n_left = 8187, n_discard = 4093
[GIN] 2026/12/21 - 18:00:18 | 200 |    2m20s |       127.0.0.1 | POST     "/api/chat"
[GIN] 2026/12/21 - 18:00:49 | 200 |   31.08s |       127.0.0.1 | POST     "/api/chat"
[GIN] 2026/12/21 - 18:01:14 | 200 |   24.65s |       127.0.0.1 | POST     "/api/chat"
slot   operator(): id  0 | task 18596 | slot context shift, n_keep = 4, n_left = 8187, n_discard = 4093
[GIN] 2026/12/21 - 18:04:15 | 500 |     3m0s |       127.0.0.1 | POST     "/api/chat"
CUDA error: out of memory
C:\a\ollama\ollama\build\llama-server-cuda_v12\_deps\llama_cpp-src\ggml\src\ggml-cuda\ggml-cuda.cu:115: CUDA error
slot   operator(): id  0 | task 6448 | slot context shift, n_keep = 4, n_left = 8187, n_discard = 4093
slot   operator(): id  0 | task 10982 | slot context shift, n_keep = 4, n_left = 8187, n_discard = 4093
[GIN] 2026/12/21 - 18:11:33 | 200 |   34.45s |       127.0.0.1 | POST     "/api/chat"
[GIN] 2026/12/21 - 18:12:02 | 200 |   27.97s |       127.0.0.1 | POST     "/api/chat"
[GIN] 2026/12/21 - 18:12:25 | 200 |    23.8s |       127.0.0.1 | POST     "/api/chat"
[GIN] 2026/12/21 - 18:12:53 | 200 |   27.45s |       127.0.0.1 | POST     "/api/chat"
[GIN] 2026/12/21 - 18:13:25 | 200 |   32.25s |       127.0.0.1 | POST     "/api/chat"
[GIN] 2026/12/21 - 18:13:54 | 200 |   28.21s |       127.0.0.1 | POST     "/api/chat"
[GIN] 2026/12/21 - 18:14:19 | 200 |   24.94s |       127.0.0.1 | POST     "/api/chat"
[GIN] 2026/12/21 - 18:14:42 | 200 |   22.66s |       127.0.0.1 | POST     "/api/chat"
[GIN] 2026/12/21 - 18:15:17 | 200 |   34.97s |       127.0.0.1 | POST     "/api/chat"
[GIN] 2026/12/21 - 18:15:45 | 200 |   28.07s |       127.0.0.1 | POST     "/api/chat"
[GIN] 2026/12/21 - 18:16:27 | 200 |   39.78s |       127.0.0.1 | POST     "/api/chat"
[GIN] 2026/12/21 - 18:16:59 | 200 |   31.18s |       127.0.0.1 | POST     "/api/chat"
[GIN] 2026/12/21 - 18:19:30 | 200 |    2m20s |       127.0.0.1 | POST     "/api/chat"
[GIN] 2026/12/21 - 18:20:06 | 200 |   34.07s |       127.0.0.1 | POST     "/api/chat"
[GIN] 2026/12/21 - 18:20:33 | 200 |   26.58s |       127.0.0.1 | POST     "/api/chat"
time=2026-12-21T18:26:39.981-03:00 level=WARN source=sched.go:1735 msg="runtime OOM detected; expiring loaded models to clear memory before next request" model=~\.ollama\models\blobs\sha256-a3de86cd1c132c822487ededd47a324c50491393e6565cd14bafa40d0b8e686f error="an error was encountered while running the model: CUDA error: out of memory\nCUDA error"
[GIN] 2026/12/21 - 18:26:40 | 500 |     6m0s |       127.0.0.1 | POST     "/api/chat"
```
