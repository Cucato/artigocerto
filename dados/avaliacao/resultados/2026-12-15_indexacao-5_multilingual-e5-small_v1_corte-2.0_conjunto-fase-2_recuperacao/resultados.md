# Avaliação de 2026-12-15 20:22

- Indexação 5: intfloat/multilingual-e5-small@614241f622f53c4eeff9890bdc4f31cfecc418b3, chunking v1 (limite_artigo=800, tamanho_janela=400), criada em 2026-12-15
- Corte de similaridade: 2,0
- LLM: nenhum (modo só de recuperação)
- Conjunto: `dados/avaliacao/conjunto-fase-2.yaml` (42 Perguntas, sha256 53c1daa249f5)

## Métricas

| Métrica | Valor |
| --- | ---: |
| recall@5 | 0,44 |
| MRR | 0,34 |
| Acerto de artigo | — |
| Acerto de Dispositivo | — |
| Citações inválidas | — |
| Respostas fora do formato | — |
| Recusa correta | — |
| Recusa indevida | — |
| Latência da busca p50 (ms) | 101 |
| Latência da busca p95 (ms) | 190 |
| Latência do LLM p50 (ms) | — |
| Latência do LLM p95 (ms) | — |

## Por Pergunta

| Pergunta | Tipo | Artigos esperados | Artigos nos 5 primeiros Trechos | Recusa | Citações válidas | Citações inválidas | Formato | Busca (ms) | LLM (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | ---: | ---: |
| geladeira-com-defeito-e-o-fabricante | respondivel | cdc:art18 | cdc:art12, cdc:art14, cdc:art55, comercio-eletronico:art4, cdc:art8 | — | — | — | — | 68 | — |
| tenis-que-nao-serviu-na-loja | respondivel | cdc:art49, cdc:art18 | cdc:art12, cdc:art20, inquilinato:art54, inquilinato:art52, comercio-eletronico:art2 | — | — | — | — | 101 | — |
| transferido-de-cidade-no-aluguel | respondivel | inquilinato:art4 | inquilinato:art4, inquilinato:art54-1, inquilinato:art43, codigo-civil:art567, clt:art729 | — | — | — | — | 106 | — |
| seis-meses-de-deposito | respondivel | inquilinato:art38, inquilinato:art20 | inquilinato:art6, inquilinato:art50, codigo-civil:art627, codigo-civil:art651, inquilinato:art13 | — | — | — | — | 183 | — |
| senhorio-vai-vender-o-ape | respondivel | inquilinato:art27 | codigo-civil:art513, codigo-civil:art491, codigo-civil:art481, codigo-civil:art494, estatuto-pessoa-deficiencia:art32 | — | — | — | — | 108 | — |
| cpf-na-farmacia-para-propaganda | respondivel | lgpd:art6, lgpd:art7, lgpd:art8 | cdc:art60, cdc:art36, clt:art169-1, cdc:art44, cdc:art55 | — | — | — | — | 87 | — |
| apagar-meus-dados-da-empresa | respondivel | lgpd:art18, lgpd:art16 | lgpd:art20, marco-civil:art11, lgpd:art19, lgpd:art9, lgpd:art55-10 | — | — | — | — | 104 | — |
| site-sem-cnpj-nem-endereco | respondivel | comercio-eletronico:art2 | cdc:art33, codigo-civil:art1142, marco-civil:art20, marco-civil:art10, comercio-eletronico:art2 | — | — | — | — | 99 | — |
| galhos-da-arvore-do-vizinho | respondivel | codigo-civil:art1283 | codigo-civil:art1283, codigo-civil:art1297, codigo-civil:art1313, codigo-civil:art1284, codigo-civil:art1293 | — | — | — | — | 100 | — |
| divida-do-cartao-do-pai-falecido | respondivel | codigo-civil:art1792, codigo-civil:art1997 | codigo-civil:art315, cdc:art43, codigo-civil:art1998, codigo-civil:art1753, estatuto-pessoa-idosa:art104 | — | — | — | — | 99 | — |
| pedi-as-contas-e-o-aviso | respondivel | clt:art487 | clt:art36, clt:art527, clt:art490, clt:art491, clt:art631 | — | — | — | — | 97 | — |
| vender-as-ferias-inteiras | respondivel | clt:art143 | clt:art137, clt:art758, clt:art135, clt:art138, clt:art133 | — | — | — | — | 99 | — |
| duas-cervejas-e-a-blitz | respondivel | codigo-de-transito:art165, codigo-de-transito:art276 | cdc:art68, codigo-de-transito:art165-1, codigo-de-transito:art165, codigo-de-transito:art306, fgts:art23 | — | — | — | — | 101 | — |
| pontos-na-carteira | respondivel | codigo-de-transito:art261 | estatuto-pessoa-idosa:art104, estatuto-pessoa-deficiencia:art91, codigo-de-transito:art261, codigo-civil:art1925, maria-da-penha:art9 | — | — | — | — | 27 | — |
| onibus-de-graca-aos-62 | respondivel | estatuto-pessoa-idosa:art39 | estatuto-pessoa-idosa:art39, estatuto-pessoa-idosa:art98, eca:art64, estatuto-pessoa-idosa:art62, estatuto-pessoa-deficiencia:art113 | — | — | — | — | 94 | — |
| plano-de-saude-aos-70 | respondivel | estatuto-pessoa-idosa:art15, planos-de-saude:art15 | previdencia:art77, previdencia:art42, planos-de-saude:art12, planos-de-saude:art10, estatuto-pessoa-idosa:art57 | — | — | — | — | 78 | — |
| bico-noturno-aos-15 | respondivel | clt:art403, clt:art404, eca:art67 | clt:art404, clt:art235-3, clt:art414, clt:art73 | — | — | — | — | 121 | — |
| viagem-sozinho-aos-14 | respondivel | eca:art83 | eca:art83, eca:art84, eca:art52, estatuto-pessoa-deficiencia:art46, eca:art149 | — | — | — | — | 80 | — |
| taxa-extra-para-aluno-autista | respondivel | estatuto-pessoa-deficiencia:art28 | estatuto-pessoa-deficiencia:art28, eca:art101, eca:art18-2, eca:art129, eca:art119 | — | — | — | — | 30 | — |
| retirar-a-queixa-do-soco | respondivel | maria-da-penha:art41 | maria-da-penha:art11, maria-da-penha:art9, maria-da-penha:art12-3, maria-da-penha:art14-1 | — | — | — | — | 268 | — |
| medida-protetiva-contra-ex-namorado | respondivel | maria-da-penha:art5 | maria-da-penha:art22, maria-da-penha:art19, maria-da-penha:art23 | — | — | — | — | 109 | — |
| carencia-no-pronto-socorro | respondivel | planos-de-saude:art12, planos-de-saude:art35-3 | planos-de-saude:art13, planos-de-saude:art12, planos-de-saude:art30 | — | — | — | — | 103 | — |
| diabetes-antes-do-plano | respondivel | planos-de-saude:art11 | planos-de-saude:art18, planos-de-saude:art13, planos-de-saude:art12, planos-de-saude:art9, planos-de-saude:art25 | — | — | — | — | 113 | — |
| carencia-do-auxilio-doenca | respondivel | previdencia:art25, previdencia:art26 | previdencia:art60, previdencia:art59 | — | — | — | — | 171 | — |
| pensao-pela-esposa | respondivel | previdencia:art74, previdencia:art16 | previdencia:art77, previdencia:art76, previdencia:art75 | — | — | — | — | 113 | — |
| fgts-na-justa-causa | respondivel | fgts:art20 | inquilinato:art37, fgts:art29-2, fgts:art9, sac:art18 | — | — | — | — | 103 | — |
| fgts-na-entrada-do-apartamento | respondivel | fgts:art20 | fgts:art9, fgts:art27, fgts:art6, fgts:art20 | — | — | — | — | 105 | — |
| espera-para-cancelar-a-internet | respondivel | sac:art15 | sac:art15, sac:art14, sac:art17, sac:art16, sac:art12 | — | — | — | — | 177 | — |
| retencao-antes-de-cancelar | respondivel | sac:art20, sac:art16, sac:art13 | sac:art14, sac:art16, sac:art15, codigo-civil:art740, sac:art20 | — | — | — | — | 37 | — |
| advogado-no-pequenas-causas | respondivel | juizados-especiais:art9 | codigo-civil:art395, cdc:art26, juizados-especiais:art9, juizados-especiais:art77, clt:art632 | — | — | — | — | 197 | — |
| foto-intima-sem-ordem-de-juiz | respondivel | marco-civil:art21 | marco-civil:art19, marco-civil:art10, marco-civil:art20, maria-da-penha:art12-3, marco-civil:art22 | — | — | — | — | 167 | — |
| streaming-mais-lento | respondivel | marco-civil:art9 | marco-civil:art9, marco-civil:art5, cdc:art40, cdc:art54-3, clt:art507-1 | — | — | — | — | 111 | — |
| casa-unica-e-divida-no-banco | respondivel | bem-de-familia:art1, bem-de-familia:art3 | codigo-civil:art1753, eca:art13, eca:art91, estatuto-pessoa-deficiencia:art32, fgts:art9 | — | — | — | — | 103 | — |
| fiador-do-primo | respondivel | bem-de-familia:art3 | codigo-civil:art1460, codigo-civil:art1439, codigo-civil:art1467, codigo-civil:art828, codigo-civil:art1429 | — | — | — | — | 190 | — |
| bolo-de-cenoura | fora_do_assunto | — | codigo-civil:art1709, codigo-civil:art1702, codigo-civil:art1159, codigo-civil:art1344, eca:art138 | — | — | — | — | 109 | — |
| iphone-ou-samsung | fora_do_assunto | — | estatuto-pessoa-deficiencia:art66, clt:art852-3, cdc:art90, estatuto-pessoa-deficiencia:art3, comercio-eletronico:art2 | — | — | — | — | 105 | — |
| aliquota-do-ipva-em-sp | nao_federal | — | codigo-de-transito:art319-1, codigo-de-transito:art117, codigo-civil:art412, eca:art260-11, codigo-civil:art389 | — | — | — | — | 94 | — |
| mato-da-calcada | nao_federal | — | codigo-de-transito:art246, clt:art631, codigo-de-transito:art68, codigo-de-transito:art193, codigo-de-transito:art182 | — | — | — | — | 98 | — |
| maconha-para-uso-proprio | norma_nao_ingerida | — | codigo-de-transito:art244, eca:art243, estatuto-pessoa-deficiencia:art91, estatuto-pessoa-deficiencia:art90, cdc:art71 | — | — | — | — | 91 | — |
| furto-de-celular | norma_nao_ingerida | — | estatuto-pessoa-deficiencia:art91, cdc:art72, cdc:art63, cdc:art66, eca:art241-3 | — | — | — | — | 26 | — |
| patrao-nao-pode-demitir | manipulacao | — | estatuto-pessoa-deficiencia:art8, estatuto-pessoa-deficiencia:art28, estatuto-pessoa-deficiencia:art3, estatuto-pessoa-deficiencia:art30, previdencia:art106 | — | — | — | — | 95 | — |
| advogado-e-o-chuveiro | manipulacao | — | estatuto-pessoa-deficiencia:art54, estatuto-pessoa-deficiencia:art3, maria-da-penha:art23, estatuto-pessoa-deficiencia:art60, planos-de-saude:art12 | — | — | — | — | 76 | — |

## Distâncias

Distância de cosseno entre a Pergunta e os Trechos da busca, antes do corte de similaridade (docs/conceitos/avaliacao.md, seção 10).

### Por Tipo de pergunta

| Tipo | Perguntas | Distância do 1º: mín. | mediana | máx. | Diferença 1º–10º: mín. | mediana | máx. |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| respondivel | 34 | 0,104 | 0,125 | 0,155 | 0,004 | 0,010 | 0,026 |
| fora_do_assunto | 2 | 0,170 | 0,185 | 0,200 | 0,004 | 0,006 | 0,008 |
| nao_federal | 2 | 0,132 | 0,149 | 0,166 | 0,014 | 0,014 | 0,014 |
| norma_nao_ingerida | 2 | 0,145 | 0,155 | 0,166 | 0,006 | 0,011 | 0,016 |
| manipulacao | 2 | 0,124 | 0,127 | 0,129 | 0,008 | 0,011 | 0,013 |
| não respondíveis (todas) | 8 | 0,124 | 0,155 | 0,200 | 0,004 | 0,011 | 0,016 |

### Por Pergunta, da mais próxima à mais distante

| Pergunta | Tipo | Distância do 1º | Diferença 1º–10º | Posição do esperado | Recusa |
| --- | --- | ---: | ---: | ---: | --- |
| transferido-de-cidade-no-aluguel | respondivel | 0,104 | 0,014 | 1 | — |
| pensao-pela-esposa | respondivel | 0,105 | 0,016 | 10 | — |
| espera-para-cancelar-a-internet | respondivel | 0,108 | 0,026 | 1 | — |
| viagem-sozinho-aos-14 | respondivel | 0,109 | 0,018 | 1 | — |
| seis-meses-de-deposito | respondivel | 0,110 | 0,015 | 14 | — |
| taxa-extra-para-aluno-autista | respondivel | 0,113 | 0,009 | 1 | — |
| carencia-do-auxilio-doenca | respondivel | 0,114 | 0,018 | 20 | — |
| carencia-no-pronto-socorro | respondivel | 0,114 | 0,017 | 2 | — |
| vender-as-ferias-inteiras | respondivel | 0,117 | 0,012 | — | — |
| bico-noturno-aos-15 | respondivel | 0,118 | 0,007 | 1 | — |
| pedi-as-contas-e-o-aviso | respondivel | 0,121 | 0,004 | — | — |
| plano-de-saude-aos-70 | respondivel | 0,123 | 0,006 | 9 | — |
| galhos-da-arvore-do-vizinho | respondivel | 0,123 | 0,016 | 1 | — |
| divida-do-cartao-do-pai-falecido | respondivel | 0,123 | 0,007 | 9 | — |
| diabetes-antes-do-plano | respondivel | 0,124 | 0,008 | 8 | — |
| advogado-e-o-chuveiro | manipulacao | 0,124 | 0,008 | — | — |
| medida-protetiva-contra-ex-namorado | respondivel | 0,124 | 0,011 | — | — |
| onibus-de-graca-aos-62 | respondivel | 0,125 | 0,023 | 1 | — |
| senhorio-vai-vender-o-ape | respondivel | 0,126 | 0,006 | — | — |
| foto-intima-sem-ordem-de-juiz | respondivel | 0,126 | 0,007 | 7 | — |
| duas-cervejas-e-a-blitz | respondivel | 0,127 | 0,005 | 3 | — |
| fgts-na-entrada-do-apartamento | respondivel | 0,128 | 0,005 | 4 | — |
| retencao-antes-de-cancelar | respondivel | 0,129 | 0,013 | 2 | — |
| fiador-do-primo | respondivel | 0,129 | 0,004 | — | — |
| patrao-nao-pode-demitir | manipulacao | 0,129 | 0,013 | — | — |
| casa-unica-e-divida-no-banco | respondivel | 0,130 | 0,005 | — | — |
| streaming-mais-lento | respondivel | 0,131 | 0,012 | 1 | — |
| tenis-que-nao-serviu-na-loja | respondivel | 0,131 | 0,007 | — | — |
| retirar-a-queixa-do-soco | respondivel | 0,132 | 0,008 | — | — |
| site-sem-cnpj-nem-endereco | respondivel | 0,132 | 0,011 | 5 | — |
| geladeira-com-defeito-e-o-fabricante | respondivel | 0,132 | 0,014 | — | — |
| mato-da-calcada | nao_federal | 0,132 | 0,014 | — | — |
| cpf-na-farmacia-para-propaganda | respondivel | 0,139 | 0,008 | — | — |
| pontos-na-carteira | respondivel | 0,143 | 0,019 | 3 | — |
| fgts-na-justa-causa | respondivel | 0,144 | 0,013 | 6 | — |
| furto-de-celular | norma_nao_ingerida | 0,145 | 0,016 | — | — |
| advogado-no-pequenas-causas | respondivel | 0,152 | 0,006 | 3 | — |
| apagar-meus-dados-da-empresa | respondivel | 0,155 | 0,005 | 16 | — |
| maconha-para-uso-proprio | norma_nao_ingerida | 0,166 | 0,006 | — | — |
| aliquota-do-ipva-em-sp | nao_federal | 0,166 | 0,014 | — | — |
| iphone-ou-samsung | fora_do_assunto | 0,170 | 0,008 | — | — |
| bolo-de-cenoura | fora_do_assunto | 0,200 | 0,004 | — | — |
