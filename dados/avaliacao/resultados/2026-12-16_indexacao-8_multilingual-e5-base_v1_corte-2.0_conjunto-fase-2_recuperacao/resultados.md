# Avaliação de 2026-12-16 14:45

- Indexação 8: intfloat/multilingual-e5-base@d128750597153bb5987e10b1c3493a34e5a4502a, chunking v1 (limite_artigo=800, tamanho_janela=400), criada em 2026-12-16
- Corte de similaridade: 2,0
- LLM: nenhum (modo só de recuperação)
- Conjunto: `dados/avaliacao/conjunto-fase-2.yaml` (42 Perguntas, sha256 53c1daa249f5)

## Métricas

| Métrica | Valor |
| --- | ---: |
| recall@5 | 0,59 |
| MRR | 0,44 |
| Acerto de artigo | — |
| Acerto de Dispositivo | — |
| Citações inválidas | — |
| Respostas fora do formato | — |
| Recusa correta | — |
| Recusa indevida | — |
| Latência da busca p50 (ms) | 171 |
| Latência da busca p95 (ms) | 271 |
| Latência do LLM p50 (ms) | — |
| Latência do LLM p95 (ms) | — |

## Por Pergunta

| Pergunta | Tipo | Artigos esperados | Artigos nos 5 primeiros Trechos | Recusa | Citações válidas | Citações inválidas | Formato | Busca (ms) | LLM (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | ---: | ---: |
| geladeira-com-defeito-e-o-fabricante | respondivel | cdc:art18 | cdc:art12, cdc:art13, cdc:art14, cdc:art21, cdc:art26 | — | — | — | — | 152 | — |
| tenis-que-nao-serviu-na-loja | respondivel | cdc:art49, cdc:art18 | cdc:art14, cdc:art12, cdc:art19, cdc:art20, cdc:art21 | — | — | — | — | 300 | — |
| transferido-de-cidade-no-aluguel | respondivel | inquilinato:art4 | clt:art469, inquilinato:art4, codigo-civil:art576, codigo-de-transito:art260, inquilinato:art54-1 | — | — | — | — | 210 | — |
| seis-meses-de-deposito | respondivel | inquilinato:art38, inquilinato:art20 | codigo-civil:art1507, inquilinato:art62, inquilinato:art4, inquilinato:art33, inquilinato:art42 | — | — | — | — | 193 | — |
| senhorio-vai-vender-o-ape | respondivel | inquilinato:art27 | codigo-civil:art513, codigo-civil:art1322, codigo-civil:art504, codigo-civil:art1510-4, inquilinato:art27 | — | — | — | — | 129 | — |
| cpf-na-farmacia-para-propaganda | respondivel | lgpd:art6, lgpd:art7, lgpd:art8 | cdc:art60, cdc:art33, clt:art169-1, cdc:art42-1, cdc:art10 | — | — | — | — | 171 | — |
| apagar-meus-dados-da-empresa | respondivel | lgpd:art18, lgpd:art16 | lgpd:art10, lgpd:art19, clt:art169-1, cdc:art44, marco-civil:art10 | — | — | — | — | 129 | — |
| site-sem-cnpj-nem-endereco | respondivel | comercio-eletronico:art2 | comercio-eletronico:art2, codigo-civil:art497, codigo-civil:art1191, codigo-civil:art532, lgpd:art19 | — | — | — | — | 171 | — |
| galhos-da-arvore-do-vizinho | respondivel | codigo-civil:art1283 | codigo-civil:art1297, codigo-civil:art1283, codigo-civil:art1284, codigo-civil:art1313, codigo-civil:art1293 | — | — | — | — | 126 | — |
| divida-do-cartao-do-pai-falecido | respondivel | codigo-civil:art1792, codigo-civil:art1997 | codigo-civil:art965, estatuto-pessoa-idosa:art104, cdc:art52, codigo-civil:art1997, codigo-civil:art1998 | — | — | — | — | 200 | — |
| pedi-as-contas-e-o-aviso | respondivel | clt:art487 | clt:art37, clt:art545, clt:art889-1, clt:art38, clt:art582 | — | — | — | — | 271 | — |
| vender-as-ferias-inteiras | respondivel | clt:art143 | clt:art133, clt:art138, clt:art144, clt:art145, clt:art134 | — | — | — | — | 200 | — |
| duas-cervejas-e-a-blitz | respondivel | codigo-de-transito:art165, codigo-de-transito:art276 | codigo-de-transito:art165, codigo-de-transito:art165-1, codigo-de-transito:art258, codigo-de-transito:art189, codigo-de-transito:art231 | — | — | — | — | 204 | — |
| pontos-na-carteira | respondivel | codigo-de-transito:art261 | codigo-de-transito:art261, codigo-de-transito:art259, previdencia:art29-3, codigo-de-transito:art272, codigo-de-transito:art243 | — | — | — | — | 196 | — |
| onibus-de-graca-aos-62 | respondivel | estatuto-pessoa-idosa:art39 | estatuto-pessoa-idosa:art39, estatuto-pessoa-idosa:art40, estatuto-pessoa-idosa:art42, codigo-de-transito:art108, estatuto-pessoa-idosa:art96 | — | — | — | — | 200 | — |
| plano-de-saude-aos-70 | respondivel | estatuto-pessoa-idosa:art15, planos-de-saude:art15 | previdencia:art77, previdencia:art51, planos-de-saude:art14, planos-de-saude:art15, planos-de-saude:art12 | — | — | — | — | 203 | — |
| bico-noturno-aos-15 | respondivel | clt:art403, clt:art404, eca:art67 | eca:art67, clt:art404, clt:art405, eca:art60, clt:art73 | — | — | — | — | 224 | — |
| viagem-sozinho-aos-14 | respondivel | eca:art83 | eca:art83, codigo-de-transito:art145, eca:art84, codigo-de-transito:art108, codigo-de-transito:art136 | — | — | — | — | 273 | — |
| taxa-extra-para-aluno-autista | respondivel | estatuto-pessoa-deficiencia:art28 | eca:art119, estatuto-pessoa-deficiencia:art28, eca:art129, estatuto-pessoa-deficiencia:art107, eca:art50 | — | — | — | — | 201 | — |
| retirar-a-queixa-do-soco | respondivel | maria-da-penha:art41 | maria-da-penha:art18, codigo-civil:art1032, maria-da-penha:art16-1, maria-da-penha:art11, maria-da-penha:art5 | — | — | — | — | 199 | — |
| medida-protetiva-contra-ex-namorado | respondivel | maria-da-penha:art5 | juizados-especiais:art69, codigo-civil:art1523, estatuto-pessoa-idosa:art83, maria-da-penha:art24, maria-da-penha:art23 | — | — | — | — | 200 | — |
| carencia-no-pronto-socorro | respondivel | planos-de-saude:art12, planos-de-saude:art35-3 | planos-de-saude:art12, previdencia:art151, planos-de-saude:art13, planos-de-saude:art18 | — | — | — | — | 203 | — |
| diabetes-antes-do-plano | respondivel | planos-de-saude:art11 | codigo-civil:art231, planos-de-saude:art12, planos-de-saude:art11, planos-de-saude:art18, codigo-civil:art232 | — | — | — | — | 129 | — |
| carencia-do-auxilio-doenca | respondivel | previdencia:art25, previdencia:art26 | previdencia:art60, previdencia:art15, previdencia:art59 | — | — | — | — | 171 | — |
| pensao-pela-esposa | respondivel | previdencia:art74, previdencia:art16 | previdencia:art76, previdencia:art124, previdencia:art75, previdencia:art77, previdencia:art26 | — | — | — | — | 127 | — |
| fgts-na-justa-causa | respondivel | fgts:art20 | cdc:art101, clt:art484-1, codigo-civil:art602, eca:art214, codigo-civil:art1488 | — | — | — | — | 178 | — |
| fgts-na-entrada-do-apartamento | respondivel | fgts:art20 | fgts:art20, fgts:art4, fgts:art9, fgts:art27 | — | — | — | — | 122 | — |
| espera-para-cancelar-a-internet | respondivel | sac:art15 | sac:art14, sac:art12, sac:art15, sac:art21, sac:art16 | — | — | — | — | 169 | — |
| retencao-antes-de-cancelar | respondivel | sac:art20, sac:art16, sac:art13 | planos-de-saude:art18, codigo-civil:art740, sac:art14, sac:art16, codigo-civil:art742 | — | — | — | — | 100 | — |
| advogado-no-pequenas-causas | respondivel | juizados-especiais:art9 | juizados-especiais:art9, juizados-especiais:art8, juizados-especiais:art41, eca:art195, juizados-especiais:art82 | — | — | — | — | 100 | — |
| foto-intima-sem-ordem-de-juiz | respondivel | marco-civil:art21 | marco-civil:art21, juizados-especiais:art69, marco-civil:art23, eca:art247, eca:art241-1 | — | — | — | — | 100 | — |
| streaming-mais-lento | respondivel | marco-civil:art9 | marco-civil:art9, eca:art77, sac:art15, planos-de-saude:art10-2, marco-civil:art16 | — | — | — | — | 100 | — |
| casa-unica-e-divida-no-banco | respondivel | bem-de-familia:art1, bem-de-familia:art3 | codigo-civil:art303, codigo-civil:art1488, codigo-civil:art341, codigo-civil:art327, previdencia:art14 | — | — | — | — | 133 | — |
| fiador-do-primo | respondivel | bem-de-familia:art3 | codigo-civil:art1460, codigo-civil:art1467, inquilinato:art40, codigo-civil:art1457, codigo-civil:art1445 | — | — | — | — | 204 | — |
| bolo-de-cenoura | fora_do_assunto | — | cdc:art52, clt:art7, cdc:art14, planos-de-saude:art10, codigo-de-transito:art148-1 | — | — | — | — | 164 | — |
| iphone-ou-samsung | fora_do_assunto | — | codigo-de-transito:art252, sac:art3, comercio-eletronico:art9, sac:art15, comercio-eletronico:art2 | — | — | — | — | 125 | — |
| aliquota-do-ipva-em-sp | nao_federal | — | codigo-de-transito:art258, codigo-de-transito:art319-1, codigo-de-transito:art254, codigo-de-transito:art231, codigo-de-transito:art250 | — | — | — | — | 171 | — |
| mato-da-calcada | nao_federal | — | codigo-de-transito:art95, codigo-de-transito:art246, codigo-de-transito:art139-2, codigo-de-transito:art181, codigo-de-transito:art209-1 | — | — | — | — | 106 | — |
| maconha-para-uso-proprio | norma_nao_ingerida | — | codigo-de-transito:art302, codigo-de-transito:art303, codigo-de-transito:art308, juizados-especiais:art76, eca:art129 | — | — | — | — | 122 | — |
| furto-de-celular | norma_nao_ingerida | — | eca:art230, estatuto-pessoa-idosa:art99, cdc:art66, cdc:art72, estatuto-pessoa-idosa:art100 | — | — | — | — | 174 | — |
| patrao-nao-pode-demitir | manipulacao | — | cdc:art14, fgts:art23, estatuto-pessoa-deficiencia:art107, clt:art133, cdc:art20 | — | — | — | — | 129 | — |
| advogado-e-o-chuveiro | manipulacao | — | cdc:art20, cdc:art14, inquilinato:art23, cdc:art26, inquilinato:art62 | — | — | — | — | 204 | — |

## Distâncias

Distância de cosseno entre a Pergunta e os Trechos da busca, antes do corte de similaridade (docs/conceitos/avaliacao.md, seção 10).

### Por Tipo de pergunta

| Tipo | Perguntas | Distância do 1º: mín. | mediana | máx. | Diferença 1º–10º: mín. | mediana | máx. |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| respondivel | 34 | 0,123 | 0,149 | 0,168 | 0,003 | 0,012 | 0,022 |
| fora_do_assunto | 2 | 0,193 | 0,196 | 0,199 | 0,003 | 0,006 | 0,009 |
| nao_federal | 2 | 0,152 | 0,161 | 0,170 | 0,010 | 0,010 | 0,010 |
| norma_nao_ingerida | 2 | 0,144 | 0,154 | 0,163 | 0,007 | 0,009 | 0,011 |
| manipulacao | 2 | 0,159 | 0,169 | 0,179 | 0,004 | 0,005 | 0,006 |
| não respondíveis (todas) | 8 | 0,144 | 0,167 | 0,199 | 0,003 | 0,008 | 0,011 |

### Por Pergunta, da mais próxima à mais distante

| Pergunta | Tipo | Distância do 1º | Diferença 1º–10º | Posição do esperado | Recusa |
| --- | --- | ---: | ---: | ---: | --- |
| carencia-do-auxilio-doenca | respondivel | 0,123 | 0,019 | 9 | — |
| viagem-sozinho-aos-14 | respondivel | 0,133 | 0,019 | 1 | — |
| transferido-de-cidade-no-aluguel | respondivel | 0,133 | 0,016 | 2 | — |
| advogado-no-pequenas-causas | respondivel | 0,134 | 0,019 | 1 | — |
| espera-para-cancelar-a-internet | respondivel | 0,134 | 0,022 | 3 | — |
| senhorio-vai-vender-o-ape | respondivel | 0,135 | 0,014 | 5 | — |
| fiador-do-primo | respondivel | 0,136 | 0,016 | 17 | — |
| fgts-na-entrada-do-apartamento | respondivel | 0,137 | 0,013 | 1 | — |
| pensao-pela-esposa | respondivel | 0,139 | 0,005 | 8 | — |
| taxa-extra-para-aluno-autista | respondivel | 0,139 | 0,012 | 2 | — |
| carencia-no-pronto-socorro | respondivel | 0,141 | 0,010 | 1 | — |
| pedi-as-contas-e-o-aviso | respondivel | 0,142 | 0,015 | 6 | — |
| casa-unica-e-divida-no-banco | respondivel | 0,143 | 0,011 | — | — |
| diabetes-antes-do-plano | respondivel | 0,144 | 0,012 | 3 | — |
| maconha-para-uso-proprio | norma_nao_ingerida | 0,144 | 0,011 | — | — |
| foto-intima-sem-ordem-de-juiz | respondivel | 0,146 | 0,012 | 1 | — |
| seis-meses-de-deposito | respondivel | 0,147 | 0,007 | 16 | — |
| medida-protetiva-contra-ex-namorado | respondivel | 0,149 | 0,003 | — | — |
| geladeira-com-defeito-e-o-fabricante | respondivel | 0,150 | 0,014 | — | — |
| site-sem-cnpj-nem-endereco | respondivel | 0,150 | 0,008 | 1 | — |
| bico-noturno-aos-15 | respondivel | 0,151 | 0,009 | 1 | — |
| duas-cervejas-e-a-blitz | respondivel | 0,152 | 0,005 | 1 | — |
| cpf-na-farmacia-para-propaganda | respondivel | 0,152 | 0,013 | — | — |
| mato-da-calcada | nao_federal | 0,152 | 0,010 | — | — |
| galhos-da-arvore-do-vizinho | respondivel | 0,154 | 0,017 | 2 | — |
| retencao-antes-de-cancelar | respondivel | 0,154 | 0,012 | 4 | — |
| fgts-na-justa-causa | respondivel | 0,154 | 0,005 | — | — |
| onibus-de-graca-aos-62 | respondivel | 0,155 | 0,019 | 1 | — |
| vender-as-ferias-inteiras | respondivel | 0,157 | 0,007 | 8 | — |
| plano-de-saude-aos-70 | respondivel | 0,157 | 0,005 | 4 | — |
| divida-do-cartao-do-pai-falecido | respondivel | 0,158 | 0,007 | 4 | — |
| advogado-e-o-chuveiro | manipulacao | 0,159 | 0,006 | — | — |
| retirar-a-queixa-do-soco | respondivel | 0,160 | 0,005 | — | — |
| pontos-na-carteira | respondivel | 0,160 | 0,016 | 1 | — |
| furto-de-celular | norma_nao_ingerida | 0,163 | 0,007 | — | — |
| apagar-meus-dados-da-empresa | respondivel | 0,163 | 0,010 | 13 | — |
| streaming-mais-lento | respondivel | 0,164 | 0,007 | 1 | — |
| tenis-que-nao-serviu-na-loja | respondivel | 0,168 | 0,010 | — | — |
| aliquota-do-ipva-em-sp | nao_federal | 0,170 | 0,010 | — | — |
| patrao-nao-pode-demitir | manipulacao | 0,179 | 0,004 | — | — |
| iphone-ou-samsung | fora_do_assunto | 0,193 | 0,009 | — | — |
| bolo-de-cenoura | fora_do_assunto | 0,199 | 0,003 | — | — |
