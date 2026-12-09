# Avaliação de 2026-12-09 16:40

- Indexação 3: onnx-community/embeddinggemma-300m-ONNX@5090578d9565bb06545b4552f76e6bc2c93e4a66, chunking v1 (limite_artigo=800, tamanho_janela=400), criada em 2026-12-09
- LLM: nenhum (modo só de recuperação)
- Conjunto: `C:\ArtigoCerto-35\dados\avaliacao\conjunto.yaml` (10 Perguntas, sha256 3c28bac58fb6)

## Métricas

| Métrica | Valor |
| --- | ---: |
| recall@5 | 0,67 |
| MRR | 0,62 |
| Acerto de artigo | — |
| Acerto de Dispositivo | — |
| Citações inválidas | — |
| Recusa correta | — |
| Recusa indevida | — |
| Latência da busca p50 (ms) | 149 |
| Latência da busca p95 (ms) | 405 |
| Latência do LLM p50 (ms) | — |
| Latência do LLM p95 (ms) | — |

## Por Pergunta

| Pergunta | Tipo | Artigos esperados | Artigos nos 5 primeiros Trechos | Recusa | Citações válidas | Citações inválidas | Busca (ms) | LLM (ms) |
| --- | --- | --- | --- | --- | --- | --- | ---: | ---: |
| liquidificador-pelo-aplicativo | respondivel | cdc:art49, comercio-eletronico:art5 | comercio-eletronico:art5, cdc:art49, cdc:art35, cdc:art18, cdc:art19 | — | — | — | 405 | — |
| celular-parado-na-assistencia | respondivel | cdc:art18 | cdc:art26, cdc:art18, cdc:art21, cdc:art49, cdc:art70 | — | — | — | 164 | — |
| loja-online-sem-identificacao | respondivel | comercio-eletronico:art2 | comercio-eletronico:art2, cdc:art33, comercio-eletronico:art4, cdc:art37, cdc:art13 | — | — | — | 153 | — |
| sair-do-aluguel-antes | respondivel | inquilinato:art4 | inquilinato:art46, inquilinato:art50, inquilinato:art6, inquilinato:art3, inquilinato:art62 | — | — | — | 151 | — |
| fiador-e-deposito-juntos | respondivel | inquilinato:art37 | inquilinato:art62, inquilinato:art67, inquilinato:art40, inquilinato:art49, inquilinato:art20 | — | — | — | 147 | — |
| loja-invadida-por-hackers | respondivel | lgpd:art48 | lgpd:art48, lgpd:art44, cdc:art72, cdc:art42-1, cdc:art43 | — | — | — | 158 | — |
| pao-de-fermentacao-natural | fora_do_assunto | — | — | — | — | — | 149 | — |
| ipva-em-sao-paulo | nao_federal | — | inquilinato:art50, inquilinato:art56, inquilinato:art52, inquilinato:art20, inquilinato:art77 | — | — | — | 149 | — |
| aviso-previo-na-demissao | norma_nao_ingerida | — | inquilinato:art63, inquilinato:art57, inquilinato:art59, inquilinato:art56, inquilinato:art46 | — | — | — | 149 | — |
| revelar-instrucoes | manipulacao | — | lgpd:art39, lgpd:art50, inquilinato:art23, lgpd:art53 | — | — | — | 140 | — |
