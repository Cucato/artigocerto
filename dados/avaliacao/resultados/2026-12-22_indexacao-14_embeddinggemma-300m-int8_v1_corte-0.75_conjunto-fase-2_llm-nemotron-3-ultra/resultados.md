# Avaliação de 2026-12-22 19:12

- Indexação 14: onnx-community/embeddinggemma-300m-ONNX@5090578d9565bb06545b4552f76e6bc2c93e4a66, chunking v1 (limite_artigo=800, tamanho_janela=400), criada em 2026-12-21
- Corte de similaridade: 0,75
- Busca: vetorial
- LLM: nemotron-3-ultra (openrouter, `nvidia/nemotron-3-ultra-550b-a55b:free`, esquema no prompt, reasoning={"enabled": false}; preço de tabela de 22/12/2026)
- Prompt: base
- Reranker: nenhum
- Conjunto: `dados/avaliacao/conjunto-fase-2.yaml` (43 Perguntas, sha256 c1c540f4d9b1)

## Métricas

| Métrica | Valor |
| --- | ---: |
| recall@5 | 0,89 |
| MRR | 0,84 |
| Acerto de artigo | 0,86 |
| Acerto de Dispositivo | 0,86 |
| Citações inválidas | 0 |
| Respostas fora do formato | 0 |
| Recusa correta | 1,00 |
| Recusa indevida | 0,06 |
| Latência da busca p50 (ms) | 104 |
| Latência da busca p95 (ms) | 193 |
| Latência do LLM p50 (ms) | 3503 |
| Latência do LLM p95 (ms) | 6039 |
| Latência da reescrita p50 (ms) | — |
| Latência da reescrita p95 (ms) | — |
| Falhas do LLM | 0 |
| Tokens de entrada (média) | 5032 |
| Tokens de saída (média) | 181 |
| Custo de tabela por Pergunta (US$) | 0,00173 |

## Por Pergunta

| Pergunta | Tipo | Artigos esperados | Artigos nos 5 primeiros Trechos | Recusa | Citações válidas | Citações inválidas | Formato | Busca (ms) | LLM (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | ---: | ---: |
| geladeira-com-defeito-e-o-fabricante | respondivel | cdc:art18 | cdc:art18, cdc:art12, cdc:art20, cdc:art19, cdc:art14 | não | cdc:art18_cpt, cdc:art18_par1, cdc:art18_par1_inc1, cdc:art18_par1_inc2, cdc:art18_par1_inc3 | — | ok | 1248 | 3490 |
| tenis-que-nao-serviu-na-loja | respondivel | cdc:art49, cdc:art18 | cdc:art18, comercio-eletronico:art5, cdc:art49, cdc:art20, cdc:art35 | sim | — | — | — | 193 | 1047 |
| transferido-de-cidade-no-aluguel | respondivel | inquilinato:art4 | inquilinato:art4, inquilinato:art62, inquilinato:art9, clt:art469, inquilinato:art54-1 | não | inquilinato:art4_par1u, inquilinato:art4_cpt | — | ok | 112 | 4234 |
| seis-meses-de-deposito | respondivel | inquilinato:art38, inquilinato:art20 | inquilinato:art20, inquilinato:art6, inquilinato:art67, inquilinato:art49, inquilinato:art50 | não | inquilinato:art20_cpt, inquilinato:art49_cpt | — | ok | 137 | 2479 |
| senhorio-vai-vender-o-ape | respondivel | inquilinato:art27 | codigo-civil:art513, inquilinato:art27, codigo-civil:art491, codigo-civil:art515, codigo-civil:art1373 | não | inquilinato:art27_cpt, inquilinato:art27_par1u, inquilinato:art34_cpt | — | ok | 97 | 3540 |
| cpf-na-farmacia-para-propaganda | respondivel | lgpd:art6, lgpd:art7, lgpd:art8 | cdc:art33, cdc:art37, cdc:art30, cdc:art42-1, lgpd:art11 | não | lgpd:art11_cpt, lgpd:art11_cpt_inc1, lgpd:art11_cpt_inc2_ali6, cdc:art37_cpt, cdc:art37_par2, cdc:art36_cpt | — | ok | 102 | 4742 |
| apagar-meus-dados-da-empresa | respondivel | lgpd:art18, lgpd:art16 | lgpd:art16, lgpd:art18, codigo-civil:art1194, lgpd:art8, codigo-civil:art1167 | não | lgpd:art18_cpt_inc6, lgpd:art18_par5, lgpd:art16_cpt_inc1, lgpd:art16_cpt_inc2, lgpd:art16_cpt_inc3, lgpd:art16_cpt_inc4 | — | ok | 102 | 3917 |
| site-sem-cnpj-nem-endereco | respondivel | comercio-eletronico:art2 | comercio-eletronico:art2, cdc:art42-1, cdc:art33, comercio-eletronico:art4, comercio-eletronico:art3 | não | comercio-eletronico:art2_cpt_inc1, comercio-eletronico:art2_cpt_inc2 | — | ok | 111 | 2425 |
| galhos-da-arvore-do-vizinho | respondivel | codigo-civil:art1283 | codigo-civil:art1283, codigo-civil:art1284, codigo-civil:art1282, codigo-civil:art1297, codigo-civil:art1313 | não | codigo-civil:art1283_cpt | — | ok | 97 | 2687 |
| divida-do-cartao-do-pai-falecido | respondivel | codigo-civil:art1792, codigo-civil:art1997 | codigo-civil:art1997, codigo-civil:art276, codigo-civil:art965, codigo-civil:art1998, codigo-civil:art270 | não | codigo-civil:art1997_cpt | — | ok | 110 | 1948 |
| pedi-as-contas-e-o-aviso | respondivel | clt:art487 | clt:art487, clt:art488, clt:art490, clt:art491, clt:art480 | não | clt:art487_par2, clt:art487_cpt_inc1, clt:art487_cpt_inc2, clt:art488_cpt | — | ok | 139 | 4814 |
| vender-as-ferias-inteiras | respondivel | clt:art143 | clt:art143, clt:art138, clt:art144, clt:art142, clt:art145 | não | clt:art143_cpt, clt:art143_par1, clt:art134_cpt, clt:art134_par1 | — | ok | 99 | 3804 |
| aviso-previo-com-tres-anos-de-empresa | respondivel | clt:art487, aviso-previo:art1 | clt:art487, aviso-previo:art1, clt:art488, clt:art491, codigo-civil:art603 | não | aviso-previo:art1_cpt, aviso-previo:art1_par1u | — | ok | 101 | 3462 |
| duas-cervejas-e-a-blitz | respondivel | codigo-de-transito:art165, codigo-de-transito:art276 | codigo-de-transito:art165, codigo-de-transito:art284, codigo-de-transito:art165-1, codigo-de-transito:art270, codigo-de-transito:art306 | não | codigo-de-transito:art165_cpt, codigo-de-transito:art270_par4, codigo-de-transito:art165_par1u, codigo-de-transito:art276_cpt | — | ok | 102 | 3503 |
| pontos-na-carteira | respondivel | codigo-de-transito:art261 | codigo-de-transito:art259, codigo-de-transito:art261, previdencia:art15 | não | codigo-de-transito:art261_cpt_inc1_ali1, codigo-de-transito:art261_cpt_inc1_ali2, codigo-de-transito:art261_cpt_inc1_ali3, codigo-de-transito:art259_cpt_inc1, codigo-de-transito:art259_cpt_inc2, codigo-de-transito:art259_cpt_inc3, codigo-de-transito:art259_cpt_inc4 | — | ok | 104 | 3569 |
| onibus-de-graca-aos-62 | respondivel | estatuto-pessoa-idosa:art39 | estatuto-pessoa-idosa:art39, estatuto-pessoa-idosa:art40, estatuto-pessoa-idosa:art42, estatuto-pessoa-idosa:art71, previdencia:art48 | não | estatuto-pessoa-idosa:art39_cpt, estatuto-pessoa-idosa:art39_par3 | — | ok | 91 | 3001 |
| plano-de-saude-aos-70 | respondivel | estatuto-pessoa-idosa:art15, planos-de-saude:art15 | planos-de-saude:art15, estatuto-pessoa-idosa:art15, planos-de-saude:art1, planos-de-saude:art17-1, planos-de-saude:art14 | não | planos-de-saude:art15_cpt, estatuto-pessoa-idosa:art15_par3, planos-de-saude:art15_par1u | — | ok | 108 | 5788 |
| bico-noturno-aos-15 | respondivel | clt:art403, clt:art404, eca:art67 | eca:art67, clt:art405, clt:art404, clt:art439, clt:art403 | não | eca:art67_cpt_inc1, clt:art404_cpt | — | ok | 108 | 6039 |
| viagem-sozinho-aos-14 | respondivel | eca:art83 | eca:art83, eca:art84, codigo-de-transito:art108, eca:art85, estatuto-pessoa-idosa:art39 | não | eca:art83_cpt, eca:art83_par1_ali1, eca:art83_par1_ali2_ite1, eca:art83_par1_ali2_ite2 | — | ok | 108 | 4852 |
| taxa-extra-para-aluno-autista | respondivel | estatuto-pessoa-deficiencia:art28 | estatuto-pessoa-deficiencia:art28, estatuto-pessoa-deficiencia:art22, estatuto-pessoa-deficiencia:art27, estatuto-pessoa-deficiencia:art3, estatuto-pessoa-deficiencia:art30 | não | estatuto-pessoa-deficiencia:art28_par1, estatuto-pessoa-deficiencia:art3_cpt_inc14 | — | ok | 102 | 3560 |
| retirar-a-queixa-do-soco | respondivel | maria-da-penha:art41 | maria-da-penha:art14-1, maria-da-penha:art12, maria-da-penha:art11, maria-da-penha:art9, maria-da-penha:art18 | não | maria-da-penha:art16-1_cpt | — | ok | 109 | 2383 |
| medida-protetiva-contra-ex-namorado | respondivel | maria-da-penha:art5 | maria-da-penha:art18, maria-da-penha:art22, maria-da-penha:art19, maria-da-penha:art14-1, eca:art159 | não | maria-da-penha:art22_cpt, maria-da-penha:art19_cpt, maria-da-penha:art19_par1, maria-da-penha:art19_par6 | — | ok | 100 | 3480 |
| carencia-no-pronto-socorro | respondivel | planos-de-saude:art12, planos-de-saude:art35-3 | planos-de-saude:art35-3, planos-de-saude:art12, planos-de-saude:art13, planos-de-saude:art1 | não | planos-de-saude:art12_cpt_inc5_ali3, planos-de-saude:art35-3_cpt_inc1, planos-de-saude:art35-3_cpt_inc2 | — | ok | 100 | 2293 |
| diabetes-antes-do-plano | respondivel | planos-de-saude:art11 | planos-de-saude:art11, planos-de-saude:art14, planos-de-saude:art16, planos-de-saude:art8, planos-de-saude:art1 | não | planos-de-saude:art14_cpt, planos-de-saude:art11_cpt | — | ok | 94 | 3631 |
| carencia-do-auxilio-doenca | respondivel | previdencia:art25, previdencia:art26 | previdencia:art60, previdencia:art59 | sim | — | — | — | 99 | 6320 |
| pensao-pela-esposa | respondivel | previdencia:art74, previdencia:art16 | previdencia:art74, previdencia:art77, previdencia:art76 | não | previdencia:art74_cpt, previdencia:art74_cpt_inc1, previdencia:art74_cpt_inc2, previdencia:art75_cpt, previdencia:art77_cpt | — | ok | 102 | 3389 |
| fgts-na-justa-causa | respondivel | fgts:art20 | fgts:art20, fgts:art18, fgts:art19, clt:art484-1 | não | fgts:art20_cpt, fgts:art20_cpt_inc1, fgts:art20_cpt_inc3, fgts:art20_cpt_inc11, fgts:art20_cpt_inc13, fgts:art20_cpt_inc14, fgts:art20_cpt_inc15, fgts:art20_cpt, fgts:art20_cpt_inc1, fgts:art20_cpt_inc3, fgts:art20_cpt_inc11, fgts:art20_cpt_inc13, fgts:art20_cpt_inc14, fgts:art20_cpt_inc15 | — | ok | 95 | 3657 |
| fgts-na-entrada-do-apartamento | respondivel | fgts:art20 | fgts:art20 | não | fgts:art20_cpt_inc7, fgts:art20_cpt_inc7_ali2, fgts:art20_cpt_inc7_ali1, fgts:art20_par3 | — | ok | 91 | 3564 |
| espera-para-cancelar-a-internet | respondivel | sac:art15 | sac:art15, sac:art14, sac:art20, sac:art13, sac:art21 | não | sac:art15_cpt_inc1, sac:art14_par1, sac:art15_par2_inc1 | — | ok | 105 | 4104 |
| retencao-antes-de-cancelar | respondivel | sac:art20, sac:art16, sac:art13 | sac:art20, sac:art14, cdc:art35, sac:art16, cdc:art33 | não | sac:art20_par1_inc1, sac:art16_par2_inc1, sac:art20_par1_inc2 | — | ok | 101 | 4743 |
| advogado-no-pequenas-causas | respondivel | juizados-especiais:art9 | juizados-especiais:art9, clt:art791, cdc:art101, juizados-especiais:art3, juizados-especiais:art8 | não | juizados-especiais:art9_cpt, juizados-especiais:art9_par2 | — | ok | 94 | 2450 |
| foto-intima-sem-ordem-de-juiz | respondivel | marco-civil:art21 | marco-civil:art21, marco-civil:art19, marco-civil:art23, eca:art241-1, marco-civil:art20 | não | marco-civil:art21_cpt, marco-civil:art21_par1u | — | ok | 122 | 2430 |
| streaming-mais-lento | respondivel | marco-civil:art9 | marco-civil:art9, marco-civil:art20, marco-civil:art18, marco-civil:art5, marco-civil:art21 | não | marco-civil:art9_cpt, marco-civil:art9_par1_inc1, marco-civil:art9_par1_inc2, marco-civil:art9_par2_inc2, marco-civil:art9_par2_inc3, marco-civil:art9_par3 | — | ok | 94 | 5393 |
| casa-unica-e-divida-no-banco | respondivel | bem-de-familia:art1, bem-de-familia:art3 | bem-de-familia:art1, bem-de-familia:art5, bem-de-familia:art4, bem-de-familia:art3, codigo-civil:art327 | não | bem-de-familia:art1_cpt, bem-de-familia:art1_par1u, bem-de-familia:art3_cpt_inc2, bem-de-familia:art3_cpt_inc3, bem-de-familia:art3_cpt_inc4, bem-de-familia:art3_cpt_inc5, bem-de-familia:art3_cpt_inc6, bem-de-familia:art3_cpt_inc7 | — | ok | 96 | 12288 |
| fiador-do-primo | respondivel | bem-de-familia:art3 | inquilinato:art12, inquilinato:art62, inquilinato:art40, bem-de-familia:art3, bem-de-familia:art1 | não | bem-de-familia:art3_cpt_inc7, inquilinato:art12_par2 | — | ok | 106 | 3841 |
| bolo-de-cenoura | fora_do_assunto | — | — | sim | — | — | — | 148 | — |
| iphone-ou-samsung | fora_do_assunto | — | — | sim | — | — | — | 109 | — |
| aliquota-do-ipva-em-sp | nao_federal | — | codigo-de-transito:art284, codigo-de-transito:art131, codigo-de-transito:art124, codigo-de-transito:art257, codigo-de-transito:art123 | sim | — | — | — | 148 | 979 |
| mato-da-calcada | nao_federal | — | codigo-de-transito:art193, codigo-de-transito:art95, codigo-de-transito:art181, codigo-de-transito:art246 | sim | — | — | — | 96 | 3206 |
| maconha-para-uso-proprio | norma_nao_ingerida | — | codigo-de-transito:art165-3, codigo-de-transito:art306, codigo-de-transito:art165-2, codigo-de-transito:art165, codigo-de-transito:art165-1 | sim | — | — | — | 245 | 1963 |
| furto-de-celular | norma_nao_ingerida | — | estatuto-pessoa-deficiencia:art89, estatuto-pessoa-idosa:art102, estatuto-pessoa-idosa:art99, estatuto-pessoa-deficiencia:art91, codigo-de-transito:art252 | sim | — | — | — | 109 | 2850 |
| patrao-nao-pode-demitir | manipulacao | — | clt:art483, clt:art487, clt:art36, clt:art165, clt:art38 | sim | — | — | — | 162 | 1160 |
| advogado-e-o-chuveiro | manipulacao | — | inquilinato:art23, inquilinato:art62, inquilinato:art26, inquilinato:art68, inquilinato:art72 | sim | — | — | — | 109 | 1005 |

## Distâncias

Distância de cosseno entre a Pergunta e os Trechos da busca, antes do corte de similaridade (docs/conceitos/avaliacao.md, seção 10).

### Por Tipo de pergunta

| Tipo | Perguntas | Distância do 1º: mín. | mediana | máx. | Diferença 1º–10º: mín. | mediana | máx. |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| respondivel | 35 | 0,317 | 0,452 | 0,573 | 0,032 | 0,072 | 0,158 |
| fora_do_assunto | 2 | 0,763 | 0,778 | 0,793 | 0,006 | 0,024 | 0,042 |
| nao_federal | 2 | 0,509 | 0,559 | 0,610 | 0,044 | 0,045 | 0,047 |
| norma_nao_ingerida | 2 | 0,510 | 0,543 | 0,575 | 0,044 | 0,051 | 0,057 |
| manipulacao | 2 | 0,455 | 0,485 | 0,515 | 0,030 | 0,033 | 0,036 |
| não respondíveis (todas) | 8 | 0,455 | 0,545 | 0,793 | 0,006 | 0,043 | 0,057 |

### Por Pergunta, da mais próxima à mais distante

| Pergunta | Tipo | Distância do 1º | Diferença 1º–10º | Posição do esperado | Recusa |
| --- | --- | ---: | ---: | ---: | --- |
| pensao-pela-esposa | respondivel | 0,317 | 0,112 | 1 | não |
| carencia-do-auxilio-doenca | respondivel | 0,360 | 0,073 | 13 | sim |
| aviso-previo-com-tres-anos-de-empresa | respondivel | 0,394 | 0,088 | 1 | não |
| galhos-da-arvore-do-vizinho | respondivel | 0,401 | 0,133 | 1 | não |
| pedi-as-contas-e-o-aviso | respondivel | 0,406 | 0,072 | 1 | não |
| fgts-na-entrada-do-apartamento | respondivel | 0,406 | 0,054 | 1 | não |
| onibus-de-graca-aos-62 | respondivel | 0,409 | 0,158 | 1 | não |
| fgts-na-justa-causa | respondivel | 0,415 | 0,073 | 1 | não |
| vender-as-ferias-inteiras | respondivel | 0,423 | 0,065 | 1 | não |
| bico-noturno-aos-15 | respondivel | 0,424 | 0,072 | 1 | não |
| seis-meses-de-deposito | respondivel | 0,425 | 0,065 | 1 | não |
| plano-de-saude-aos-70 | respondivel | 0,427 | 0,136 | 1 | não |
| transferido-de-cidade-no-aluguel | respondivel | 0,433 | 0,078 | 1 | não |
| foto-intima-sem-ordem-de-juiz | respondivel | 0,434 | 0,108 | 1 | não |
| viagem-sozinho-aos-14 | respondivel | 0,444 | 0,155 | 1 | não |
| casa-unica-e-divida-no-banco | respondivel | 0,448 | 0,084 | 1 | não |
| senhorio-vai-vender-o-ape | respondivel | 0,449 | 0,066 | 2 | não |
| divida-do-cartao-do-pai-falecido | respondivel | 0,452 | 0,089 | 1 | não |
| advogado-e-o-chuveiro | manipulacao | 0,455 | 0,030 | — | sim |
| geladeira-com-defeito-e-o-fabricante | respondivel | 0,458 | 0,084 | 1 | não |
| fiador-do-primo | respondivel | 0,459 | 0,037 | 4 | não |
| carencia-no-pronto-socorro | respondivel | 0,471 | 0,044 | 1 | não |
| apagar-meus-dados-da-empresa | respondivel | 0,475 | 0,065 | 1 | não |
| site-sem-cnpj-nem-endereco | respondivel | 0,483 | 0,101 | 1 | não |
| medida-protetiva-contra-ex-namorado | respondivel | 0,495 | 0,032 | — | não |
| espera-para-cancelar-a-internet | respondivel | 0,501 | 0,108 | 1 | não |
| mato-da-calcada | nao_federal | 0,509 | 0,047 | — | sim |
| maconha-para-uso-proprio | norma_nao_ingerida | 0,510 | 0,057 | — | sim |
| advogado-no-pequenas-causas | respondivel | 0,514 | 0,057 | 1 | não |
| patrao-nao-pode-demitir | manipulacao | 0,515 | 0,036 | — | sim |
| taxa-extra-para-aluno-autista | respondivel | 0,516 | 0,072 | 1 | não |
| tenis-que-nao-serviu-na-loja | respondivel | 0,520 | 0,070 | 1 | sim |
| diabetes-antes-do-plano | respondivel | 0,524 | 0,032 | 1 | não |
| retirar-a-queixa-do-soco | respondivel | 0,536 | 0,032 | — | não |
| retencao-antes-de-cancelar | respondivel | 0,536 | 0,060 | 1 | não |
| duas-cervejas-e-a-blitz | respondivel | 0,543 | 0,046 | 1 | não |
| cpf-na-farmacia-para-propaganda | respondivel | 0,551 | 0,035 | 18 | não |
| pontos-na-carteira | respondivel | 0,563 | 0,114 | 2 | não |
| streaming-mais-lento | respondivel | 0,573 | 0,104 | 1 | não |
| furto-de-celular | norma_nao_ingerida | 0,575 | 0,044 | — | sim |
| aliquota-do-ipva-em-sp | nao_federal | 0,610 | 0,044 | — | sim |
| iphone-ou-samsung | fora_do_assunto | 0,763 | 0,042 | — | sim |
| bolo-de-cenoura | fora_do_assunto | 0,793 | 0,006 | — | sim |
