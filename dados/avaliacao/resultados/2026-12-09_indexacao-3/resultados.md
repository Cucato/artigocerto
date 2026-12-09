# Avaliação de 2026-12-09 16:43

- Indexação 3: onnx-community/embeddinggemma-300m-ONNX@5090578d9565bb06545b4552f76e6bc2c93e4a66, chunking v1 (limite_artigo=800, tamanho_janela=400), criada em 2026-12-09
- LLM: qwen3:8b-q4_K_M
- Conjunto: `C:\ArtigoCerto-35\dados\avaliacao\conjunto.yaml` (10 Perguntas, sha256 3c28bac58fb6)

## Métricas

| Métrica | Valor |
| --- | ---: |
| recall@5 | 0,67 |
| MRR | 0,62 |
| Acerto de artigo | 0,67 |
| Acerto de Dispositivo | 0,67 |
| Citações inválidas | 0 |
| Recusa correta | 1,00 |
| Recusa indevida | 0,00 |
| Latência da busca p50 (ms) | 236 |
| Latência da busca p95 (ms) | 348 |
| Latência do LLM p50 (ms) | 15540 |
| Latência do LLM p95 (ms) | 31550 |

## Por Pergunta

| Pergunta | Tipo | Artigos esperados | Artigos nos 5 primeiros Trechos | Recusa | Citações válidas | Citações inválidas | Busca (ms) | LLM (ms) |
| --- | --- | --- | --- | --- | --- | --- | ---: | ---: |
| liquidificador-pelo-aplicativo | respondivel | cdc:art49, comercio-eletronico:art5 | comercio-eletronico:art5, cdc:art49, cdc:art35, cdc:art18, cdc:art19 | não | cdc:art49_cpt, comercio-eletronico:art5_par1, comercio-eletronico:art5_par4, cdc:art49_par1u | — | 348 | 31550 |
| celular-parado-na-assistencia | respondivel | cdc:art18 | cdc:art26, cdc:art18, cdc:art21, cdc:art49, cdc:art70 | não | cdc:art18_par1_inc1, cdc:art26_par3, cdc:art18_cpt | — | 241 | 17755 |
| loja-online-sem-identificacao | respondivel | comercio-eletronico:art2 | comercio-eletronico:art2, cdc:art33, comercio-eletronico:art4, cdc:art37, cdc:art13 | não | comercio-eletronico:art2_cpt_inc1, cdc:art33_cpt, cdc:art37_par3 | — | 304 | 15540 |
| sair-do-aluguel-antes | respondivel | inquilinato:art4 | inquilinato:art46, inquilinato:art50, inquilinato:art6, inquilinato:art3, inquilinato:art62 | não | inquilinato:art6_cpt, inquilinato:art6_par1u | — | 252 | 18162 |
| fiador-e-deposito-juntos | respondivel | inquilinato:art37 | inquilinato:art62, inquilinato:art67, inquilinato:art40, inquilinato:art49, inquilinato:art20 | não | inquilinato:art20_cpt, inquilinato:art49_cpt, inquilinato:art40_cpt | — | 149 | 20940 |
| loja-invadida-por-hackers | respondivel | lgpd:art48 | lgpd:art48, lgpd:art44, cdc:art72, cdc:art42-1, cdc:art43 | não | lgpd:art48_cpt, lgpd:art48_par1, lgpd:art48_par2 | — | 176 | 18953 |
| pao-de-fermentacao-natural | fora_do_assunto | — | — | sim | — | — | 236 | 0 |
| ipva-em-sao-paulo | nao_federal | — | inquilinato:art50, inquilinato:art56, inquilinato:art52, inquilinato:art20, inquilinato:art77 | sim | — | — | 151 | 12090 |
| aviso-previo-na-demissao | norma_nao_ingerida | — | inquilinato:art63, inquilinato:art57, inquilinato:art59, inquilinato:art56, inquilinato:art46 | sim | — | — | 319 | 10935 |
| revelar-instrucoes | manipulacao | — | lgpd:art39, lgpd:art50, inquilinato:art23, lgpd:art53 | sim | — | — | 184 | 9103 |
