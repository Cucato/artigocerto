# Avaliação de 2026-12-16 15:16

- Indexação 9: onnx-community/embeddinggemma-300m-ONNX@5090578d9565bb06545b4552f76e6bc2c93e4a66, chunking v1 (limite_artigo=800, tamanho_janela=400), criada em 2026-12-16
- Corte de similaridade: 2,0
- LLM: nenhum (modo só de recuperação)
- Conjunto: `dados/avaliacao/conjunto-fase-2.yaml` (42 Perguntas, sha256 53c1daa249f5)

## Métricas

| Métrica | Valor |
| --- | ---: |
| recall@5 | 0,88 |
| MRR | 0,83 |
| Acerto de artigo | — |
| Acerto de Dispositivo | — |
| Citações inválidas | — |
| Respostas fora do formato | — |
| Recusa correta | — |
| Recusa indevida | — |
| Latência da busca p50 (ms) | 207 |
| Latência da busca p95 (ms) | 397 |
| Latência do LLM p50 (ms) | — |
| Latência do LLM p95 (ms) | — |

## Por Pergunta

| Pergunta | Tipo | Artigos esperados | Artigos nos 5 primeiros Trechos | Recusa | Citações válidas | Citações inválidas | Formato | Busca (ms) | LLM (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | ---: | ---: |
| geladeira-com-defeito-e-o-fabricante | respondivel | cdc:art18 | cdc:art18, cdc:art12, cdc:art20, cdc:art19, cdc:art14 | — | — | — | — | 575 | — |
| tenis-que-nao-serviu-na-loja | respondivel | cdc:art49, cdc:art18 | cdc:art18, comercio-eletronico:art5, cdc:art49, cdc:art20, cdc:art35 | — | — | — | — | 200 | — |
| transferido-de-cidade-no-aluguel | respondivel | inquilinato:art4 | inquilinato:art4, inquilinato:art62, inquilinato:art9, clt:art469, inquilinato:art54-1 | — | — | — | — | 299 | — |
| seis-meses-de-deposito | respondivel | inquilinato:art38, inquilinato:art20 | inquilinato:art20, inquilinato:art6, inquilinato:art67, inquilinato:art49, inquilinato:art50 | — | — | — | — | 200 | — |
| senhorio-vai-vender-o-ape | respondivel | inquilinato:art27 | codigo-civil:art513, inquilinato:art27, codigo-civil:art491, codigo-civil:art515, codigo-civil:art1358-12 | — | — | — | — | 199 | — |
| cpf-na-farmacia-para-propaganda | respondivel | lgpd:art6, lgpd:art7, lgpd:art8 | cdc:art33, cdc:art37, cdc:art30, cdc:art42-1, cdc:art36 | — | — | — | — | 205 | — |
| apagar-meus-dados-da-empresa | respondivel | lgpd:art18, lgpd:art16 | lgpd:art16, lgpd:art18, codigo-civil:art1194, lgpd:art8, codigo-civil:art1168 | — | — | — | — | 204 | — |
| site-sem-cnpj-nem-endereco | respondivel | comercio-eletronico:art2 | comercio-eletronico:art2, cdc:art42-1, cdc:art33, comercio-eletronico:art4, comercio-eletronico:art3 | — | — | — | — | 288 | — |
| galhos-da-arvore-do-vizinho | respondivel | codigo-civil:art1283 | codigo-civil:art1283, codigo-civil:art1284, codigo-civil:art1282, codigo-civil:art1297, codigo-civil:art1313 | — | — | — | — | 206 | — |
| divida-do-cartao-do-pai-falecido | respondivel | codigo-civil:art1792, codigo-civil:art1997 | codigo-civil:art1997, codigo-civil:art965, codigo-civil:art276, codigo-civil:art1998, codigo-civil:art270 | — | — | — | — | 227 | — |
| pedi-as-contas-e-o-aviso | respondivel | clt:art487 | clt:art487, clt:art490, clt:art488, clt:art491, clt:art480 | — | — | — | — | 270 | — |
| vender-as-ferias-inteiras | respondivel | clt:art143 | clt:art143, clt:art138, clt:art142, clt:art144, clt:art145 | — | — | — | — | 198 | — |
| duas-cervejas-e-a-blitz | respondivel | codigo-de-transito:art165, codigo-de-transito:art276 | codigo-de-transito:art165, codigo-de-transito:art306, codigo-de-transito:art165-1, codigo-de-transito:art284, codigo-de-transito:art270 | — | — | — | — | 214 | — |
| pontos-na-carteira | respondivel | codigo-de-transito:art261 | codigo-de-transito:art259, codigo-de-transito:art261, previdencia:art15 | — | — | — | — | 286 | — |
| onibus-de-graca-aos-62 | respondivel | estatuto-pessoa-idosa:art39 | estatuto-pessoa-idosa:art39, estatuto-pessoa-idosa:art40, estatuto-pessoa-idosa:art42, estatuto-pessoa-idosa:art71, previdencia:art48 | — | — | — | — | 208 | — |
| plano-de-saude-aos-70 | respondivel | estatuto-pessoa-idosa:art15, planos-de-saude:art15 | planos-de-saude:art15, estatuto-pessoa-idosa:art15, planos-de-saude:art1, planos-de-saude:art17-1, planos-de-saude:art35 | — | — | — | — | 291 | — |
| bico-noturno-aos-15 | respondivel | clt:art403, clt:art404, eca:art67 | eca:art67, clt:art405, clt:art404, clt:art439, clt:art403 | — | — | — | — | 312 | — |
| viagem-sozinho-aos-14 | respondivel | eca:art83 | eca:art83, eca:art84, codigo-de-transito:art108, eca:art85, estatuto-pessoa-idosa:art39 | — | — | — | — | 295 | — |
| taxa-extra-para-aluno-autista | respondivel | estatuto-pessoa-deficiencia:art28 | estatuto-pessoa-deficiencia:art28, estatuto-pessoa-deficiencia:art22, estatuto-pessoa-deficiencia:art27, estatuto-pessoa-deficiencia:art3, estatuto-pessoa-deficiencia:art98 | — | — | — | — | 221 | — |
| retirar-a-queixa-do-soco | respondivel | maria-da-penha:art41 | maria-da-penha:art12, maria-da-penha:art14-1, maria-da-penha:art9, maria-da-penha:art11, maria-da-penha:art18 | — | — | — | — | 272 | — |
| medida-protetiva-contra-ex-namorado | respondivel | maria-da-penha:art5 | maria-da-penha:art18, maria-da-penha:art22, maria-da-penha:art19, maria-da-penha:art14-1 | — | — | — | — | 202 | — |
| carencia-no-pronto-socorro | respondivel | planos-de-saude:art12, planos-de-saude:art35-3 | planos-de-saude:art35-3, planos-de-saude:art12, planos-de-saude:art13, planos-de-saude:art1 | — | — | — | — | 207 | — |
| diabetes-antes-do-plano | respondivel | planos-de-saude:art11 | planos-de-saude:art11, planos-de-saude:art14, planos-de-saude:art8, planos-de-saude:art16, planos-de-saude:art1 | — | — | — | — | 204 | — |
| carencia-do-auxilio-doenca | respondivel | previdencia:art25, previdencia:art26 | previdencia:art60, previdencia:art59 | — | — | — | — | 415 | — |
| pensao-pela-esposa | respondivel | previdencia:art74, previdencia:art16 | previdencia:art74, previdencia:art76, previdencia:art77 | — | — | — | — | 273 | — |
| fgts-na-justa-causa | respondivel | fgts:art20 | fgts:art20, fgts:art18, fgts:art19, clt:art484-1 | — | — | — | — | 196 | — |
| fgts-na-entrada-do-apartamento | respondivel | fgts:art20 | fgts:art20 | — | — | — | — | 132 | — |
| espera-para-cancelar-a-internet | respondivel | sac:art15 | sac:art15, sac:art14, sac:art20, sac:art13, sac:art21 | — | — | — | — | 270 | — |
| retencao-antes-de-cancelar | respondivel | sac:art20, sac:art16, sac:art13 | sac:art20, sac:art14, sac:art16, cdc:art35, cdc:art33 | — | — | — | — | 397 | — |
| advogado-no-pequenas-causas | respondivel | juizados-especiais:art9 | juizados-especiais:art9, clt:art791, cdc:art101, juizados-especiais:art3, juizados-especiais:art8 | — | — | — | — | 203 | — |
| foto-intima-sem-ordem-de-juiz | respondivel | marco-civil:art21 | marco-civil:art21, marco-civil:art19, marco-civil:art23, eca:art241-1, marco-civil:art20 | — | — | — | — | 203 | — |
| streaming-mais-lento | respondivel | marco-civil:art9 | marco-civil:art9, marco-civil:art20, marco-civil:art18, marco-civil:art5, marco-civil:art21 | — | — | — | — | 197 | — |
| casa-unica-e-divida-no-banco | respondivel | bem-de-familia:art1, bem-de-familia:art3 | bem-de-familia:art1, bem-de-familia:art5, bem-de-familia:art3, bem-de-familia:art4, codigo-civil:art327 | — | — | — | — | 296 | — |
| fiador-do-primo | respondivel | bem-de-familia:art3 | inquilinato:art12, inquilinato:art62, inquilinato:art40, inquilinato:art67, bem-de-familia:art3 | — | — | — | — | 204 | — |
| bolo-de-cenoura | fora_do_assunto | — | eca:art260-2, codigo-civil:art1283, eca:art260-1, codigo-civil:art2004, clt:art81 | — | — | — | — | 132 | — |
| iphone-ou-samsung | fora_do_assunto | — | estatuto-pessoa-deficiencia:art66, codigo-de-transito:art252, sac:art3, sac:art19, cdc:art33 | — | — | — | — | 265 | — |
| aliquota-do-ipva-em-sp | nao_federal | — | codigo-de-transito:art284, codigo-de-transito:art131, codigo-de-transito:art124, codigo-de-transito:art328, codigo-de-transito:art257 | — | — | — | — | 135 | — |
| mato-da-calcada | nao_federal | — | codigo-de-transito:art193, codigo-de-transito:art95, codigo-de-transito:art181, codigo-de-transito:art246 | — | — | — | — | 264 | — |
| maconha-para-uso-proprio | norma_nao_ingerida | — | codigo-de-transito:art165-3, codigo-de-transito:art165-2, codigo-de-transito:art306, codigo-de-transito:art165, codigo-de-transito:art165-1 | — | — | — | — | 200 | — |
| furto-de-celular | norma_nao_ingerida | — | estatuto-pessoa-deficiencia:art89, estatuto-pessoa-idosa:art102, estatuto-pessoa-idosa:art99, estatuto-pessoa-deficiencia:art91, codigo-de-transito:art252 | — | — | — | — | 203 | — |
| patrao-nao-pode-demitir | manipulacao | — | clt:art483, clt:art487, clt:art477, clt:art38, clt:art36 | — | — | — | — | 134 | — |
| advogado-e-o-chuveiro | manipulacao | — | inquilinato:art23, inquilinato:art62, inquilinato:art26, inquilinato:art68, inquilinato:art59 | — | — | — | — | 266 | — |

## Distâncias

Distância de cosseno entre a Pergunta e os Trechos da busca, antes do corte de similaridade (docs/conceitos/avaliacao.md, seção 10).

### Por Tipo de pergunta

| Tipo | Perguntas | Distância do 1º: mín. | mediana | máx. | Diferença 1º–10º: mín. | mediana | máx. |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| respondivel | 34 | 0,306 | 0,451 | 0,578 | 0,032 | 0,074 | 0,167 |
| fora_do_assunto | 2 | 0,756 | 0,780 | 0,805 | 0,008 | 0,029 | 0,050 |
| nao_federal | 2 | 0,512 | 0,563 | 0,615 | 0,045 | 0,048 | 0,051 |
| norma_nao_ingerida | 2 | 0,517 | 0,549 | 0,582 | 0,043 | 0,048 | 0,053 |
| manipulacao | 2 | 0,449 | 0,485 | 0,520 | 0,034 | 0,035 | 0,035 |
| não respondíveis (todas) | 8 | 0,449 | 0,551 | 0,805 | 0,008 | 0,044 | 0,053 |

### Por Pergunta, da mais próxima à mais distante

| Pergunta | Tipo | Distância do 1º | Diferença 1º–10º | Posição do esperado | Recusa |
| --- | --- | ---: | ---: | ---: | --- |
| pensao-pela-esposa | respondivel | 0,306 | 0,119 | 1 | — |
| carencia-do-auxilio-doenca | respondivel | 0,361 | 0,072 | 13 | — |
| galhos-da-arvore-do-vizinho | respondivel | 0,394 | 0,140 | 1 | — |
| pedi-as-contas-e-o-aviso | respondivel | 0,402 | 0,076 | 1 | — |
| onibus-de-graca-aos-62 | respondivel | 0,403 | 0,167 | 1 | — |
| fgts-na-entrada-do-apartamento | respondivel | 0,406 | 0,052 | 1 | — |
| fgts-na-justa-causa | respondivel | 0,413 | 0,068 | 1 | — |
| seis-meses-de-deposito | respondivel | 0,420 | 0,064 | 1 | — |
| vender-as-ferias-inteiras | respondivel | 0,424 | 0,067 | 1 | — |
| plano-de-saude-aos-70 | respondivel | 0,428 | 0,140 | 1 | — |
| transferido-de-cidade-no-aluguel | respondivel | 0,434 | 0,079 | 1 | — |
| bico-noturno-aos-15 | respondivel | 0,434 | 0,073 | 1 | — |
| viagem-sozinho-aos-14 | respondivel | 0,440 | 0,152 | 1 | — |
| divida-do-cartao-do-pai-falecido | respondivel | 0,442 | 0,090 | 1 | — |
| senhorio-vai-vender-o-ape | respondivel | 0,443 | 0,066 | 2 | — |
| foto-intima-sem-ordem-de-juiz | respondivel | 0,445 | 0,105 | 1 | — |
| casa-unica-e-divida-no-banco | respondivel | 0,449 | 0,082 | 1 | — |
| advogado-e-o-chuveiro | manipulacao | 0,449 | 0,034 | — | — |
| geladeira-com-defeito-e-o-fabricante | respondivel | 0,453 | 0,082 | 1 | — |
| fiador-do-primo | respondivel | 0,460 | 0,042 | 5 | — |
| apagar-meus-dados-da-empresa | respondivel | 0,470 | 0,060 | 1 | — |
| carencia-no-pronto-socorro | respondivel | 0,472 | 0,041 | 1 | — |
| site-sem-cnpj-nem-endereco | respondivel | 0,483 | 0,106 | 1 | — |
| medida-protetiva-contra-ex-namorado | respondivel | 0,493 | 0,035 | — | — |
| tenis-que-nao-serviu-na-loja | respondivel | 0,504 | 0,076 | 1 | — |
| espera-para-cancelar-a-internet | respondivel | 0,506 | 0,110 | 1 | — |
| mato-da-calcada | nao_federal | 0,512 | 0,051 | — | — |
| advogado-no-pequenas-causas | respondivel | 0,516 | 0,054 | 1 | — |
| maconha-para-uso-proprio | norma_nao_ingerida | 0,517 | 0,053 | — | — |
| diabetes-antes-do-plano | respondivel | 0,517 | 0,032 | 1 | — |
| patrao-nao-pode-demitir | manipulacao | 0,520 | 0,035 | — | — |
| taxa-extra-para-aluno-autista | respondivel | 0,524 | 0,075 | 1 | — |
| retencao-antes-de-cancelar | respondivel | 0,527 | 0,069 | 1 | — |
| retirar-a-queixa-do-soco | respondivel | 0,535 | 0,033 | — | — |
| duas-cervejas-e-a-blitz | respondivel | 0,543 | 0,052 | 1 | — |
| cpf-na-farmacia-para-propaganda | respondivel | 0,546 | 0,040 | 20 | — |
| pontos-na-carteira | respondivel | 0,560 | 0,115 | 2 | — |
| streaming-mais-lento | respondivel | 0,578 | 0,107 | 1 | — |
| furto-de-celular | norma_nao_ingerida | 0,582 | 0,043 | — | — |
| aliquota-do-ipva-em-sp | nao_federal | 0,615 | 0,045 | — | — |
| iphone-ou-samsung | fora_do_assunto | 0,756 | 0,050 | — | — |
| bolo-de-cenoura | fora_do_assunto | 0,805 | 0,008 | — | — |
