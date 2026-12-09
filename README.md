# ArtigoCerto

Perguntas sobre leis federais brasileiras com resposta citando o artigo e a fonte oficial (RAG com pgvector).

> Em construção: a fase 1 está descrita na [issue #1](https://github.com/Cucato/artigocerto/issues/1). Vocabulário em [GLOSSARY.md](GLOSSARY.md) e decisões em [docs/adr/](docs/adr/).

## Como rodar

Requisitos: Docker com Docker Compose.

```sh
cp .env.example .env   # opcional: só para mudar portas
docker compose up -d --build
```

Abra http://127.0.0.1:8080. A API fica na mesma origem, sob `/api` (ex.: `/api/saude`).

O PostgreSQL usa a porta 5433 no host, para não colidir com outro PostgreSQL local. O Ollama roda nativo no Windows (fora do Compose) e a API o encontra em `host.docker.internal:11434`.

Depois de subir a stack, prepare o modelo de embedding e o Acervo:

```sh
cd api
uv run python -m artigocerto baixar-modelo   # EmbeddingGemma ONNX int8 (~310 MB), hashes conferidos
uv run python -m artigocerto carregar        # Acervo a partir do snapshot versionado, sem rede
uv run python -m artigocerto indexar         # Trechos + embeddings → nova Indexação ativa
```

`/api/pronto` responde 200 quando o modelo de embedding terminou de carregar na API.

## Acervo

As Normas do Acervo estão listadas em [`dados/normas.yaml`](dados/normas.yaml). O texto vigente vem da API pública do [normas.leg.br](https://normas.leg.br) e vira um snapshot versionado em [`dados/snapshot/`](dados/snapshot/): um JSON com a Norma e um JSONL com um Dispositivo por linha.

```sh
cd api
uv run python -m artigocerto ingerir              # baixa do normas.leg.br e regenera o snapshot
uv run python -m artigocerto ingerir --sem-rede   # reprocessa as respostas brutas já baixadas
uv run python -m artigocerto carregar             # snapshot → banco
```

As respostas brutas ficam em `dados/brutos/`, fora do git, assim como o modelo em `dados/modelos/`.

Conceitos do núcleo do RAG, com exemplos do próprio Acervo: [`docs/conceitos/`](docs/conceitos/).

## Avaliação

```sh
cd api
uv run python -m artigocerto avaliar --so-recuperacao   # só embedding e busca, sem o LLM
uv run python -m artigocerto avaliar                    # completo, com o Ollama
```

Os resultados vão para `dados/avaliacao/resultados/`. Conceitos e métricas em [`docs/conceitos/avaliacao.md`](docs/conceitos/avaliacao.md).

O workflow [Avaliação noturna](.github/workflows/avaliacao.yml) roda o modo só de recuperação toda noite (03:00 em Brasília) e também à mão (*Run workflow* na aba Actions): carrega o snapshot num banco vazio, indexa e põe a tabela de métricas no resumo da execução. Para não vetorizar o Acervo inteiro a cada noite, ele usa `indexar --cache-embeddings`: cada vetor fica guardado sob o hash do texto do Trecho, num arquivo por modelo, e só Trechos novos ou alterados passam pelo modelo.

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
