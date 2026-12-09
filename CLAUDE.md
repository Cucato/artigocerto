## Agent skills

### Issue tracker

Issues live in GitHub Issues, managed with the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

Default vocabulary: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.

## Regra de aprendizado

O objetivo nº 1 do projeto continua sendo o Luan saber explicar cada parte do RAG numa entrevista. A partir de 09/12/2026, o agente implementa tudo, núcleo incluído: chunking, consulta de similaridade, montagem do prompt, métricas e fusão RRF. O núcleo segue três regras:

- **Antes do código:** o comportamento vem de `docs/conceitos/<tema>.md`. Quando o tema ainda não tem documento, o agente escreve um, com exemplos do próprio Acervo, e o código segue o documento.
- **No PR:** uma seção "Para explicar numa entrevista", com as decisões, os casos de borda e o porquê de cada um, em linguagem simples.
- **Na revisão do Luan:** o agente responde às perguntas dele sobre o PR como professor, mostrando o caso concreto no código e nos testes.

Issues levam `ready-for-agent`; `ready-for-human` fica para o que só o Luan faz: o celular, o GIF, o Tailscale e as decisões de produto.

## Trabalho em paralelo

Vários terminais trabalham ao mesmo tempo, cada um em uma issue:

- **Worktree própria:** `git worktree add C:/ArtigoCerto-<N> -b <branch> origin/main`. `C:\ArtigoCerto` fica na `main` para o Luan.
- **Banco de teste próprio:** `artigocerto_teste_<N>`, porque o conftest recria o banco a cada sessão. O Postgres do projeto sobe com `docker compose up -d db` e fica na porta 5433.
- **Testes em container:** no Windows do Luan, o Controle de Aplicativo bloqueia DLLs do venv, e o pytest falha ao importar o alembic. Lint, tipos e testes rodam em `python:3.13-slim`, com o repositório montado, `UV_PROJECT_ENVIRONMENT=/tmp/venv` e `TEST_DATABASE_URL` apontando para `host.docker.internal:5433`. A CLI (`python -m uv run python -m artigocerto ...`) roda no Windows.
- **PRs:** um por issue, com `/code-review` antes. O merge é sempre do Luan. Um PR empilhado sobre outra branch não fecha a issue ao entrar: feche-a à mão quando a cadeia chegar à `main`.
