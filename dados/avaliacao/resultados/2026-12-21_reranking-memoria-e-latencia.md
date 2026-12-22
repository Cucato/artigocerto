# Reranking: memória e latência (#109)

Medidas que o `resultados.json` não guarda: o pico de memória de cada execução do `avaliar` e uma medição de latência intercalada. Os números e a decisão estão no ADR 0013; o método, em `docs/conceitos/reranking.md`, seção 12.

## Condições

- Container `python:3.13-slim`, sem limite de CPU (12 CPUs, Docker Desktop no WSL2), contra o PostgreSQL 17.8 com pgvector 0.8.1 do `docker compose` (Indexação 14), em 21/12/2026, das 21:35 às 22:42 (UTC).
- Outro agente rodava a #110 ao mesmo tempo, com o Ollama na GPU do host e execuções do `avaliar` em containers. O `docker ps` antes de cada execução mostrou outro `python:3.13-slim` no início do gte (21:38); nas outras checagens, só os bancos e os Redis de outros projetos. O que roda fora do Docker não aparece no `docker ps`.
- Uma execução por vez.

## Pico de memória (`ru_maxrss`)

O pico do processo do `avaliar --so-recuperacao`, lido pelo processo que o iniciou (`resource.getrusage(RUSAGE_CHILDREN)`), com este script:

```python
import json, resource, subprocess, sys, time
inicio = time.time()
codigo = subprocess.run([sys.executable, "-m", "artigocerto", "avaliar", *sys.argv[1:]]).returncode
pico_mb = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024
print(json.dumps({"args": sys.argv[1:], "codigo": codigo, "pico_mb": round(pico_mb), "segundos": round(time.time() - inicio)}))
```

| Reranker | Conjunto (MB) | Fumaça (MB) | Tempo do Conjunto (s) |
| --- | ---: | ---: | ---: |
| nenhum | 803 | 790 | 16 |
| `mmarco-mminilmv2-l12-h384-v1-int8` | 1.011 | 970 | 72 |
| `gte-multilingual-reranker-base-int8` | 1.385 | 1.368 | 180 |
| `bge-reranker-v2-m3-int8` | 1.771 | 1.683 | 284 |
| `bge-reranker-v2-m3` (float32) | 2.319 | 2.161 | 477 |
| `bge-reranker-v2-m3`, uma janela por artigo | 2.318 | 2.161 | 758 |

### Execuções descartadas, com `--cpus=4`

A primeira rodada usou `--cpus=4`, como a #69. O ONNX Runtime abre uma thread por CPU da máquina (12), e elas disputam 4 CPUs. A vetorial deu 304 ms de p50 e 400 ms de p95 no Conjunto (contra 115 e 228 sem limite), e o mMiniLMv2, 3.401 e 4.602 ms (contra 1.258 e 2.059). A memória não muda: 803 e 1.007 MB. Num teste à parte, com 24 pares, o mMiniLMv2 levou 3.010 ms com `--cpus=4`, 7.239 ms com `--cpuset-cpus=0-3` (o ONNX Runtime tenta fixar as 12 threads em CPUs que não existem) e 1.060 ms sem limite. Essas execuções foram apagadas; a regra de decisão não mudou.

## Latência intercalada

A latência do `avaliar` oscila com a carga da máquina, porque cada configuração roda numa hora. Nesta medição, as 54 Perguntas (Conjunto e fumaça) passam por todas as configurações, num processo só, com o rodízio da ordem a cada Pergunta: a carga de fora cai igual em todas. É o tempo do `recuperar`, como no `avaliar`. Das 22:16 às 22:42 (UTC).

| Reranker | p50 (ms) | p95 (ms) |
| --- | ---: | ---: |
| nenhum | 183 | 1.739 |
| `mmarco-mminilmv2-l12-h384-v1-int8` | 1.412 | 3.994 |
| `gte-multilingual-reranker-base-int8` | 2.524 | 4.968 |
| `bge-reranker-v2-m3-int8` | 5.301 | 10.416 |
| `bge-reranker-v2-m3` (float32) | 14.167 | 40.418 |

O p95 de 1,7 s sem reranker mostra a carga externa: a mesma busca levou 228 ms no p95 do `avaliar` do Conjunto. A ordem entre as configurações é a mesma das execuções do `avaliar`.

```python
"""Latência da busca intercalada: cada Pergunta passa por todas as configurações, em rodízio."""
import asyncio, json, sys, time
from pathlib import Path
import psycopg
from pgvector.psycopg import register_vector_async
from artigocerto.avaliacao.conjunto import ler_conjunto
from artigocerto.avaliacao.metricas import percentil
from artigocerto.busca.consultas import obter_indexacao_ativa
from artigocerto.busca.embedding import Embedder
from artigocerto.busca.reranking import CATALOGO_RERANKING, Reranker, Reranking
from artigocerto.config import Configuracao
from artigocerto.resposta.fluxo import recuperar

async def main(apelidos):
    conf = Configuracao()
    perguntas = [p.pergunta for c in ("conjunto-fase-2", "fumaca") for p in ler_conjunto(Path(f"/repo/dados/avaliacao/{c}.yaml"))]
    embedder = Embedder(conf.diretorio_modelo)
    configs = {"sem": None} | {a: Reranking(Reranker(Path("/modelos") / a, CATALOGO_RERANKING[a])) for a in apelidos}
    tempos = {c: [] for c in configs}
    async with await psycopg.AsyncConnection.connect(conf.database_url, autocommit=True) as conexao:
        await register_vector_async(conexao)
        ativa = await obter_indexacao_ativa(conexao)
        await recuperar(conexao, embedder, ativa, "aquecimento")
        nomes = list(configs)
        for i, pergunta in enumerate(perguntas):
            for nome in nomes[i % len(nomes):] + nomes[: i % len(nomes)]:
                r = await recuperar(conexao, embedder, ativa, pergunta, reranking=configs[nome])
                tempos[nome].append(r.segundos * 1000)
    print(json.dumps({n: {"p50": round(percentil(t, 50)), "p95": round(percentil(t, 95)), "n": len(t)} for n, t in tempos.items()}))

asyncio.run(main(sys.argv[1:]))
```
