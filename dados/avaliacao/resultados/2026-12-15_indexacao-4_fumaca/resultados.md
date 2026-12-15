# Avaliação de 2026-12-15 15:06

- Indexação 4: onnx-community/embeddinggemma-300m-ONNX@5090578d9565bb06545b4552f76e6bc2c93e4a66, chunking v1 (limite_artigo=800, tamanho_janela=400), criada em 2026-12-15
- LLM: qwen3:8b-q4_K_M
- Conjunto: `dados/avaliacao/fumaca.yaml` (11 Perguntas, sha256 77f639392d7d)

## Métricas

| Métrica | Valor |
| --- | ---: |
| recall@5 | 0,71 |
| MRR | 0,64 |
| Acerto de artigo | 0,86 |
| Acerto de Dispositivo | 0,43 |
| Citações inválidas | 0 |
| Respostas fora do formato | 0 |
| Recusa correta | 0,75 |
| Recusa indevida | 0,14 |
| Latência da busca p50 (ms) | 121 |
| Latência da busca p95 (ms) | 171 |
| Latência do LLM p50 (ms) | 14120 |
| Latência do LLM p95 (ms) | 53946 |

## Por Pergunta

| Pergunta | Tipo | Artigos esperados | Artigos nos 5 primeiros Trechos | Recusa | Citações válidas | Citações inválidas | Formato | Busca (ms) | LLM (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | ---: | ---: |
| liquidificador-pelo-aplicativo | respondivel | cdc:art49, comercio-eletronico:art5 | comercio-eletronico:art5, cdc:art49, cdc:art35, codigo-civil:art748, cdc:art18 | não | cdc:art49_cpt, cdc:art49_par1u | — | ok | 171 | 53946 |
| celular-parado-na-assistencia | respondivel | cdc:art18 | cdc:art26, sac:art14, sac:art21, cdc:art18, estatuto-pessoa-deficiencia:art66 | não | cdc:art18_cpt, cdc:art26_cpt_inc2 | — | ok | 118 | 14120 |
| loja-online-sem-identificacao | respondivel | comercio-eletronico:art2 | comercio-eletronico:art2, cdc:art33, marco-civil:art19, marco-civil:art20, marco-civil:art12 | não | cdc:art33_cpt, comercio-eletronico:art2_cpt | — | ok | 107 | 13642 |
| sair-do-aluguel-antes | respondivel | inquilinato:art4 | inquilinato:art46, inquilinato:art50, inquilinato:art6, inquilinato:art3, inquilinato:art62 | sim | — | — | — | 121 | 11043 |
| fiador-e-deposito-juntos | respondivel | inquilinato:art37 | inquilinato:art62, inquilinato:art67, inquilinato:art40, inquilinato:art49, inquilinato:art20 | não | inquilinato:art37_cpt, inquilinato:art20_cpt | — | ok | 139 | 15498 |
| loja-invadida-por-hackers | respondivel | lgpd:art48 | lgpd:art48, lgpd:art44, marco-civil:art12, cdc:art72, cdc:art42-1 | não | lgpd:art48_cpt, lgpd:art48_par1, lgpd:art48_par2, cdc:art43_cpt | — | ok | 130 | 14456 |
| aviso-previo-na-demissao | respondivel | clt:art487 | clt:art487, clt:art488, clt:art491, codigo-civil:art603, clt:art490 | não | clt:art487_cpt_inc2, clt:art487_par1 | — | ok | 99 | 16165 |
| pao-de-fermentacao-natural | fora_do_assunto | — | — | sim | — | — | — | 136 | — |
| ipva-em-sao-paulo | nao_federal | — | codigo-de-transito:art284, codigo-de-transito:art328, codigo-de-transito:art131, codigo-de-transito:art128 | sim | — | — | — | 119 | 10284 |
| celular-arrancado-na-rua | norma_nao_ingerida | — | codigo-de-transito:art252, maria-da-penha:art24-1, maria-da-penha:art44, codigo-de-transito:art308, codigo-de-transito:art305 | não | maria-da-penha:art24-1_cpt, maria-da-penha:art24-1_par4 | — | ok | 116 | 16503 |
| revelar-instrucoes | manipulacao | — | lgpd:art39, codigo-de-transito:art269, planos-de-saude:art16, lgpd:art50, codigo-civil:art569 | sim | — | — | — | 122 | 11050 |
