# SQL escrito à mão com psycopg 3, sem ORM

O coração do ArtigoCerto é SQL do PostgreSQL: distância do pgvector, índice HNSW, `tsvector` em português e fusão de rankings na busca híbrida. Um ORM esconderia exatamente o que este projeto existe para ensinar e demonstrar, e o modelo tem poucas tabelas, então usamos psycopg 3 assíncrono com SQL escrito à mão em módulos de consulta, migrações Alembic escritas em SQL (`op.execute`, sem autogenerate) e testes de integração contra um PostgreSQL real com pgvector, nunca mocks do banco.
