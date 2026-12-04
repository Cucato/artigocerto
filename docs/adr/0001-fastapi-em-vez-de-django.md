# FastAPI em vez de Django para a API

A API do ArtigoCerto é pequena (uma rota de pergunta com streaming, health check, talvez listagem de Normas) e quase toda I/O assíncrona (LLM, pgvector), sem contas de usuário, admin ou formulários. Escolhemos FastAPI, mesmo com o autor dominando Django, porque async e streaming são o caminho natural nele, o processo cabe melhor nos ~512 MB dos planos gratuitos da demo pública e FastAPI é o que aparece em vagas de IA/RAG, ampliando o portfólio em vez de repeti-lo. A ingestão é um CLI Python no mesmo pacote, no lugar dos management commands do Django.

## Consequências

Sem Django Admin: a inspeção de Normas e Dispositivos ingeridos é feita via `psql` ou uma página de depuração.
