## Agent skills

### Issue tracker

Issues live in GitHub Issues, managed with the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

Default vocabulary: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.

## Regra de aprendizado

O objetivo nº 1 do projeto é o Luan aprender RAG e saber explicar cada parte numa entrevista. Por isso ele escreve à mão, testes incluídos, o **núcleo do RAG**: chunking, consulta de similaridade no pgvector, montagem do prompt com Citações, métricas do Conjunto de avaliação e fusão RRF da busca híbrida. Issues do núcleo levam `ready-for-human`; todo o resto (Docker, CI, esqueletos da API e do front, parsers do normas.leg.br, verificador do Planalto, páginas legais) leva `ready-for-agent`.

No núcleo, o agente é professor e revisor:

- **Antes da issue:** escreve `docs/conceitos/<tema>.md` explicando o conceito com exemplos do próprio Acervo.
- **Na infraestrutura em volta:** deixa um ponto de encaixe, a função com assinatura, docstring e `raise NotImplementedError`, para o Luan preencher.
- **Na revisão:** descreve os cenários de teste que faltam ("um inciso com alíneas que estoura a janela") e deixa o Luan escrever o teste e o código.
