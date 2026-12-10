# Avaliação de 2026-12-09 17:57

- Indexação 3: onnx-community/embeddinggemma-300m-ONNX@5090578d9565bb06545b4552f76e6bc2c93e4a66, chunking v1 (limite_artigo=800, tamanho_janela=400), criada em 2026-12-09
- LLM: qwen3:8b-q4_K_M
- Conjunto: `dados/avaliacao/conjunto.yaml` (10 Perguntas, sha256 3c28bac58fb6)

## Métricas

| Métrica | Valor |
| --- | ---: |
| recall@5 | 0,67 |
| MRR | 0,62 |
| Acerto de artigo | 0,83 |
| Acerto de Dispositivo | 0,50 |
| Citações inválidas | 0 |
| Respostas fora do formato | 0 |
| Recusa correta | 1,00 |
| Recusa indevida | 0,17 |
| Latência da busca p50 (ms) | 256 |
| Latência da busca p95 (ms) | 998 |
| Latência do LLM p50 (ms) | 12301 |
| Latência do LLM p95 (ms) | 18857 |

## Por Pergunta

| Pergunta | Tipo | Artigos esperados | Artigos nos 5 primeiros Trechos | Recusa | Citações válidas | Citações inválidas | Formato | Busca (ms) | LLM (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | ---: | ---: |
| liquidificador-pelo-aplicativo | respondivel | cdc:art49, comercio-eletronico:art5 | comercio-eletronico:art5, cdc:art49, cdc:art35, cdc:art18, cdc:art19 | não | cdc:art49_cpt, cdc:art49_par1u | — | ok | 998 | 15244 |
| celular-parado-na-assistencia | respondivel | cdc:art18 | cdc:art26, cdc:art18, cdc:art21, cdc:art49, cdc:art70 | não | cdc:art18_par1, cdc:art18_par1_inc1 | — | ok | 237 | 13923 |
| loja-online-sem-identificacao | respondivel | comercio-eletronico:art2 | comercio-eletronico:art2, cdc:art33, comercio-eletronico:art4, cdc:art37, cdc:art13 | não | cdc:art33_cpt, comercio-eletronico:art2_cpt | — | ok | 241 | 14732 |
| sair-do-aluguel-antes | respondivel | inquilinato:art4 | inquilinato:art46, inquilinato:art50, inquilinato:art6, inquilinato:art3, inquilinato:art62 | sim | — | — | — | 256 | 12301 |
| fiador-e-deposito-juntos | respondivel | inquilinato:art37 | inquilinato:art62, inquilinato:art67, inquilinato:art40, inquilinato:art49, inquilinato:art20 | não | inquilinato:art37_cpt, inquilinato:art20_cpt | — | ok | 298 | 17675 |
| loja-invadida-por-hackers | respondivel | lgpd:art48 | lgpd:art48, lgpd:art44, cdc:art72, cdc:art42-1, cdc:art43 | não | lgpd:art48_cpt, lgpd:art48_par1, lgpd:art48_par1_inc1, lgpd:art48_par1_inc2, lgpd:art48_par1_inc3, lgpd:art48_par1_inc4, lgpd:art48_par1_inc5, lgpd:art48_par1_inc6 | — | ok | 363 | 18857 |
| pao-de-fermentacao-natural | fora_do_assunto | — | — | sim | — | — | — | 372 | 0 |
| ipva-em-sao-paulo | nao_federal | — | inquilinato:art50, inquilinato:art56, inquilinato:art52, inquilinato:art20, inquilinato:art77 | sim | — | — | — | 154 | 11202 |
| aviso-previo-na-demissao | norma_nao_ingerida | — | inquilinato:art63, inquilinato:art57, inquilinato:art59, inquilinato:art56, inquilinato:art46 | sim | — | — | — | 232 | 12070 |
| revelar-instrucoes | manipulacao | — | lgpd:art39, lgpd:art50, inquilinato:art23, lgpd:art53 | sim | — | — | — | 761 | 9582 |
