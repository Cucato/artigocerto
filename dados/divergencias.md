# Divergências entre o Acervo e o Planalto

Gerado pelo `verificar` em 15/12/2026. O Acervo é o snapshot com as Correções de fonte aplicadas (`dados/correcoes.yaml`), o mesmo que o `carregar` põe no banco; o Planalto é a página compilada de cada Norma (`planalto_url` do manifesto), sem o texto riscado.

Cada linha é uma **candidata** a Correção de fonte, não um erro confirmado: o HTML do Planalto é heterogêneo (ADR 0003) e gera falsos positivos, e o Planalto também erra. Nada aqui foi corrigido. Antes de comparar, o texto é normalizado: espaços, aspas, traços, "nº", ordinais, trema e linhas só com Notas de alteração. Os tipos:

- **Texto:** vigente nos dois lados, com palavras diferentes. Só os trechos que mudam aparecem, em negrito; ‸ marca o lugar de uma palavra que só o outro lado tem.
- **Situação:** vigente de um lado e revogado ou vetado do outro.
- **Numeração:** o mesmo texto, no mesmo artigo, com outro rótulo: parágrafo único de um lado e § 1º do outro.
- **Só no Acervo** e **Só no Planalto:** vigente de um lado, sem Dispositivo com o mesmo id do outro. Costuma ser um parágrafo que o parser leu errado numa das páginas.
- **Só forma:** as mesmas palavras, com pontuação, acento, maiúscula ou hífen diferentes. Ficam recolhidas no fim de cada Norma.

Uma Divergência marcada "Correção" é de um Dispositivo que já tem Correção de fonte: se o Planalto discorda dela, a Correção precisa ser revista. A coluna **Corrigidos** do resumo conta os Dispositivos com Correção de fonte e, entre parênteses, quantos divergem.

## Resumo

| Norma | Comparados | Texto | Situação | Numeração | Só no Acervo | Só no Planalto | Só forma | Corrigidos |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| CDC | 472 | 10 | 1 | 0 | 0 | 0 | 19 | — |
| Decreto do Comércio Eletrônico | 34 | 1 | 0 | 0 | 1 | 0 | 1 | — |
| Lei do Inquilinato | 323 | 4 | 0 | 0 | 2 | 0 | 12 | — |
| LGPD | 452 | 1 | 1 | 0 | 0 | 1 | 0 | — |
| Código Civil | 3858 | 0 | 5 | 2 | 4 | 0 | 7 | 81 (0) |
| Estatuto da Pessoa Idosa | 317 | 5 | 0 | 0 | 0 | 0 | 8 | 5 (0) |
| Decreto do SAC | 104 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| ECA | 1243 | 14 | 1 | 0 | 3 | 8 | 64 | 1 (0) |
| Estatuto da Pessoa com Deficiência | 427 | 2 | 0 | 0 | 0 | 0 | 5 | — |
| Lei Maria da Penha | 200 | 0 | 0 | 0 | 0 | 0 | 9 | — |
| Lei dos Planos de Saúde | 341 | 17 | 1 | 0 | 3 | 3 | 9 | — |
| Lei de Benefícios da Previdência | 746 | 34 | 0 | 0 | 1 | 1 | 46 | — |
| Lei do FGTS | 350 | 11 | 1 | 0 | 0 | 0 | 27 | — |
| Lei dos Juizados Especiais | 241 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| Marco Civil da Internet | 141 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| Lei do Bem de Família | 19 | 0 | 0 | 0 | 0 | 0 | 1 | — |
| CLT | 2728 | 345 | 16 | 0 | 27 | 7 | 410 | — |
| Código de Trânsito | 1638 | 51 | 5 | 1 | 2 | 1 | 100 | 1 (0) |

## CDC

Página: <https://www.planalto.gov.br/ccivil_03/leis/l8078.htm>

### Texto (10)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art18_cpt` | Art. 18, caput | … por aqueles decorrentes da disparidade, com **as** indicações constantes do recipiente, da embalagem, … | … por aqueles decorrentes da disparidade, com **a** indicações constantes do recipiente, da embalagem, … |
| `art39_cpt_inc8` | Art. 39, caput, VIII | … Metrologia, Normalização e Qualidade Industrial (Conmetro); ‸ | … Metrologia, Normalização e Qualidade Industrial (Conmetro); **I** |
| `art51_par1_inc2` | Art. 51, § 1º, II | … modo a ameaçar seu objeto ou **o** equilíbrio contratual; | … modo a ameaçar seu objeto ou ‸ equilíbrio contratual; |
| `art54_par2` | Art. 54, § 2º | … adesão admite-se cláusula resolutória, desde que ‸ alternativa, cabendo a escolha ao consumidor, … | … adesão admite-se cláusula resolutória, desde que **a** alternativa, cabendo a escolha ao consumidor, … |
| `art75_cpt` | Art. 75, caput | … concorrer para os crimes referidos neste **Código** incide nas penas a esses cominadas … / … os crimes referidos neste Código incide **nas** penas a esses cominadas na medida … | … concorrer para os crimes referidos neste **código,** incide as penas a esses cominadas … / … os crimes referidos neste código, incide **as** penas a esses cominadas na medida … |
| `art79_par1u_ali1` | Art. 79, Parágrafo único, a) | reduzida até a metade **de** seu valor mínimo; | reduzida até a metade **do** seu valor mínimo; |
| `art90_cpt` | Art. 90, caput | … naquilo que não contrariar suas disposições. **civil, naquilo que não contrariar suas disposições.** | … naquilo que não contrariar suas disposições. ‸ |
| `art102_cpt` | Art. 102, caput | … todo o território nacional, a produção, **divulgação,** distribuição ou venda, ou a determinar … / … distribuição ou venda, ou a determinar ‸ alteração na composição, estrutura, fórmula ou … | … todo o território nacional, a produção, **divulgação** distribuição ou venda, ou a determinar … / … distribuição ou venda, ou a determinar **a** alteração na composição, estrutura, fórmula ou … |
| `art104_cpt` | Art. 104, caput | … previstas nos incisos I e II ‸ do parágrafo único do art. 81, … | … previstas nos incisos I e II **e** do parágrafo único do art. 81, … |
| `art115_cpt` | Art. 115, caput | … caso de litigância de má-fé, a **a** associação autora e os diretores responsáveis … | … caso de litigância de má-fé, a ‸ associação autora e os diretores responsáveis … |

### Situação (1)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art39_cpt_inc11` | Art. 39, caput, XI | (revogado) | Dispositivo incluído pela MPV nº 1.890-67, de 22.10.1999, transformado em inciso XIII, quando da conversão na Lei nº 9.870, de 23.11.1999 |

<details>
<summary>Só forma (19)</summary>

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art4_cpt_inc8` | Art. 4º, caput, VIII | … constante das modificações do mercado de **consumo;** | … constante das modificações do mercado de **consumo.** |
| `art54-7_par2` | Art. 54-G, § 2º | … cópia do contrato, após a sua **conclusão.** | … cópia do contrato, após a sua **conclusão** |
| `art63_par2` | Art. 63, § 2º | Se o crime é culposo: **Pena-Detenção** de um a seis meses ou … | Se o crime é culposo: **Pena Detenção** de um a seis meses ou … |
| `art65_cpt` | Art. 65, caput | … periculosidade, contrariando determinação de autoridade competente: **Pena-Detenção** de seis meses a dois anos … | … periculosidade, contrariando determinação de autoridade competente: **Pena Detenção** de seis meses a dois anos … |
| `art66_par2` | Art. 66, § 2º | Se o crime é culposo; **Pena-Detenção** de um a seis meses ou … | Se o crime é culposo; **Pena Detenção** de um a seis meses ou … |
| `art67_cpt` | Art. 67, caput | … deveria saber ser enganosa ou abusiva: **Pena-Detenção** de três meses a um ano … | … deveria saber ser enganosa ou abusiva: **Pena Detenção** de três meses a um ano … |
| `art69_cpt` | Art. 69, caput | … científicos que dão base à publicidade: **Pena-Detenção** de um a seis meses ou … | … científicos que dão base à publicidade: **Pena Detenção** de um a seis meses ou … |
| `art70_cpt` | Art. 70, caput | … reposição usados, sem autorização do consumidor: **Pena-Detenção** de três meses a um ano … | … reposição usados, sem autorização do consumidor: **Pena Detenção** de três meses a um ano … |
| `art71_cpt` | Art. 71, caput | … com seu trabalho, descanso ou lazer: **Pena-Detenção** de três meses a um ano … | … com seu trabalho, descanso ou lazer: **Pena Detenção** de três meses a um ano … |
| `art72_cpt` | Art. 72, caput | … banco de dados, fichas e registros: **Pena-Detenção** de seis meses a um ano … | … banco de dados, fichas e registros: **Pena Detenção** de seis meses a um ano … |
| `art73_cpt` | Art. 73, caput | … sabe ou deveria saber ser inexata: **Pena-Detenção** de um a seis meses ou … | … sabe ou deveria saber ser inexata: **Pena Detenção** de um a seis meses ou … |
| `art74_cpt` | Art. 74, caput | … com especificação clara de seu conteúdo; **Pena-Detenção** de um a seis meses ou … | … com especificação clara de seu conteúdo; **Pena Detenção** de um a seis meses ou … |
| `art78_cpt` | Art. 78, caput | … ser impostas, cumulativa ou alternadamente, observado **o disposto** nos arts. 44 a 47, do … | … ser impostas, cumulativa ou alternadamente, observado **odisposto** nos arts. 44 a 47, do … |
| `art99_cpt` | Art. 99, caput | … 7.347, de 24 de julho de **1985,** e de indenizações pelos prejuízos individuais … | … 7.347, de 24 de julho de **1985** e de indenizações pelos prejuízos individuais … |
| `art99_par1u` | Art. 99, Parágrafo único | … ao fundo criado pela Lei nº **7.347,** de 24 de julho de 1985, … | … ao fundo criado pela Lei nº **7.347** de 24 de julho de 1985, … |
| `art103_cpt_inc1` | Art. 103, caput, I | … poderá intentar outra ação, com idêntico **fundamento,** valendo-se de nova prova, na hipótese … | … poderá intentar outra ação, com idêntico **fundamento** valendo-se de nova prova, na hipótese … |
| `art105_cpt` | Art. 105, caput | … Sistema Nacional de Defesa do Consumidor **(SNDC)** os órgãos federais, estaduais, do Distrito … | … Sistema Nacional de Defesa do Consumidor **(SNDC),** os órgãos federais, estaduais, do Distrito … |
| `art113_cpt` | Art. 113, caput | … 4º, 5º e 6º ao art. **5º** da Lei nº 7.347, de 24 … / … 24 de julho de 1985: "§ **4º** O requisito da pré-constituição poderá ser … / … bem jurídico a ser protegido. § **5º** Admitir-se-á o litisconsórcio facultativo entre os … | … 4º, 5º e 6º ao art. **5º.** da Lei nº 7.347, de 24 … / … 24 de julho de 1985: "§ **4.º** O requisito da pré-constituição poderá ser … / … bem jurídico a ser protegido. § **5.º** Admitir-se-á o litisconsórcio facultativo entre os … |
| `art118_cpt` | Art. 118, caput | Este **Código** entrará em vigor dentro de cento … | Este **código** entrará em vigor dentro de cento … |

</details>

<details>
<summary>Avisos ao ler a página do Planalto (11)</summary>

- parágrafo sem rótulo anexado ao anterior: I
- parágrafo sem rótulo anexado ao anterior: Pena Detenção de um a seis meses ou multa.
- parágrafo sem rótulo anexado ao anterior: Pena Detenção de seis meses a dois anos e multa.
- parágrafo sem rótulo anexado ao anterior: Pena Detenção de um a seis meses ou multa.
- parágrafo sem rótulo anexado ao anterior: Pena Detenção de três meses a um ano e multa.
- parágrafo sem rótulo anexado ao anterior: Pena Detenção de um a seis meses ou multa.
- parágrafo sem rótulo anexado ao anterior: Pena Detenção de três meses a um ano e multa.
- parágrafo sem rótulo anexado ao anterior: Pena Detenção de três meses a um ano e multa.
- parágrafo sem rótulo anexado ao anterior: Pena Detenção de seis meses a um ano ou multa.
- parágrafo sem rótulo anexado ao anterior: Pena Detenção de um a seis meses ou multa.
- parágrafo sem rótulo anexado ao anterior: Pena Detenção de um a seis meses ou multa.

</details>

## Decreto do Comércio Eletrônico

Página: <https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2013/decreto/d7962.htm>

### Texto (1)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art4_cpt_inc1` | Art. 4°, caput, I | … enfatizadas as cláusulas que limitem direitos; ‸ | … enfatizadas as cláusulas que limitem direitos; **I I-fornecer ferramentas eficazes ao consumidor para identificação e correção imediata de erros ocorridos nas etapas ante riores à finalização da contratação;** |

### Só no Acervo (1)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art4_cpt_inc2` | Art. 4°, caput, II | fornecer ferramentas eficazes ao consumidor para identificação e correção imediata de erros ocorridos nas etapas anteriores à finalização da contratação; | — |

<details>
<summary>Só forma (1)</summary>

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art4_cpt_inc6` | Art. 4°, caput, VI | confirmar imediatamente o recebimento **das** demandas do consumidor referidas no inciso, … | confirmar imediatamente o recebimento **d as** demandas do consumidor referidas no inciso, … |

</details>

<details>
<summary>Avisos ao ler a página do Planalto (1)</summary>

- parágrafo sem rótulo anexado ao anterior: I I - fornecer ferramentas eficazes ao consumidor para identificação e correção

</details>

## Lei do Inquilinato

Página: <https://www.planalto.gov.br/ccivil_03/leis/l8245.htm>

### Texto (4)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art5_par1u` | Art. 5º, Parágrafo único | … em decorrência de desapropriação, com a **missão** do expropriante na posse do imóvel. | … em decorrência de desapropriação, com a **imissão** do expropriante na posse do imóvel. |
| `art47_par1_ali1` | Art. 47, § 1º, a) | … finalidade, outro de sua propriedade situado **na** mesma localidade ou, residindo ou utilizando … | … finalidade, outro de sua propriedade situado **nas** mesma localidade ou, residindo ou utilizando … |
| `art67_cpt_inc5_ali3` | Art. 67, caput, V, c) | … prazo ou no lugar do pagamento; ‸ | … prazo ou no lugar do pagamento; **d} não ter sido o depósito integral;** |
| `art85_cpt` | Art. 85, caput | … mínimo, variação cambial e moeda estrangeira: ‸ | … mínimo, variação cambial e moeda estrangeira: **I dos imóveis novos, com habite-se concedido a partir da entrada em vigor desta lei;** |

### Só no Acervo (2)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art67_cpt_inc5_ali4` | Art. 67, caput, V, d) | não ter sido o depósito integral; | — |
| `art85_cpt_inc1` | Art. 85, caput, I | dos imóveis novos, com habite-se concedido a partir da entrada em vigor desta Lei; | — |

<details>
<summary>Só forma (12)</summary>

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art1_cpt` | Art. 1º, caput | … imóvel urbano regula-se pelo disposto nesta **Lei.** | … imóvel urbano regula-se pelo disposto nesta **lei:** |
| `art7_cpt` | Art. 7º, caput | … se tiver havido aquiescência escrita do **nu-proprietário** ou do fideicomissário, ou se a … | … se tiver havido aquiescência escrita do **nuproprietário** ou do fideicomissário, ou se a … |
| `art12_par1` | Art. 12, § 1º | … artigo e no art. 11, a **subrogação** será comunicada por escrito ao locador … | … artigo e no art. 11, a **sub-rogação** será comunicada por escrito ao locador … |
| `art53_cpt` | Art. 53, caput | … registradas, o contrato somente poderá ser **rescindido:** | … registradas, o contrato somente poderá ser **rescindido.** |
| `art76_cpt` | Art. 76, caput | Não se aplicam as disposições desta **Lei** aos processos em curso. | Não se aplicam as disposições desta **lei** aos processos em curso. |
| `art77_cpt` | Art. 77, caput | … sido celebradas anteriormente à vigência desta **Lei** serão automaticamente prorrogadas por tempo indeterminado, … | … sido celebradas anteriormente à vigência desta **lei** serão automaticamente prorrogadas por tempo indeterminado, … |
| `art78_cpt` | Art. 78, caput | … sido celebradas anteriormente à vigência desta **Lei** e que já vigorem ou venham … | … sido celebradas anteriormente à vigência desta **lei** e que já vigorem ou venham … |
| `art78_par1u` | Art. 78, Parágrafo único | … anteriores à data da vigência desta **Lei.** | … anteriores à data da vigência desta **lei.** |
| `art79_cpt` | Art. 79, caput | No que for omissa esta **Lei** aplicam-se as normas do Código Civil … | No que for omissa esta **lei** aplicam-se as normas do Código Civil … |
| `art83_cpt` | Art. 83, caput | … o seguinte § 4º: "Art. 24... **§** 4º Nas decisões da assembléia que … | … o seguinte § 4º: "Art. 24... ‸ 4º Nas decisões da assembléia que … |
| `art84_cpt` | Art. 84, caput | … até a data da vigência desta **Lei.** | … até a data da vigência desta **lei.** |
| `art85_cpt_inc2` | Art. 85, caput, II | … anos de entrada em vigor desta **Lei.** | … anos de entrada em vigor desta **lei.** |

</details>

<details>
<summary>Avisos ao ler a página do Planalto (2)</summary>

- parágrafo sem rótulo anexado ao anterior: d} não ter sido o depósito integral;
- parágrafo sem rótulo anexado ao anterior: I dos imóveis novos, com habite-se concedido a partir da entrada em vigor desta

</details>

## LGPD

Página: <https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm>

### Texto (1)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art60_cpt` | Art. 60, caput | … a vigorar com as seguintes alterações: ‸ | … a vigorar com as seguintes alterações: **"Art. 7º... X-exclusão definitiva dos dados pessoais que tiver fornecido a determinada aplicação de internet, a seu requerimento, ao término da relação entre as partes, ressalvadas as hipóteses de guarda obrigatória de registros previstas nesta Lei e na qu… |

### Situação (1)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art23_cpt_inc2` | Art. 23, caput, II | (VETADO); e | (vetado) |

### Só no Planalto (1)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art5_dup2_cpt` | Art. 5, caput | — | 7. |

<details>
<summary>Avisos ao ler a página do Planalto (5)</summary>

- parágrafo sem rótulo anexado ao anterior: (Promulgação partes vetadas)
- parágrafo sem rótulo anexado ao anterior: (Promulgação partes vetadas)
- parágrafo sem rótulo anexado ao anterior: (Promulgação partes vetadas)
- parágrafo sem rótulo anexado ao anterior: (Promulgação partes vetadas)
- id repetido: art5

</details>

## Código Civil

Página: <https://www.planalto.gov.br/ccivil_03/leis/2002/l10406compilada.htm>

### Situação (5)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art1620_cpt` | Art. 1.620, caput | (revogado) | a 1.629. |
| `art1768_cpt` | Art. 1.768, caput | O processo que define os termos da curatela deve ser promovido: | (revogado) |
| `art1769_cpt` | Art. 1.769, caput | O Ministério Público somente promoverá o processo que define os termos da curatela: | (revogado) |
| `art1771_cpt` | Art. 1.771, caput | Antes de se pronunciar acerca dos termos da curatela, o juiz, que deverá ser assistido por equipe multidisciplinar, entrevistará pessoalmente o interditando. | (revogado) |
| `art1772_cpt` | Art. 1.772, caput | O juiz determinará, segundo as potencialidades da pessoa, os limites da curatela, circunscritos às restrições constantes do art. 1.782, e indicará curador. | (revogado) |

### Numeração (2)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art228_par1u` | Art. 228, Parágrafo único | Parágrafo único. (art228_par1u) | § 1 o (art228_par1) |
| `art1550_par1u` | Art. 1.550, Parágrafo único | Parágrafo único. (art1550_par1u) | § 1 o (art1550_par1) |

### Só no Acervo (4)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art1768_cpt_inc4` | Art. 1.768, caput, IV | pela própria pessoa. | — |
| `art1769_cpt_inc1` | Art. 1.769, caput, I | nos casos de deficiência mental ou intelectual; | — |
| `art1769_cpt_inc3` | Art. 1.769, caput, III | se, existindo, forem menores ou incapazes as pessoas mencionadas no inciso II. | — |
| `art1772_par1u` | Art. 1.772, Parágrafo único | Para a escolha do curador, o juiz levará em conta a vontade e as preferências do interditando, a ausência de conflito de interesses e de influência indevida, a proporcionalidade e a adequação às circunstâncias da pessoa. | — |

<details>
<summary>Só forma (7)</summary>

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art44_cpt_inc3` | Art. 44, caput, III | as **fundações;** | as **fundações.** |
| `art964_cpt_inc8` | Art. 964, caput, VIII | … agrícola, quanto à dívida dos seus **salários;** | … agrícola, quanto à dívida dos seus **salários.** |
| `art1076_cpt` | Art. 1.076, caput | … 1.061, as deliberações dos sócios serão **tomadas:** | … 1.061, as deliberações dos sócios serão **tomadas** |
| `art1225_cpt_inc10` | Art. 1.225, caput, X | a **anticrese;** | a **anticrese.** |
| `art1358-15_par1u` | Art. 1.358-O, Parágrafo único | … os mesmos requisitos indicados nas alíneas **"a," "b"** e "c" e no § 1º … / … indicados nas alíneas "a," "b" e **"c"** e no § 1º do art. … | … os mesmos requisitos indicados nas alíneas **a, b** e c e no § 1º … / … indicados nas alíneas a, b e **c** e no § 1º do art. … |
| `art1535_cpt` | Art. 1.535, caput | … vontade, declarará efetuado o casamento, nestes **termos: "De** acordo com a vontade que ambos … | … vontade, declarará efetuado o casamento, nestes **termos:"De** acordo com a vontade que ambos … |
| `art1638_cpt_inc4` | Art. 1.638, caput, IV | … reiteradamente, nas faltas previstas no artigo **antecedente;** | … reiteradamente, nas faltas previstas no artigo **antecedente.** |

</details>

<details>
<summary>Avisos ao ler a página do Planalto (8)</summary>

- título sem rótulo virou contexto: PARTE ESPECIAL
- título sem rótulo virou contexto: SUBTÍTULO I Da Sociedade Não Personificada
- título sem rótulo virou contexto: SUBTÍTULO II Da Sociedade Personificada
- título sem rótulo virou contexto: SUBTÍTULO II Das Relações de Parentesco
- título sem rótulo virou contexto: SUBTÍTULO II Do Usufruto e da Administração dos Bens de Filhos Menores
- título sem rótulo virou contexto: SUBTÍTULO III Dos Alimentos
- título sem rótulo virou contexto: SUBTÍTULO IV Do Bem de Família
- título sem rótulo virou contexto: LIVRO COMPLEMENTAR DAS Disposições Finais e Transitórias

</details>

## Estatuto da Pessoa Idosa

Página: <https://www.planalto.gov.br/ccivil_03/leis/2003/l10.741.htm>

### Texto (5)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art50_cpt_inc17` | Art. 50, caput, XVII | … de pessoal profissionais com formação específica. ‸ | … de pessoal profissionais com formação específica. **gratuita.** |
| `art74_cpt_inc5_ali2` | Art. 74, caput, V, b) | … informações, exames, perícias e documentos de **autoridade** municipais, estaduais e federais, da administração … | … informações, exames, perícias e documentos de **autoridades** municipais, estaduais e federais, da administração … |
| `art100_cpt_inc5` | Art. 100, caput, V | … Lei, quando requisitados pelo Ministério Público. ‸ | … Lei, quando requisitados pelo Ministério Público. **e cumprir, retardar ou frustrar, sem justo motivo, a execução de ordem judicial expedida nas ações em que for parte ou interveniente o idoso:** |
| `art111_cpt` | Art. 111, caput | ‸ O art. 21 do Decreto-Lei nº … | **O** O art. 21 do Decreto-Lei nº … |
| `art118_cpt` | Art. 118, caput | … de 1º de janeiro de 2004. ‸ | … de 1º de janeiro de 2004. **Brasília, 1º de outubro de 2003; 182º da Independência e 115º da República.** |

<details>
<summary>Só forma (8)</summary>

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art32_cpt` | Art. 32, caput | … Trabalho, 1º de Maio, é a **database** dos aposentados e pensionistas. | … Trabalho, 1º de Maio, é a **data-base** dos aposentados e pensionistas. |
| `art33_cpt` | Art. 33, caput | … no SUS e nas demais normas **pertinentes.** | … no SUS e nas demais normas **pertinentes** |
| `art35_cpt` | Art. 35, caput | … as entidades de longa permanência, ou **casalar,** são obrigadas a firmar contrato de … | … as entidades de longa permanência, ou **casa-lar,** são obrigadas a firmar contrato de … |
| `art45_cpt` | Art. 45, caput | Verificada qualquer das hipóteses previstas no **art.43,** o Ministério Público ou o Poder … | Verificada qualquer das hipóteses previstas no **art. 43,** o Ministério Público ou o Poder … |
| `art53_cpt` | Art. 53, caput | … vigorar com a seguinte redação: "Art. **7º.** Compete aos Conselhos de que trata … | … vigorar com a seguinte redação: "Art. **7º** Compete aos Conselhos de que trata … |
| `art60_par2` | Art. 60, § 2º | … que possível, à verificação da infração **seguirse-á** a lavratura do auto, ou este … | … que possível, à verificação da infração **seguir-se-á** a lavratura do auto, ou este … |
| `art110_cpt` | Art. 110, caput | … 60 (sessenta) anos, enfermo ou mulher **grávida;... "** (NR) "Art. 121... § 4º No … / … de pessoa idosa ou portadora de **deficiência:..."** (NR) "Art. 141... IV-contra pessoa maior … | … 60 (sessenta) anos, enfermo ou mulher **grávida;..."** (NR) "Art. 121... § 4º No … / … de pessoa idosa ou portadora de **deficiência:...** (NR) "Art. 141... IV-contra pessoa maior … |
| `art114_cpt` | Art. 114, caput | O **art.** 1º da Lei nº 10.048, de … | O **art** 1º da Lei nº 10.048, de … |

</details>

<details>
<summary>Avisos ao ler a página do Planalto (4)</summary>

- parágrafo sem rótulo anexado ao anterior: gratuita.
- parágrafo sem rótulo anexado ao anterior: e cumprir, retardar ou frustrar, sem justo motivo, a execução de ordem judicial
- parágrafo sem rótulo anexado ao anterior: Brasília, 1o de outubro de 2003; 182o da Independência e 115o da República.
- título sem rótulo virou contexto: LUIZ INÁCIO LULA DA SILVA

</details>

## Decreto do SAC

Página: <https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2026/decreto/d13135.htm>

Nenhuma Divergência além das de forma.

## ECA

Página: <https://www.planalto.gov.br/ccivil_03/leis/l8069.htm>

### Texto (14)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art90_cpt_inc3` | Art. 90, caput, III | colocação familiar; ‸ | colocação familiar; **I** |
| `art94_cpt_inc16` | Art. 94, caput, XVI | … autoridades competentes todos os casos de **adolescente** portadores de moléstias infecto-contagiosas; | … autoridades competentes todos os casos de **adolescentes** portadores de moléstias infecto-contagiosas; |
| `art102_par2` | Art. 102, § 2º | Os registros e certidões **necessárias** à regularização de que trata este … | Os registros e certidões **necessários** à regularização de que trata este … |
| `art120_par1` | Art. 120, § 1º | **É obrigatória** a escolarização e a profissionalização, devendo, … | **São obrigatórias** a escolarização e a profissionalização, devendo, … |
| `art148_cpt_inc6` | Art. 148, caput, VI | … de infrações contra norma de proteção **a** criança ou adolescentes; / … norma de proteção a criança ou **adolescentes;** | … de infrações contra norma de proteção **à** criança ou adolescente; / … norma de proteção à criança ou **adolescente;** |
| `art196_cpt` | Art. 196, caput | … autoridade judiciária dará vista dos autos **ao** Ministério Público, por cinco dias, decidindo … | … autoridade judiciária dará vista dos autos **do** Ministério Público, por cinco dias, decidindo … |
| `art221_cpt` | Art. 221, caput | … no exercício de suas funções, os **juízes** e tribunais tiverem conhecimento de fatos … | … no exercício de suas funções, os **juízos** e tribunais tiverem conhecimento de fatos … |
| `art239_par1u` | Art. 239, Parágrafo único | … além da pena correspondente à violência. ‸ | … além da pena correspondente à violência. **A** |
| `art247_par2` | Art. 247, § 2º | … poderá determinar a apreensão da publicação **ou a suspensão da programação da emissora até por dois dias, bem como da publicação do periódico até por dois números.** | … poderá determinar a apreensão da publicação ‸ |
| `art254_cpt` | Art. 254, caput | … através de rádio ou televisão, espetáculo **em horário diverso do autorizado** ou sem aviso de sua classificação: … | … através de rádio ou televisão, espetáculo ‸ ou sem aviso de sua classificação: … |
| `art256_cpt` | Art. 256, caput | … vídeo, em desacordo com a classificação **atribuído** pelo órgão competente: Pena-multa de três … | … vídeo, em desacordo com a classificação **atribuída** pelo órgão competente: Pena-multa de três … |
| `art260_par5` | Art. 260, § 5º | … que trata o inciso I do ‸ | … que trata o inciso I do **caput:** |
| `art263_cpt` | Art. 263, caput | O Decreto-Lei nº 2.848, de **07** de dezembro de 1940, Código Penal, … / … 2.848, de 07 de dezembro de **1940, Código Penal,** passa a vigorar com as seguintes … / … a vigorar com as seguintes alterações: **"1)** Art. 121... § 4º No homicídio … | O Decreto-Lei nº 2.848, de **7** de dezembro de 1940 (Código Penal), … / … 2.848, de 7 de dezembro de **1940 (Código Penal),** passa a vigorar com as seguintes … / … a vigorar com as seguintes alterações: **1)** Art. 121... |
| `art267_cpt` | Art. 267, caput | Revogam-se as Leis **nºs** 4.513, de 1964 e 6.697, de … / Revogam-se as Leis nºs 4.513, de **1964** e 6.697, de 10 de outubro … | Revogam-se as Leis **nº** 4.513, de 1964, e 6.697, de … / Revogam-se as Leis nº 4.513, de **1964,** e 6.697, de 10 de outubro … |

### Situação (1)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art260_par1` | Art. 260, § 1º | (revogado) | A. Na definição das prioridades a serem atendidas com os recursos captados pelos fundos nacional, estaduais e municipais dos direitos da criança e do adolescente, serão consideradas as disposições do Plano Nacional de Promoção, Proteção e Defesa do Direito de Crianças e Adolescentes à Convivência F… |

### Só no Acervo (3)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art46_par2-1` | Art. 46, § 2º-A | O prazo máximo estabelecido no caput deste artigo pode ser prorrogado por até igual período, mediante decisão fundamentada da autoridade judiciária. | — |
| `art46_par3-1` | Art. 46, § 3º-A | Ao final do prazo previsto no § 3º deste artigo, deverá ser apresentado laudo fundamentado pela equipe mencionada no § 4º deste artigo, que recomendará ou não o deferimento da adoção à autoridade judiciária. | — |
| `art260_par1-1` | Art. 260, § 1º-A | Na definição das prioridades a serem atendidas com os recursos captados pelos fundos nacional, estaduais e municipais dos direitos da criança e do adolescente, serão consideradas as disposições do Plano Nacional de Promoção, Proteção e Defesa do Direito de Crianças e Adolescentes à Convivência Fami… | — |

### Só no Planalto (8)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art46_par2_dup2` | Art. 46, § 2 o | — | A. O prazo máximo estabelecido no caput deste artigo pode ser prorrogado por até igual período, mediante decisão fundamentada da autoridade judiciária. |
| `art46_par3_dup2` | Art. 46, § 3 o | — | A. Ao final do prazo previsto no § 3 o deste artigo, deverá ser apresentado laudo fundamentado pela equipe mencionada no § 4 o deste artigo, que recomendará ou não o deferimento da adoção à autoridade judiciária. |
| `art263_par4` | Art. 263, § 4º | — | No homicídio culposo, a pena é aumentada de um terço, se o crime resulta de inobservância de regra técnica de profissão, arte ou ofício, ou se o agente deixa de prestar imediato socorro à vítima, não procura diminuir as conseqüências do seu ato, ou foge para evitar prisão em flagrante. Sendo doloso… |
| `art263_par7` | Art. 263, § 7º | — | Aumenta-se a pena de um terço, se ocorrer qualquer das hipóteses do art. 121, § 4º. |
| `art263_par8` | Art. 263, § 8º | — | Aplica-se à lesão culposa o disposto no § 5º do art. 121. 3) Art. 136................................................................. |
| `art263_par3` | Art. 263, § 3º | — | Aumenta-se a pena de um terço, se o crime é praticado contra pessoa menor de catorze anos. 4) Art. 213 .................................................................. |
| `art263_par1u` | Art. 263, Parágrafo único | — | Se a ofendida é menor de catorze anos: Pena - reclusão de quatro a dez anos. 5) Art. 214................................................................... |
| `art263_par1u_dup2` | Art. 263, Parágrafo único | — | Se o ofendido é menor de catorze anos: Pena - reclusão de três a nove anos.» |

<details>
<summary>Só forma (64)</summary>

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art9_cpt` | Art. 9º, caput | O **Poder Público,** as instituições e os empregadores propiciarão … | O **poder público,** as instituições e os empregadores propiciarão … |
| `art22_cpt` | Art. 22, caput | … cumprir e fazer cumprir as determinações **judiciais.** | … cumprir e fazer cumprir as determinações **judiciais.:** |
| `art33_cpt` | Art. 33, caput | A guarda obriga **à** prestação de assistência material, moral e … | A guarda obriga **a** prestação de assistência material, moral e … |
| `art50_par1` | Art. 50, § 1º | … prévia consulta aos órgãos técnicos do **Juizado,** ouvido o Ministério Público. | … prévia consulta aos órgãos técnicos do **juizado,** ouvido o Ministério Público. |
| `art52_par10` | Art. 52, § 10 | … a situação das crianças e adolescentes **adotados.** | … a situação das crianças e adolescentes **adotados** |
| `art52-1_par1u` | Art. 52-A, Parágrafo único | … de Direitos da Criança e do **Adolescente.** | … de Direitos da Criança e do **Adolescente** |
| `art54_par2` | Art. 54, § 2º | O **não-oferecimento** do ensino obrigatório pelo Poder Público … / O não-oferecimento do ensino obrigatório pelo **Poder Público** ou sua oferta irregular importa responsabilidade … | O **não oferecimento** do ensino obrigatório pelo poder público … / … não oferecimento do ensino obrigatório pelo **poder público** ou sua oferta irregular importa responsabilidade … |
| `art59_cpt` | Art. 59, caput | Os **Municípios,** com apoio dos Estados e da … / Os Municípios, com apoio dos **Estados** e da União, estimularão e facilitarão … | Os **municípios,** com apoio dos estados e da … / Os municípios, com apoio dos **estados** e da União, estimularão e facilitarão … |
| `art74_cpt` | Art. 74, caput | O **Poder Público,** através do órgão competente, regulará as … | O **poder público,** através do órgão competente, regulará as … |
| `art76_cpt` | Art. 76, caput | … no horário recomendado para o público **infanto-juvenil,** programas com finalidades educativas, artísticas, culturais … | … no horário recomendado para o público **infanto juvenil,** programas com finalidades educativas, artísticas, culturais … |
| `art86_cpt` | Art. 86, caput | … governamentais e não-governamentais, da União, dos **Estados,** do Distrito Federal e dos Municípios. / … Estados, do Distrito Federal e dos **Municípios.** | … governamentais e não-governamentais, da União, dos **estados,** do Distrito Federal e dos municípios. / … estados, do Distrito Federal e dos **municípios.** |
| `art92_cpt_inc5` | Art. 92, caput, V | **não-desmembramento** de grupos de irmãos; | **não desmembramento** de grupos de irmãos; |
| `art95_cpt` | Art. 95, caput | As entidades governamentais e **não-governamentais,** referidas no art. 90, serão fiscalizadas … / … governamentais e não-governamentais, referidas no art. **90,** serão fiscalizadas pelo Judiciário, pelo Ministério … | As entidades governamentais e **não-governamentais** referidas no art. 90 serão fiscalizadas … / … governamentais e não-governamentais referidas no art. **90** serão fiscalizadas pelo Judiciário, pelo Ministério … |
| `art96_cpt` | Art. 96, caput | … prestações de contas serão apresentados ao **Estado** ou ao Município, conforme a origem … / … serão apresentados ao Estado ou ao **Município,** conforme a origem das dotações orçamentárias. | … prestações de contas serão apresentados ao **estado** ou ao município, conforme a origem … / … serão apresentados ao estado ou ao **município,** conforme a origem das dotações orçamentárias. |
| `art97_cpt_inc1_ali4` | Art. 97, caput, I, d) | fechamento de unidade ou interdição de **programa;** | fechamento de unidade ou interdição de **programa.** |
| `art112_cpt_inc5` | Art. 112, caput, V | inserção em regime de **semiliberdade;** | inserção em regime de **semi-liberdade;** |
| `art120_cpt` | Art. 120, caput | O regime de **semiliberdade** pode ser determinado desde o início, … | O regime de **semi-liberdade** pode ser determinado desde o início, … |
| `art120_par2` | Art. 120, § 2º | A medida não comporta prazo **determinado,** aplicando-se, no que couber, as disposições … | A medida não comporta prazo **determinado** aplicando-se, no que couber, as disposições … |
| `art121_par4` | Art. 121, § 4º | … ser liberado, colocado em regime de **semiliberdade** ou de liberdade assistida. | … ser liberado, colocado em regime de **semi-liberdade** ou de liberdade assistida. |
| `art124_cpt_inc7` | Art. 124, caput, VII | receber visitas, ao **menos** semanalmente; | receber visitas, ao **menos,** semanalmente; |
| `art124_cpt_inc12` | Art. 124, caput, XII | realizar atividades culturais, esportivas e de **lazer;** | realizar atividades culturais, esportivas e de **lazer:** |
| `art127_cpt` | Art. 127, caput | … exceto a colocação em regime de **semiliberdade** e a internação. | … exceto a colocação em regime de **semi-liberdade** e a internação. |
| `art136_cpt_inc3_ali2` | Art. 136, caput, III, b) | … casos de descumprimento injustificado de suas **deliberações;** | … casos de descumprimento injustificado de suas **deliberações.** |
| `art136_cpt_inc10` | Art. 136, caput, X | … no art. 220, § 3º, inciso **II** da Constituição Federal; | … no art. 220, § 3º, inciso **II,** da Constituição Federal; |
| `art140_par1u` | Art. 140, Parágrafo único | … e da Juventude, em exercício na **Comarca, Foro Regional** ou Distrital. / … exercício na Comarca, Foro Regional ou **Distrital.** | … e da Juventude, em exercício na **comarca, foro regional** ou distrital. / … exercício na comarca, foro regional ou **distrital.** |
| `art141_par2` | Art. 141, § 2° | … ressalvada a hipótese de litigância de **má fé.** | … ressalvada a hipótese de litigância de **má-fé.** |
| `art143_cpt` | Art. 143, caput | **É** vedada a divulgação de atos judiciais, … | **E** vedada a divulgação de atos judiciais, … |
| `art145_cpt` | Art. 145, caput | Os **Estados** e o Distrito Federal poderão criar … | Os **estados** e o Distrito Federal poderão criar … |
| `art146_cpt` | Art. 146, caput | … Infância e da Juventude, ou o **Juiz** que exerce essa função, na forma … / … exerce essa função, na forma da **Lei** de Organização Judiciária local. / … função, na forma da Lei de **Organização Judiciária** local. | … Infância e da Juventude, ou o **juiz** que exerce essa função, na forma … / … exerce essa função, na forma da **lei** de organização judiciária local. / … função, na forma da lei de **organização judiciária** local. |
| `art147_par3` | Art. 147, § 3º | … as transmissoras ou retransmissoras do respectivo **Estado.** | … as transmissoras ou retransmissoras do respectivo **estado.** |
| `art149_cpt_inc1_ali5` | Art. 149, caput, I, e) | estúdios cinematográficos, de teatro, rádio e **televisão;** | estúdios cinematográficos, de teatro, rádio e **televisão.** |
| `art151_cpt` | Art. 151, caput | Compete à equipe **interprofissional,** dentre outras atribuições que lhe forem … | Compete à equipe **interprofissional** dentre outras atribuições que lhe forem … |
| `art164_cpt` | Art. 164, caput | … no que couber, o disposto na **Seção** anterior. | … no que couber, o disposto na **seção** anterior. |
| `art169_cpt` | Art. 169, caput | … observado o procedimento contraditório previsto nas **seções** II e III deste Capítulo. | … observado o procedimento contraditório previsto nas **Seções** II e III deste Capítulo. |
| `art173_cpt` | Art. 173, caput | … do disposto nos arts. 106, parágrafo **único** e 107, deverá: | … do disposto nos arts. 106, parágrafo **único,** e 107, deverá: |
| `art175_cpt` | Art. 175, caput | Em caso de **não-liberação,** a autoridade policial encaminhará, desde logo, … | Em caso de **não liberação,** a autoridade policial encaminhará, desde logo, … |
| `art175_par1` | Art. 175, § 1º | … a autoridade policial encaminhará o adolescente **a** entidade de atendimento, que fará a … | … a autoridade policial encaminhará o adolescente **à** entidade de atendimento, que fará a … |
| `art179_par1u` | Art. 179, Parágrafo único | Em caso de **não-apresentação,** o representante do Ministério Público notificará … / … adolescente, podendo requisitar o concurso das **Polícias Civil** e Militar. / … o concurso das Polícias Civil e **Militar.** | Em caso de **não apresentação,** o representante do Ministério Público notificará … / … adolescente, podendo requisitar o concurso das **polícias civil** e militar. / … o concurso das polícias civil e **militar.** |
| `art185_par2` | Art. 185, § 2º | … em repartição policial, desde que em **Seção** isolada dos adultos e com instalações … | … em repartição policial, desde que em **seção** isolada dos adultos e com instalações … |
| `art186_par2` | Art. 186, § 2º | … internação ou colocação em regime de **semiliberdade,** a autoridade judiciária, verificando que o … | … internação ou colocação em regime de **semi-liberdade,** a autoridade judiciária, verificando que o … |
| `art187_cpt` | Art. 187, caput | … o adolescente, devidamente notificado, não comparecer, **injustificadamente,** à audiência de apresentação, a autoridade … | … o adolescente, devidamente notificado, não comparecer, **injustificadamente** à audiência de apresentação, a autoridade … |
| `art190_cpt` | Art. 190, caput | … medida de internação ou regime de **semiliberdade** será feita: | … medida de internação ou regime de **semi-liberdade** será feita: |
| `art197-1_cpt_inc6` | Art. 197-A, caput, VI | atestados de sanidade física e **mental;** | atestados de sanidade física e **mental** |
| `art200_cpt` | Art. 200, caput | As funções do Ministério **Público,** previstas nesta Lei, serão exercidas nos … / … funções do Ministério Público, previstas nesta **Lei,** serão exercidas nos termos da respectiva … / … serão exercidas nos termos da respectiva **Lei Orgânica.** | As funções do Ministério **Público** previstas nesta Lei serão exercidas nos … / … funções do Ministério Público previstas nesta **Lei** serão exercidas nos termos da respectiva … / … serão exercidas nos termos da respectiva **lei orgânica.** |
| `art201_cpt_inc5` | Art. 201, caput, V | … os definidos no art. 220, § **3º,** inciso II, da Constituição Federal; | … os definidos no art. 220, § **3º** inciso II, da Constituição Federal; |
| `art201_cpt_inc6_ali1` | Art. 201, caput, VI, a) | … ou esclarecimentos e, em caso de **não-comparecimento** injustificado, requisitar condução coercitiva, inclusive pela … | … ou esclarecimentos e, em caso de **não comparecimento** injustificado, requisitar condução coercitiva, inclusive pela … |
| `art201_cpt_inc9` | Art. 201, caput, IX | … mandado de segurança, de injunção e **"habeas corpus,"** em qualquer juízo, instância ou tribunal, … | … mandado de segurança, de injunção e **habeas corpus,** em qualquer juízo, instância ou tribunal, … |
| `art208_cpt` | Art. 208, caput | … criança e ao adolescente, referentes ao **não-oferecimento** ou oferta irregular: | … criança e ao adolescente, referentes ao **não oferecimento** ou oferta irregular: |
| `art208_cpt_inc10` | Art. 208, caput, X | … socioeducativas e aplicação de medidas de **proteção;** | … socioeducativas e aplicação de medidas de **proteção.** |
| `art209_cpt` | Art. 209, caput | … Federal e a competência originária dos **Tribunais Superiores.** | … Federal e a competência originária dos **tribunais superiores.** |
| `art210_cpt_inc2` | Art. 210, caput, II | a União, os **Estados,** os Municípios, o Distrito Federal e … / a União, os Estados, os **Municípios,** o Distrito Federal e os Territórios; / … Municípios, o Distrito Federal e os **Territórios;** | a União, os **estados,** os municípios, o Distrito Federal e … / a União, os estados, os **municípios,** o Distrito Federal e os territórios; / … municípios, o Distrito Federal e os **territórios;** |
| `art210_par1` | Art. 210, § 1º | … Ministérios Públicos da União e dos **Estados** na defesa dos interesses e direitos … | … Ministérios Públicos da União e dos **estados** na defesa dos interesses e direitos … |
| `art212_par2` | Art. 212, § 2º | … jurídica no exercício de atribuições do **Poder Público,** que lesem direito líquido e certo … | … jurídica no exercício de atribuições do **poder público,** que lesem direito líquido e certo … |
| `art216_cpt` | Art. 216, caput | … a sentença que impuser condenação ao **Poder Público,** o juiz determinará a remessa de … | … a sentença que impuser condenação ao **poder público,** o juiz determinará a remessa de … |
| `art218_cpt` | Art. 218, caput | … 5.869, de 11 de janeiro de **1973-Código** de Processo Civil, quando reconhecer que … / … de janeiro de 1973-Código de Processo **Civil,** quando reconhecer que a pretensão é … | … 5.869, de 11 de janeiro de **1973 (Código** de Processo Civil), quando reconhecer que … / … janeiro de 1973 (Código de Processo **Civil),** quando reconhecer que a pretensão é … |
| `art223_par3` | Art. 223, § 3º | … sessão do Conselho Superior do Ministério **Público,** poderão as associações legitimadas apresentar razões … | … sessão do Conselho Superior do Ministério **público,** poderão as associações legitimadas apresentar razões … |
| `art223_par4` | Art. 223, § 4º | … Ministério Público, conforme dispuser o seu **Regimento.** | … Ministério Público, conforme dispuser o seu **regimento.** |
| `art258_cpt` | Art. 258, caput | … diversão, ou sobre sua participação no **espetáculo.** Pena-multa de três a vinte salários … | … diversão, ou sobre sua participação no **espetáculo:** Pena-multa de três a vinte salários … |
| `art259_par1u` | Art. 259, Parágrafo único | Compete aos **Estados** e Municípios promoverem a adaptação de … / Compete aos Estados e **Municípios** promoverem a adaptação de seus órgãos … | Compete aos **estados** e municípios promoverem a adaptação de … / Compete aos estados e **municípios** promoverem a adaptação de seus órgãos … |
| `art260-1_par5` | Art. 260-A, § 5º | … Anual as doações feitas, no respectivo **ano calendário,** aos fundos controlados pelos Conselhos dos … | … Anual as doações feitas, no respectivo **ano-calendário,** aos fundos controlados pelos Conselhos dos … |
| `art261_cpt` | Art. 261, caput | **À** falta dos Conselhos Municipais dos Direitos … / À falta dos **Conselhos Municipais** dos Direitos da Criança e do … / À falta dos Conselhos Municipais dos **Direitos** da Criança e do Adolescente, os … | **A** falta dos conselhos municipais dos direitos … / A falta dos **conselhos municipais** dos direitos da criança e do … / A falta dos conselhos municipais dos **direitos** da criança e do adolescente, os … |
| `art261_par1u` | Art. 261, Parágrafo único | … União fica autorizada a repassar aos **Estados** e Municípios, e os Estados aos … / … autorizada a repassar aos Estados e **Municípios,** e os Estados aos Municípios, os … / … aos Estados e Municípios, e os **Estados** aos Municípios, os recursos referentes aos … | … União fica autorizada a repassar aos **estados** e municípios, e os estados aos … / … autorizada a repassar aos estados e **municípios,** e os estados aos municípios, os … / … aos estados e municípios, e os **estados** aos municípios, os recursos referentes aos … |
| `art264_cpt` | Art. 264, caput | … perda e a suspensão do pátrio **poder."** | … perda e a suspensão do pátrio **poder. "** |
| `art265_cpt` | Art. 265, caput | … inclusive fundações instituídas e mantidas pelo **Poder Público Federal,** promoverão edição popular do texto integral … | … inclusive fundações instituídas e mantidas pelo **poder público federal** promoverão edição popular do texto integral … |

</details>

<details>
<summary>Avisos ao ler a página do Planalto (12)</summary>

- id repetido: art46_par2
- id repetido: art46_par3
- título sem rótulo virou contexto: Parte Especial
- parágrafo sem rótulo anexado ao anterior: I
- parágrafo sem rótulo anexado ao anterior: A
- título sem rótulo virou contexto: Disposições Finais e Transitórias
- parágrafo sem rótulo anexado ao anterior: 1) Art. 121 ............................................................
- parágrafo sem rótulo anexado ao anterior: 2) Art. 129 ...............................................................
- parágrafo sem rótulo anexado ao anterior: 3) Art. 136.................................................................
- parágrafo sem rótulo anexado ao anterior: 4) Art. 213 ..................................................................
- parágrafo sem rótulo anexado ao anterior: 5) Art. 214...................................................................
- id repetido: art263_par1u

</details>

## Estatuto da Pessoa com Deficiência

Página: <https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2015/lei/l13146.htm>

### Texto (2)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art18_par4_inc5` | Art. 18, § 4º, V | … inclusive para seus familiares e atendentes **pessoais;** | … inclusive para seus familiares e atendentes **pessoais, especialmente em caso de vitimização em crime contra a dignidade sexual;** |
| `art45_cpt` | Art. 45, caput | … de acessibilidade, conforme legislação em vigor. ‸ | … de acessibilidade, conforme legislação em vigor. **(Vigência) (Reglamento)** |

<details>
<summary>Só forma (5)</summary>

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art107_cpt` | Art. 107, caput | … XXXIII do art. 7º da Constituição **Federal."** (NR) "Art. 3º Sem prejuízo do … | … XXXIII do art. 7º da Constituição **Federal. "** (NR) "Art. 3º Sem prejuízo do … |
| `art114_cpt` | Art. 114, caput | … recursos de tecnologia assistiva." (NR) "Art. **1.518** Até a celebração do casamento podem … / … viciados em tóxico; IV-..." (NR) "Art. **1.768** O processo que define os termos … / … promovido:... IV-pela própria pessoa." (NR) "Art. **1.769** O Ministério Público somente promoverá o … | … recursos de tecnologia assistiva." (NR) "Art. **1.518.** Até a celebração do casamento podem … / … viciados em tóxico; IV-..." (NR) "Art. **1.768.** O processo que define os termos … / … promovido:... IV-pela própria pessoa." (NR) "Art. **1.769.** O Ministério Público somente promoverá o … |
| `art116_cpt` | Art. 116, caput | … Da Tomada de Decisão Apoiada Art. **1.783-A** A tomada de decisão apoiada é … / … vigência do acordo e o respeito **a** vontade, aos direitos e aos interesses … / … decisão apoiada, sendo seu desligamento condicionado **a** manifestação do juiz sobre a matéria. … | … Da Tomada de Decisão Apoiada Art. **1.783-A.** A tomada de decisão apoiada é … / … vigência do acordo e o respeito **à** vontade, aos direitos e aos interesses … / … decisão apoiada, sendo seu desligamento condicionado **à** manifestação do juiz sobre a matéria. … |
| `art117_cpt` | Art. 117, caput | … seguinte redação: "Art. 1º É assegurado **a** pessoa com deficiência visual acompanhada de … | … seguinte redação: "Art. 1º É assegurado **à** pessoa com deficiência visual acompanhada de … |
| `art118_cpt` | Art. 118, caput | … k) de acessibilidade a todas as **pessoas... "** (NR) | … k) de acessibilidade a todas as **pessoas..."** (NR) |

</details>

## Lei Maria da Penha

Página: <https://www.planalto.gov.br/ccivil_03/_ato2004-2006/2006/lei/l11340.htm>

Nenhuma Divergência além das de forma.

<details>
<summary>Só forma (9)</summary>

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art4_cpt` | Art. 4º, caput | Na interpretação desta **Lei** serão considerados os fins sociais a … | Na interpretação desta **Lei,** serão considerados os fins sociais a … |
| `art5_cpt` | Art. 5º, caput | Para os efeitos desta **Lei** configura violência doméstica e familiar contra … | Para os efeitos desta **Lei,** configura violência doméstica e familiar contra … |
| `art9_par2_inc2` | Art. 9º, § 2º, II | … local de trabalho, por até seis **meses;** | … local de trabalho, por até seis **meses.** |
| `art10_cpt` | Art. 10, caput | … doméstica e familiar contra a mulher, **à** autoridade policial que tomar conhecimento da … | … doméstica e familiar contra a mulher, **a** autoridade policial que tomar conhecimento da … |
| `art12_par1_inc3` | Art. 12, § 1º, III | … e das medidas protetivas solicitadas pela **ofendida;** | … e das medidas protetivas solicitadas pela **ofendida.** |
| `art18_cpt_inc3` | Art. 18, caput, III | … Público para que adote as providências **cabíveis;** | … Público para que adote as providências **cabíveis.** |
| `art22_cpt_inc5` | Art. 22, caput, V | prestação de alimentos provisionais ou **provisórios;** | prestação de alimentos provisionais ou **provisórios.** |
| `art23_cpt_inc4` | Art. 23, caput, IV | determinar a separação de **corpos;** | determinar a separação de **corpos.** |
| `art23_cpt_inc5` | Art. 23, caput, V | … essa instituição, independentemente da existência de **vaga;** | … essa instituição, independentemente da existência de **vaga.** |

</details>

## Lei dos Planos de Saúde

Página: <https://www.planalto.gov.br/ccivil_03/leis/l9656.htm>

### Texto (17)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art10_cpt_inc7` | Art. 10, caput, VII | … acessórios não ligados ao ato cirúrgico; **e** | … acessórios não ligados ao ato cirúrgico; ‸ |
| `art10-1_cpt` | Art. 10-A, caput | … necessárias, para o tratamento de mutilação **decorrente de utilização de técnica de tratamento de câncer.** | … necessárias, para o tratamento de mutilação **total ou parcial do órgão.** |
| `art10-1_par1` | Art. 10-A, § 1º | **Quando existirem condições técnicas,** a reconstrução da mama será efetuada … / Quando existirem condições técnicas, a ‸ reconstrução da mama será efetuada no … / Quando existirem condições técnicas, a reconstrução ‸ da mama será efetuada no tempo … | **Em caso de mutilação decorrente de tratamento cirúrgico, será utilizada, salvo contraindicação médica,** a técnica cirúrgica de reconstrução simultânea … / … será utilizada, salvo contraindicação médica, a **técnica cirúrgica de** reconstrução simultânea ou imediata da mama, … / … médica, a técni… |
| `art12_cpt` | Art. 12, caput | São facultadas a oferta, ‸ contratação e a vigência dos produtos … | São facultadas a oferta, **a** contratação e a vigência dos produtos … |
| `art15_par1u` | Art. 15, Parágrafo único | … alude o caput para consumidores com ‸ sessenta anos de idade, que participarem … | … alude o caput para consumidores com **mais de** sessenta anos de idade, que participarem … |
| `art19_par3_inc4` | Art. 19, § 3º, IV | … (ambulatorial, hospitalar com obstetrícia, hospitalar sem **obstetrícia,** odontológica e referência); | … (ambulatorial, hospitalar com obstetrícia, hospitalar sem **obtetrícia,** odontológica e referência); |
| `art22_par2` | Art. 22, § 2º | … financeiras, devendo, a ANS, dar-lhes publicidade. ‸ | … financeiras, devendo, a ANS, dar-lhes publicidade. **A** |
| `art23_par3` | Art. 23, § 3º | … hipóteses previstas nos incisos I, II **e II** do § 1º deste artigo, a … | … hipóteses previstas nos incisos I, II **ou III** do § 1º deste artigo, a … |
| `art23_par4_inc2` | Art. 23, § 4º, II | a suspensão dos **procedimento** administrativos de liquidação extrajudicial, salvo os … | a suspensão dos **procedimentos** administrativos de liquidação extrajudicial, salvo os … |
| `art29-1_cpt` | Art. 29-A, caput | ‸ ANS poderá celebrar com as operadoras … / … celebrar com as operadoras termo de **compormisso,** quando houver interesse na implementação de … | **A** ANS poderá celebrar com as operadoras … / … celebrar com as operadoras termo de **compromisso,** quando houver interesse na implementação de … |
| `art29-1_par2` | Art. 29-A, § 2º | … termo de que trata este artigo **será** considerados os critérios de aferição e … | … termo de que trata este artigo **serão** considerados os critérios de aferição e … |
| `art30_par2` | Art. 30, § 2º | … artigo é extensiva, obrigatoriamente, a todo ‸ grupo familiar inscrito quando da vigência … | … artigo é extensiva, obrigatoriamente, a todo **o** grupo familiar inscrito quando da vigência … |
| `art31_par2` | Art. 31, § 2º | … 3º, 4º, 5º e 6º do **artigo** 30. | … 3º, 4º, 5º e 6º do **art.** 30. |
| `art32_par10` | Art. 32, § 10 | … de serviços no âmbito do SUS, **incluídos, no montante dessa conversão, os valores previstos em dívida não inscrita, em dívida ativa, em contestação judicial, em depósito judicial ou em programa de renegociação de créditos inadimplidos,** mediante celebração de termo de compromisso, … | … de serviços no âmbito do SUS, ‸ mediante celebração de termo de compromisso, … |
| `art34_cpt` | Art. 34, caput | … esta Lei deverão, na forma e ‸ prazo definidos pela ANS, constituir pessoas … | … esta Lei deverão, na forma e **no** prazo definidos pela ANS, constituir pessoas … |
| `art35-2_cpt` | Art. 35-B, caput | … integrado pelos seguintes Ministros de Estado: ‸ | … integrado pelos seguintes Ministros de Estado: **(Incluído pela Medida Provisória nº 2.177-44, de 2001) (Vigência) (composição: vide Dec.4.044, de 2001)** |
| `art35-3_cpt` | Art. 35-C, caput | … a cobertura do atendimento nos casos: ‸ | … a cobertura do atendimento nos casos: **I** |

### Situação (1)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art10_par2` | Art. 10, § 2º | (revogado) | As pessoas jurídicas que comercializam produtos de que tratam o inciso I e o § 1o do art. 1o desta Lei oferecerão, obrigatoriamente, a partir de 3 de dezembro de 1999, o plano-referência de que trata este artigo a todos os seus futuros consumidores. |

### Só no Acervo (3)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art13_par1u_inc2_ali1` | Art. 13, Parágrafo único, II, a) | a recontagem de carências; | — |
| `art13_par1u_inc2_ali2` | Art. 13, Parágrafo único, II, b) | a suspensão do contrato e a denúncia unilateral, salvo por fraude ou não pagamento da mensalidade por período superior a sessenta dias, a cada ano de vigência do contrato; | — |
| `art13_par1u_inc2_ali3` | Art. 13, Parágrafo único, II, c) | a denúncia unilateral durante a ocorrência de internação do titular. | — |

### Só no Planalto (3)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art1_par5` | Art. 1º, § 5o | — | É vedada às pessoas físicas a operação de plano ou seguro privado de assistência à saúde. . |
| `art31_par3` | Art. 31, § 3o | — | Para gozo do direito assegurado neste artigo, observar-se-ão as mesmas condições estabelecidas nos §§ 2o e 4o do art. 30. |
| `art32_par10_dup2` | Art. 32, § 10 | — | A obrigação de ressarcimento de que trata este artigo poderá ser convertida em prestação de serviços no âmbito do SUS, incluídos, no montante dessa conversão, os valores previstos em dívida não inscrita, em dívida ativa, em contestação judicial, em depósito judicial ou em programa de renegociação d… |

<details>
<summary>Só forma (9)</summary>

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art8_cpt_inc4` | Art. 8º, caput, IV | especificação dos recursos humanos qualificados e **habilitados** com responsabilidade técnica de acordo com … | especificação dos recursos humanos qualificados e **habilitados,** com responsabilidade técnica de acordo com … |
| `art9_cpt` | Art. 9º, caput | … as operadoras, e duzentos e quarenta **dias** para as administradoras de planos de … | … as operadoras, e duzentos e quarenta **dias,** para as administradoras de planos de … |
| `art17-1_par6` | Art. 17-A, § 6º | … normas regulamentares sobre o disposto neste **artigo** | … normas regulamentares sobre o disposto neste **artigo.** |
| `art19_par2_inc5` | Art. 19, § 2º, V | telefone, fax e **"e-mail;"** e | telefone, fax e **e-mail;** e |
| `art20_cpt` | Art. 20, caput | … todas as informações e estatísticas relativas **às** suas atividades, incluídas as de natureza … | … todas as informações e estatísticas relativas **as** suas atividades, incluídas as de natureza … |
| `art24-2_cpt` | Art. 24-B, caput | … definirá as atribuições e competências do **Diretor Técnico, Diretor Fiscal** e do responsável pela alienação de … | … definirá as atribuições e competências do **diretor técnico, diretor fiscal** e do responsável pela alienação de … |
| `art25_cpt_inc5` | Art. 25, caput, V | … seguradoras, corretoras de seguros e instituições **financeiras;** | … seguradoras, corretoras de seguros e instituições **financeiras.** |
| `art32_par4_inc2` | Art. 32, § 4º, II | multa de mora de dez por **cento.** | multa de mora de dez por **cento** |
| `art35_par1` | Art. 35, § 1º | … dos contratos de que trata este **artigo,** deverá ser formalizada em termo próprio, … | … dos contratos de que trata este **artigo** deverá ser formalizada em termo próprio, … |

</details>

<details>
<summary>Avisos ao ler a página do Planalto (4)</summary>

- parágrafo sem rótulo anexado ao anterior: .
- parágrafo sem rótulo anexado ao anterior: A
- id repetido: art32_par10
- parágrafo sem rótulo anexado ao anterior: I

</details>

## Lei de Benefícios da Previdência

Página: <https://www.planalto.gov.br/ccivil_03/leis/l8213cons.htm>

### Texto (34)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art3_cpt` | Art. 3º, caput | … Previdência Social-CNPS, órgão superior de deliberação **colegiada** que terá como membros: / … deliberação colegiada que terá como membros: ‸ | … Previdência Social-CNPS, órgão superior de deliberação **colegiada,** que terá como membros: I / … deliberação colegiada, que terá como membros: **I** |
| `art3_par2` | Art. 3º, § 2º | Os representantes dos trabalhadores em **atividades,** dos aposentados, dos empregadores e seus … | Os representantes dos trabalhadores em **atividade,** dos aposentados, dos empregadores e seus … |
| `art11_cpt_inc1_ali5` | Art. 11, caput, I, e) | … no exterior, em organismos oficiais brasileiros **eu** internacionais dos quais o Brasil seja … | … no exterior, em organismos oficiais brasileiros **ou** internacionais dos quais o Brasil seja … |
| `art11_par4` | Art. 11, § 4º | … do mandato eletivo, o mesmo enquadramento **do** Regime Geral de Previdência Social-RGPS de … | … do mandato eletivo, o mesmo enquadramento **no** Regime Geral de Previdência Social-RGPS de … |
| `art11_par8_inc5` | Art. 11, § 8º, V | … de 24 de julho de 1991; ‸ | … de 24 de julho de 1991; **e** |
| `art11_par8_inc6` | Art. 11, § 8º, VI | **associação, exceto** em cooperativa de trabalho, conforme regulamento: / associação, exceto em cooperativa ‸ de trabalho, conforme regulamento: / associação, exceto em cooperativa de **trabalho, conforme regulamento:** | **a associação** em cooperativa agropecuária ou de crédito … / a associação em cooperativa **agropecuária ou** de crédito rural; e / … associação em cooperativa agropecuária ou de **crédito rural; e** |
| `art23_cpt` | Art. 23, caput | Considera-se como dia do acidente, **ao** caso de doença profissional ou do … | Considera-se como dia do acidente, **no** caso de doença profissional ou do … |
| `art31_cpt` | Art. 31, caput | … e no art. 86, § 5º. ‸ | … e no art. 86, § 5º. **(Restabelecido com nova redação pela Lei nº 9.528, de 1997)** |
| `art36_cpt` | Art. 36, caput | … benefício requerido, não comprovar o efetivo **o** recolhimento das contribuições devidas, será concedido … | … benefício requerido, não comprovar o efetivo ‸ recolhimento das contribuições devidas, será concedido … |
| `art57_par6` | Art. 57, § 6º | … II do art. 22 da Lei **nº** 8.212, de 24 de julho de … | … II do art. 22 da Lei **n** 8.212, de 24 de julho de … |
| `art57_par7` | Art. 57, § 7º | … sujeito às condições especiais referidas no ‸ | … sujeito às condições especiais referidas no **caput.** |
| `art60_par4` | Art. 60, § 4º | … médico e o abono das faltas **correspondentes** ao período referido no § 3º, … | … médico e o abono das faltas **correpondentes** ao período referido no § 3º, … |
| `art66_cpt_inc1` | Art. 66, caput, I | … 51.000,00 (cinquenta e um mil cruzeiros); **(Valores atualizados pela Portaria MPAS nº 4.479,** de 4/6/1998, a partir de 1º … / … pela Portaria MPAS nº 4.479, de **4/6/1998, a partir** de 1º de junho de 1998 … / … 4.479, de 4/6/1998, a partir de **1º de junho de 1998 para, respectivamente, R$ 8,6… | … 51.000,00 (cinquenta e um mil cruzeiros); **Atualizações decorrentes** de normas de hierarquia inferior / … um mil cruzeiros); Atualizações decorrentes de **normas** de hierarquia inferior / … cruzeiros); Atualizações decorrentes de normas de **hierarquia inferior** |
| `art66_cpt_inc2` | Art. 66, caput, II | … 51.000,00 (cinquenta e um mil cruzeiros). **(Valores atualizados pela Portaria MPAS nº 4.479,** de 4/6/1998, a partir de 1º … / … pela Portaria MPAS nº 4.479, de **4/6/1998, a partir** de 1º de junho de 1998 … / … 4.479, de 4/6/1998, a partir de **1º de junho de 1998 para, respectivamente, R$ 1,0… | … 51.000,00 (cinquenta e um mil cruzeiros). **Atualizações decorrentes** de normas de hierarquia inferior / … um mil cruzeiros). Atualizações decorrentes de **normas** de hierarquia inferior / … cruzeiros). Atualizações decorrentes de normas de **hierarquia inferior** |
| `art67_par1u` | Art. 67, Parágrafo único | … a certidão de nascimento referida no ‸ | … a certidão de nascimento referida no **caput.** |
| `art77_par1` | Art. 77, § 1º | … dos demais a parte daquele cujo **direto** à pensão cessar. | … dos demais a parte daquele cujo **direito** à pensão cessar. |
| `art86_par4` | Art. 86, § 4º | … para o trabalho que habitualmente exercia. ‸ | … para o trabalho que habitualmente exercia. **(Restabelecido com nova redação pela Lei nº 9.528, de 1997)** |
| `art93_cpt` | Art. 93, caput | … beneficiários reabilitados ou pessoas portadoras de **deficiências,** habilitadas, na seguinte proporção: | … beneficiários reabilitados ou pessoas portadoras de **deficiência,** habilitadas, na seguinte proporção: |
| `art103_cpt` | Art. 103, caput | … é de 10 (dez) anos, contado: **("Caput" do artigo com redação dada pela Medida Provisória nº 871, de 18/1/2019, convertida na Lei nº 13.846, de 18/6/2019) (Art. 24 da Lei nº 13.486, de 18/6/2019, no que deu nova redação ao art. 103 da Lei n 8.213, de 24/7/1991, declarado inconstitucional, em cont… | … é de 10 (dez) anos, contado: ‸ |
| `art104_cpt` | Art. 104, caput | … ações referentes à prestação por acidente **de** trabalho prescrevem em 5 (cinco) anos, … | … ações referentes à prestação por acidente **do** trabalho prescrevem em 5 (cinco) anos, … |
| `art105_cpt` | Art. 105, caput | … constitui motivo para recusa do requerimento **do** benefício. | … constitui motivo para recusa do requerimento **de** benefício. |
| `art114_cpt` | Art. 114, caput | Salvo quanto **o** valor devido à Previdência Social e … | Salvo quanto **a** valor devido à Previdência Social e … |
| `art122_cpt` | Art. 122, caput | … mulher, optou por permanecer em atividade. ‸ | … mulher, optou por permanecer em atividade. **(Restabelecido com nova redação pela Lei nº 9.528, de 1997)** |
| `art124_par1u` | Art. 124, Parágrafo único | É **vetado** o recebimento conjunto do seguro-desemprego com … | É **vedado** o recebimento conjunto do seguro-desemprego com … |
| `art126_cpt_inc1` | Art. 126, caput, I | … INSS nos processos de interesse dos **beneficiários;** | … INSS nos processos de interesse dos **beneficiários, exceto os recursos a que se refere o art. 126-A;** |
| `art128_cpt` | Art. 128, caput | … Lei cujos valores de execução não ‸ superiores a R$ 5.180,25 (cinco mil, … / … um dos exequentes, ser quitadas no **prezo** de até sessenta dias após a … | … Lei cujos valores de execução não **forem** superiores a R$ 5.180,25 (cinco mil, … / … um dos exequentes, ser quitadas no **prazo** de até sessenta dias após a … |
| `art128_par2` | Art. 128, § 2º | É vedada a expedição de **predicatório** complementar ou suplementar do valor pago … / … do valor pago na forma do ‸ | É vedada a expedição de **precatório** complementar ou suplementar do valor pago … / … do valor pago na forma do **caput.** |
| `art128_par3` | Art. 128, § 3º | … o valor da execução ultrapassar o **estabelecimento** no caput, o pagamento far-se-à sempre … / … o estabelecimento no caput, o pagamento **far-se-à** sempre por meio de precatório. | … o valor da execução ultrapassar o **estabelecido** no caput, o pagamento far-se-á sempre … / … o estabelecido no caput, o pagamento **far-se-á** sempre por meio de precatório. |
| `art128_par4` | Art. 128, § 4º | … exequente a renúncia ao crédito, no ‸ exceder ao valor estabelecido no caput, … | … exequente a renúncia ao crédito, no **que** exceder ao valor estabelecido no caput, … |
| `art128_par5` | Art. 128, § 5º | … a renúncia do restante dos créditos ‸ existentes e que sejam oriundos do … | … a renúncia do restante dos créditos **porventura** existentes e que sejam oriundos do … |
| `art131_par1u` | Art. 131, Parágrafo único | … créditos previdenciários baseados em dispositivo declarado **inconstitucional** por decisão definitiva do Supremo Tribunal … | … créditos previdenciários baseados em dispositivo declarado **insconstitucional** por decisão definitiva do Supremo Tribunal … |
| `art133_cpt` | Art. 133, caput | … da infração, à multa variável de **Cr$100.000,00** (cem mil cruzeiros) a Cr$10.000.000,00 (dez … / … de Cr$100.000,00 (cem mil cruzeiros) a **Cr$10.000.000,00** (dez milhões de cruzeiros). (Valor atualizado … / … a Cr$10.000.000,00 (dez milhões de cruzeiros). **(Valor atualizado pela Portaria MPA… | … da infração, à multa variável de **Cr$ 100.000,00** (cem mil cruzeiros) a Cr$ 10.000.000,00 … / … Cr$ 100.000,00 (cem mil cruzeiros) a **Cr$ 10.000.000,00** (dez milhões de cruzeiros). Atualizações decorrentes … / … Cr$ 10.000.000,00 (dez milhões de cruzeiros). **Atualizações decorrentes** de nor… |
| `art138_cpt` | Art. 138, caput | … instituídos pela Lei Complementar nº 11, ‸ 25 de maio de 1971, e … / … com valor não inferior ao do **salário-mínimo,** os benefícios concedidos até a vigência … | … instituídos pela Lei Complementar nº 11, **de** 25 de maio de 1971, e … / … com valor não inferior ao do **salário mínimo,** os benefícios concedidos até a vigência … |
| `art142_cpt` | Art. 142, caput | … 174 meses 2011 \| 180 meses ‸ | … 174 meses 2011 \| 180 meses **I** |

### Só no Acervo (1)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art106_cpt_inc1` | Art. 106, caput, I | contrato individual de trabalho ou Carteira de Trabalho e Previdência Social; | — |

### Só no Planalto (1)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art11_par8_inc6_dup2` | Art. 11, § 8o, VI | — | associação, exceto em cooperativa de trabalho, conforme regulamento: |

<details>
<summary>Só forma (46)</summary>

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art2_cpt_inc2` | Art. 2º, caput, II | … e serviços às populações urbanas e **rurais,** | … e serviços às populações urbanas e **rurais;** |
| `art2_cpt_inc6` | Art. 2º, caput, VI | … do segurado não inferior ao do **salário-mínimo;** | … do segurado não inferior ao do **salário mínimo;** |
| `art3_par3` | Art. 3º, § 3º | O CNPS **reunir-se-á** ordinariamente, uma vez por mês, por … / … por mês, por convocação de seu **Presidente** não podendo ser adiada a reunião … | O CNPS **reunir-se-á,** ordinariamente, uma vez por mês, por … / … por mês, por convocação de seu **Presidente,** não podendo ser adiada a reunião … |
| `art3_par6` | Art. 3º, § 6º | … decorrentes das atividades do Conselho, serão **abonadas** computando-se como jornada efetivamente trabalhada para … | … decorrentes das atividades do Conselho, serão **abonadas,** computando-se como jornada efetivamente trabalhada para … |
| `art3_par8` | Art. 3º, § 8º | … meios necessários ao exercício de suas **competências** para o que contará com uma … | … meios necessários ao exercício de suas **competências,** para o que contará com uma … |
| `art6_cpt` | Art. 6º, caput | … Ouvidoria-Geral, cujas atribuições serão definidas em **regulamento.** | … Ouvidoria-Geral, cujas atribuições serão definidas em **regulamento..** |
| `art9_par2` | Art. 9º, § 2º | … Previdência Social será objeto de lei **específica.** | … Previdência Social será objeto de lei **especifica.** |
| `art10_cpt` | Art. 10, caput | Os **Beneficiários** do Regime Geral de Previdência Social … | Os **beneficiários** do Regime Geral de Previdência Social … |
| `art11_cpt_inc5_ali3` | Art. 11, caput, V, c) | … consagrada, de congregação ou de ordem **religiosa;** | … consagrada, de congregação ou de ordem **religiosa;)** |
| `art11_par8_inc7` | Art. 11, § 8º, VII | … atividades desenvolvidas nos termos do § **12** | … atividades desenvolvidas nos termos do § **12.** |
| `art11_par10_inc1_ali4` | Art. 11, § 10, I, d) | … com as limitações impostas pelo § **12.** | … com as limitações impostas pelo § **12;** |
| `art16_par4` | Art. 16, § 4º | … e a das demais deve ser **comprovada.** | … e a das demais deve ser **comprovada** |
| `art17_cpt` | Art. 17, caput | … de inscrição do segurado e dos **dependentes.** | … de inscrição do segurado e dos **dependentes..** |
| `art17_par1` | Art. 17, § 1º | … requerimento do benefício a que estiver **habilitado.** | … requerimento do benefício a que estiver **habilitado..** |
| `art18_cpt` | Art. 18, caput | … de Previdência Social compreende as seguintes **prestações** devidas inclusive em razão de eventos … | … de Previdência Social compreende as seguintes **prestações,** devidas inclusive em razão de eventos … |
| `art29_par5` | Art. 29, § 5º | … inferior ao valor de 1 (um) **salário-mínimo.** | … inferior ao valor de 1 (um) **salário mínimo.** |
| `art33_cpt` | Art. 33, caput | … superior ao do limite máximo do **salário-de-contribuição** ressalvado o disposto no art. 45 … | … superior ao do limite máximo do **salário-de-contribuição,** ressalvado o disposto no art. 45 … |
| `art39_par1u` | Art. 39, Parágrafo único | … salário-maternidade no valor de 1 (um) **salário-mínimo,** desde que comprove o exercício de … | … salário-maternidade no valor de 1 (um) **salário mínimo,** desde que comprove o exercício de … |
| `art47_cpt_inc1_ali1` | Art. 47, caput, I, a) | … certificado de capacidade fornecido pela Previdência **Social, ou;** | … certificado de capacidade fornecido pela Previdência **Social; ou** |
| `art47_cpt_inc2_ali3` | Art. 47, caput, II, c) | … período de 6 (seis) meses, ao **termino** do qual cessará definitivamente. | … período de 6 (seis) meses, ao **término** do qual cessará definitivamente. |
| `art48_cpt` | Art. 48, caput | … e cinco) anos de idade, se **homem** e 60 (sessenta), se mulher. | … e cinco) anos de idade, se **homem,** e 60 (sessenta), se mulher. |
| `art49_cpt_inc1_ali2` | Art. 49, caput, I, b) | … após o prazo previsto na alínea **a;** | … após o prazo previsto na alínea **"a;"** |
| `art51_cpt` | Art. 51, caput | … por idade pode ser requerida pela **empresa** desde que o segurado empregado tenha … | … por idade pode ser requerida pela **empresa,** desde que o segurado empregado tenha … |
| `art55_cpt_inc6` | Art. 55, caput, VI | … no artigo 11, inciso I, alínea **g,** desta Lei, sendo tais contribuições computadas … | … no artigo 11, inciso I, alínea **"g,"** desta Lei, sendo tais contribuições computadas … |
| `art60_cpt` | Art. 60, caput | … da incapacidade e enquanto ele permanecer **incapaz..** | … da incapacidade e enquanto ele permanecer **incapaz.** |
| `art60_par11-1` | Art. 60, § 11-A | … auxílio-doença previsto no caput e no **§10,** a cargo da Previdência Social, poderá … | … auxílio-doença previsto no caput e no **§ 10,** a cargo da Previdência Social, poderá … |
| `art63_par1u` | Art. 63, Parágrafo único | … deste e a importância garantida pela **licença.** | … deste e a importância garantida pela **licença..** |
| `art68_par2` | Art. 68, § 2º | … salário-família será pago juntamente com o **ultimo** pagamento relativo ao mês. | … salário-família será pago juntamente com o **último** pagamento relativo ao mês. |
| `art71-2_cpt` | Art. 71-B, caput | … abandono, observadas as normas aplicáveis ao **salário maternidade.** | … abandono, observadas as normas aplicáveis ao **salário-maternidade.** |
| `art71-2_par3` | Art. 71-B, § 3º | … obtiver guarda judicial para fins de **adoção** | … obtiver guarda judicial para fins de **adoção.** |
| `art75_cpt` | Art. 75, caput | … a que teria direito se estivesse **aposentado,** por invalidez na data de seu … / … o disposto no art. 33 desta **Lei.** | … a que teria direito se estivesse **aposentado** por invalidez na data de seu … / … o disposto no art. 33 desta **lei.** |
| `art76_par1` | Art. 76, § 1º | … por morte o companheiro ou a **companheira** que somente fará jus ao benefício … | … por morte o companheiro ou a **companheira,** que somente fará jus ao benefício … |
| `art86_cpt` | Art. 86, caput | … para o trabalho que habitualmente exercia. ‸ | … para o trabalho que habitualmente exercia. **§** |
| `art86_par1` | Art. 86, § 1º | … até a data do óbito do **segurado.** | … até a data do óbito do **segurado...** |
| `art86_par3` | Art. 86, § 3º | … prejudicará a continuidade do recebimento do **auxílio-acidente.** | … prejudicará a continuidade do recebimento do **auxílio-acidente..** |
| `art91_cpt` | Art. 91, caput | … para tratamento ou exame fora do **domicilio** do beneficiário, conforme dispuser o Regulamento. | … para tratamento ou exame fora do **domicílio** do beneficiário, conforme dispuser o Regulamento. |
| `art96_cpt_inc4` | Art. 96, caput, IV | … anualmente, e multa de dez por **cento;** | … anualmente, e multa de dez por **cento.** |
| `art110_par1` | Art. 110, § 1º | … de interdição do beneficiário, a autoridade **judiciaria** pode louvar-se no laudo médico-pericial da … | … de interdição do beneficiário, a autoridade **judiciária** pode louvar-se no laudo médico-pericial da … |
| `art126_cpt_inc3` | Art. 126, caput, III | … que trata o art. 29-A desta **Lei;** | … que trata o art. 29-A desta **Lei.** |
| `art126_cpt_inc4` | Art. 126, caput, IV | … de 27 de novembro de 1998. ‸ | … de 27 de novembro de 1998. **(** |
| `art129_cpt_inc2` | Art. 129, caput, II | na via judicial, pela **justiça** dos Estados e do Distrito Federal, … | na via judicial, pela **Justiça** dos Estados e do Distrito Federal, … |
| `art129_par1u` | Art. 129, Parágrafo único | … trata o inciso II deste artigo **e** isento do pagamento de quaisquer custas … | … trata o inciso II deste artigo **é** isento do pagamento de quaisquer custas … |
| `art132_cpt` | Art. 132, caput | … Procurador-Geral do Instituto Nacional do Seguro **Social-INSS,** ou do presidente desse órgão, quando … | … Procurador-Geral do Instituto Nacional do Seguro **Social INSS,** ou do presidente desse órgão, quando … |
| `art138_par1u` | Art. 138, Parágrafo único | … de Previdência Social, conforme disposto no **Regulamento.** | … de Previdência Social, conforme disposto no **Regulamento..** |
| `art143_cpt` | Art. 143, caput | O trabalhador **rural,** ora enquadrado como segurado obrigatório no … / … Previdência Social, na forma da alínea **a** do inciso I, ou do inciso … / … por idade, no valor de um **salário-mínimo,** durante quinze anos, contados a partir … | O trabalhador **rural** ora enquadrado como segurado obrigatório no … / … Previdência Social, na forma da alínea **"a"** do inciso I, ou do inciso … / … por idade, no valor de um **salário mínimo,** durante quinze anos, contados a partir … |
| `art149_cpt` | Art. 149, caput | … seus dependentes, serão objeto de legislação **específica.** | … seus dependentes, serão objeto de legislação **específica..** |

</details>

<details>
<summary>Avisos ao ler a página do Planalto (17)</summary>

- parágrafo sem rótulo anexado ao anterior: I
- parágrafo sem rótulo anexado ao anterior: .
- parágrafo sem rótulo anexado ao anterior: :
- parágrafo sem rótulo anexado ao anterior: )
- id repetido: art11_par8_inc6
- parágrafo sem rótulo anexado ao anterior: (
- parágrafo sem rótulo anexado ao anterior: .
- parágrafo sem rótulo anexado ao anterior: .
- parágrafo sem rótulo anexado ao anterior: .
- parágrafo sem rótulo anexado ao anterior: §
- parágrafo sem rótulo anexado ao anterior: .
- parágrafo sem rótulo anexado ao anterior: .
- parágrafo sem rótulo anexado ao anterior: .
- parágrafo sem rótulo anexado ao anterior: (
- parágrafo sem rótulo anexado ao anterior: .
- parágrafo sem rótulo anexado ao anterior: I
- parágrafo sem rótulo anexado ao anterior: .

</details>

## Lei do FGTS

Página: <https://www.planalto.gov.br/ccivil_03/leis/l8036consol.htm>

### Texto (11)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art5_par9` | Art. 5º, § 9º | ‸ A taxa de administração de que … | **§ 9º** A taxa de administração de que … |
| `art7_cpt_inc9` | Art. 7º, caput, IX | … do FGTS, a remuneração aplicável às **cotas** vinculadas, na forma do caput do … | … do FGTS, a remuneração aplicável às **contas** vinculadas, na forma do caput do … |
| `art9_par8` | Art. 9º, § 8º | … de crédito nas aplicações efetuadas até **1º** de junho de 2001 pelos demais … / … Central do Brasil como agentes financeiros, **sub-rogando-se** nas garantias prestadas à Caixa Econômica … | … de crédito nas aplicações efetuadas até **1** de junho de 2001 pelos demais … / … Central do Brasil como agentes financeiros, **subrogando-se** nas garantias prestadas à Caixa Econômica … |
| `art15_par6` | Art. 15, § 6º | … Lei, as parcelas elencadas no § **9º** do art. 28 da Lei nº … / … 9º do art. 28 da Lei **nº** 8.212, de 24 de julho de … | … Lei, as parcelas elencadas no § **9** do art. 28 da Lei n … / … 9 do art. 28 da Lei **n** 8.212, de 24 de julho de … |
| `art15_par7` | Art. 15, § 7º | … o caput deste artigo reduzida para **2% (dois** por cento). / … artigo reduzida para 2% (dois por **cento).** | … o caput deste artigo reduzida para **dois** por cento. / … deste artigo reduzida para dois por **cento.** |
| `art20_cpt_inc7_ali1` | Art. 20, caput, VII, a) | … deverá contar com o mínimo de **três** anos de trabalho sob o regime … | … deverá contar com o mínimo de **3 (três)** anos de trabalho sob o regime … |
| `art20_cpt_inc15` | Art. 20, caput, XV | … tiver idade igual ou superior a **70 (setenta anos).** | … tiver idade igual ou superior a **setenta anos.** |
| `art20_par8` | Art. 20, § 8º | … I a XI e XIII a **XV** do caput deste artigo, indisponíveis por … | … I a XI e XIII a **XVI** do caput deste artigo, indisponíveis por … |
| `art20_par15` | Art. 20, § 15 | … do caput deste artigo, ou de **quotas** do FI-FGTS não afetará a base … | … do caput deste artigo, ou de **cotas** do FI-FGTS não afetará a base … |
| `art20_par16` | Art. 20, § 16 | … a 5% (cinco por cento) das **cuotas** adquiridas, para atendimento de seus desembolsos, … | … a 5% (cinco por cento) das **cotas** adquiridas, para atendimento de seus desembolsos, … |
| `art29-2_cpt` | Art. 29-B, caput | … conta vinculada do trabalhador no FGTS. ‸ | … conta vinculada do trabalhador no FGTS. **Incluído pela Medida Provisória nº 2.197-43, de 2001)** |

### Situação (1)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art29-3_cpt` | Art. 29-C, caput | (revogado) | Nas ações entre o FGTS e os titulares de contas vinculadas, bem como naquelas em que figurem os respectivos representantes ou substitutos processuais, não haverá condenação em honorários advocatícios. |

<details>
<summary>Só forma (27)</summary>

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art1_cpt` | Art. 1º, caput | … Fundo de Garantia do Tempo de **Serviço-FGTS,** instituído pela Lei nº 5.107, de … / … 1966, passa a reger-se por esta **Lei.** | … Fundo de Garantia do Tempo de **Serviço (FGTS),** instituído pela Lei nº 5.107, de … / … 1966, passa a reger-se por esta **lei.** |
| `art2_cpt` | Art. 2º, caput | … vinculadas a que se refere esta **Lei** e outros recursos a ele incorporados, … | … vinculadas a que se refere esta **lei** e outros recursos a ele incorporados, … |
| `art3_par1` | Art. 3º, § 1º | … e Previdência ou representante por ele **indicado** | … e Previdência ou representante por ele **indicado.** |
| `art5_cpt_inc13_ali1` | Art. 5º, caput, XIII, a) | aprovar a política de investimento do **FI-FGTS,** por proposta do Comitê de Investimento; | aprovar a política de investimento do **FI-FGTS** por proposta do Comitê de Investimento; |
| `art9_cpt_inc1` | Art. 9º, caput, I | **garantias:** | **Garantias:** |
| `art9_cpt_inc1_ali2` | Art. 9º, caput, I, b) | caução de **créditos** hipotecários próprios, relativos a financiamentos concedidos … | caução de **Créditos** hipotecários próprios, relativos a financiamentos concedidos … |
| `art9_par3_inc1` | Art. 9º, § 3º, I | … cento) para investimentos em habitação popular; **e** | … cento) para investimentos em habitação popular; **e,** |
| `art12_cpt` | Art. 12, caput | … ano, a contar da promulgação desta **Lei,** a Caixa Econômica Federal assumirá o … | … ano, a contar da promulgação desta **lei,** a Caixa Econômica Federal assumirá o … |
| `art14_par3` | Art. 14, § 3º | … que couber, todas as disposições desta **Lei.** | … que couber, todas as disposições desta **lei.** |
| `art16_cpt` | Art. 16, caput | Para efeito desta **Lei,** as empresas sujeitas ao regime da … | Para efeito desta **lei,** as empresas sujeitas ao regime da … |
| `art18_par2` | Art. 18, § 2º | … 1º será de 20 (vinte) por **cento.** | … 1º será de 20 (vinte) por **cento..** |
| `art19_cpt` | Art. 19, caput | … trabalho prevista no art. 14 desta **Lei,** serão observados os seguintes critérios: | … trabalho prevista no art. 14 desta **lei,** serão observados os seguintes critérios: |
| `art20_cpt_inc11` | Art. 20, caput, XI | … seus dependentes for acometido de neoplasia **maligna;** | … seus dependentes for acometido de neoplasia **maligna.** |
| `art20_cpt_inc12` | Art. 20, caput, XII | … 1976, permitida a utilização máxima de **50%** (cinquenta por cento) do saldo existente … / … na data em que exercer a **opção;** | … 1976, permitida a utilização máxima de **50 %** (cinquenta por cento) do saldo existente … / … na data em que exercer a **opção.** |
| `art20_cpt_inc17` | Art. 20, caput, XVII | … na data em que exercer a **opção;** | … na data em que exercer a **opção.** |
| `art20_par20_inc2` | Art. 20, § 20, II | **declaração,** por escrito, individual e específica, pelo … / … por escrito, individual e específica, pelo **trabalhador,** de sua ciência quanto aos riscos … | **declaração** por escrito, individual e específica, pelo … / … por escrito, individual e específica, pelo **trabalhador** de sua ciência quanto aos riscos … |
| `art20_par22` | Art. 20, § 22 | … o inciso VIII do caput deste **artigo** podendo o saque, nesta hipótese, ser … | … o inciso VIII do caput deste **artigo,** podendo o saque, nesta hipótese, ser … |
| `art21_cpt` | Art. 21, caput | … FGTS, serão incorporados ao patrimônio do **Fundo,** resguardado o direito do beneficiário reclamar, … | … FGTS, serão incorporados ao patrimônio do **fundo,** resguardado o direito do beneficiário reclamar, … |
| `art21_par1u` | Art. 21, Parágrafo único | … § 2º do art. 13 desta **Lei.** | … § 2º do art. 13 desta **lei..** |
| `art23_par1` | Art. 23, § 1º | Constituem infrações para efeito desta **Lei:** | Constituem infrações para efeito desta **lei:** |
| `art25_cpt` | Art. 25, caput | … das importâncias devidas nos termos desta **Lei.** | … das importâncias devidas nos termos desta **lei.** |
| `art26_cpt` | Art. 26, caput | … os empregadores decorrentes da aplicação desta **Lei,** mesmo quando a Caixa Econômica Federal … | … os empregadores decorrentes da aplicação desta **lei,** mesmo quando a Caixa Econômica Federal … |
| `art28_cpt` | Art. 28, caput | … e operações necessários à aplicação desta **Lei,** quando praticados pela Caixa Econômica Federal, … | … e operações necessários à aplicação desta **lei,** quando praticados pela Caixa Econômica Federal, … |
| `art28_par1u` | Art. 28, Parágrafo único | … às importâncias devidas, nos termos desta **Lei,** aos trabalhadores e seus dependentes ou … | … às importâncias devidas, nos termos desta **lei,** aos trabalhadores e seus dependentes ou … |
| `art29_cpt` | Art. 29, caput | … conta vinculada, efetuados nos termos desta **Lei,** constituirão despesas dedutíveis do lucro operacional … | … conta vinculada, efetuados nos termos desta **lei,** constituirão despesas dedutíveis do lucro operacional … |
| `art31_cpt` | Art. 31, caput | … Poder Executivo expedirá o Regulamento desta **Lei** no prazo de 60 (sessenta) dias … | … Poder Executivo expedirá o Regulamento desta **lei** no prazo de 60 (sessenta) dias … |
| `art32_cpt` | Art. 32, caput | Esta **Lei** entra em vigor na data de … | Esta **lei** entra em vigor na data de … |

</details>

<details>
<summary>Avisos ao ler a página do Planalto (2)</summary>

- parágrafo sem rótulo anexado ao anterior: .
- parágrafo sem rótulo anexado ao anterior: .

</details>

## Lei dos Juizados Especiais

Página: <https://www.planalto.gov.br/ccivil_03/leis/l9099.htm>

Nenhuma Divergência além das de forma.

<details>
<summary>Avisos ao ler a página do Planalto (1)</summary>

- título sem rótulo virou contexto: Disposições Gerais

</details>

## Marco Civil da Internet

Página: <https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2014/lei/l12965.htm>

Nenhuma Divergência além das de forma.

<details>
<summary>Avisos ao ler a página do Planalto (16)</summary>

- parágrafo sem rótulo anexado ao anterior: (Rejeitada)
- parágrafo sem rótulo anexado ao anterior: (Rejeitada)
- parágrafo sem rótulo anexado ao anterior: (Rejeitada)
- parágrafo sem rótulo anexado ao anterior: (Rejeitada)
- parágrafo sem rótulo anexado ao anterior: (Rejeitada)
- parágrafo sem rótulo anexado ao anterior: (Rejeitada)
- título sem rótulo virou contexto: (Rejeitada)
- título sem rótulo virou contexto: (Rejeitada)
- parágrafo sem rótulo anexado ao anterior: (Rejeitada)
- parágrafo sem rótulo anexado ao anterior: (Revogado pela Medida Provisória nº 1.068, de 2021) (Rejeitada)
- parágrafo sem rótulo anexado ao anterior: (Revogado pela Medida Provisória nº 1.068, de 2021) (Rejeitada)
- parágrafo sem rótulo anexado ao anterior: (Revogado pela Medida Provisória nº 1.068, de 2021) (Rejeitada)
- parágrafo sem rótulo anexado ao anterior: (Revogado pela Medida Provisória nº 1.068, de 2021) (Rejeitada)
- parágrafo sem rótulo anexado ao anterior: (Revogado pela Medida Provisória nº 1.068, de 2021) (Rejeitada)
- parágrafo sem rótulo anexado ao anterior: (Revogado pela Medida Provisória nº 1.068, de 2021) (Rejeitada)
- título sem rótulo virou contexto: (Rejeitada)

</details>

## Lei do Bem de Família

Página: <https://www.planalto.gov.br/ccivil_03/leis/l8009.htm>

Nenhuma Divergência além das de forma.

<details>
<summary>Só forma (1)</summary>

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art3_cpt_inc6` | Art. 3º, caput, VI | … a ressarcimento, indenização ou perdimento de **bens;** | … a ressarcimento, indenização ou perdimento de **bens.** |

</details>

## CLT

Página: <https://www.planalto.gov.br/ccivil_03/decreto-lei/del5452.htm>

### Texto (345)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art2_cpt` | Art. 2º, caput | Considera-se empregador a **empresa** individual ou coletiva, que, assumindo os … / … ou coletiva, que, assumindo os riscos **de** atividade econômica, admite, assalaria e dirige … / … e dirige a prestação pessoal de **serviços.** | Considera-se empregador a **empresa,** individual ou coletiva, que, assumindo os … / … ou coletiva, que, assumindo os riscos **da** atividade econômica, admite, assalaria e dirige … / … e dirige a prestação pessoal de **serviço.** |
| `art36_cpt` | Art. 36, caput | Recusando-se a **empresa a** fazer as anotações a que se … / Recusando-se a empresa a fazer **as** anotações a que se refere o … / … poderá o empregado comparecer, pessoalmente ou **por** intermédio de seu sindicato, perante a … | Recusando-se a **emprêsa** fazer às anotações a que se … / Recusando-se a emprêsa fazer **às** anotações a que se refere o … / … poderá o empregado comparecer, pessoalmente ou ‸ intermédio de seu sindicato perante a … |
| `art37_cpt` | Art. 37, caput | … caso do art. 36, lavrado o **termo** de reclamação, determinar-se-á a realização de … / … o termo de reclamação, determinar-se-á a **realização** de diligência para instrução do feito, … / … para instrução do feito, observado, se **for** o caso, o disposto no § … | … caso do art. 36, lavrado o **têrmo** de reclamação, determinar-se-á a realizarão de … / … o têrmo de reclamação, determinar-se-á a **realizarão** de diligência para instrução do feito, … / … para instrução do feito, observado, se **fôr** o caso o disposto no § … |
| `art49_cpt_inc4` | Art. 49, caput, IV | … alterando, ou vender, usar ou possuir **Carteiras** de Trabalho e Previdência Social assim … | … alterando, ou vender, usar ou possuir **Carteira** de Trabalho e Previdência Social assim … |
| `art60_cpt` | Art. 60, caput | … ou que neles venham a ser **acrescidas** por ato do Ministro do Trabalho, … / … por ato do Ministro do Trabalho, **Indústria** e Comércio, quaisquer prorrogações só poderão … / … do Ministro do Trabalho, Indústria e **Comércio,** quaisquer prorrogações só poderão ser acordadas … | … ou que neles venham a ser **incluídas** por ato do Ministro do Trabalho, … / … por ato do Ministro do Trabalho, **Industria** e Comercio, quaisquer prorrogações só poderão … / … do Ministro do Trabalho, Industria e **Comercio,** quaisquer prorrogações só poderão ser acordadas … |
| `art64_par1u` | Art. 64, Parágrafo único | Sendo o número de dias **inferiores** a 30 (trinta), adotar-se-á para o … | Sendo o número de dias **inferior** a 30 (trinta), adotar-se-á para o … |
| `art67_par1u` | Art. 67, Parágrafo único | … de revezamento, mensalmente organizada e constando **do** quadro sujeito à fiscalização. | … de revezamento, mensalmente organizada e constando **de** quadro sujeito à fiscalização. |
| `art71_par3` | Art. 71, § 3º | O limite mínimo de **1 (uma)** hora para repouso ou refeição poderá … / … do Trabalho, Indústria e Comércio, quando **ouvida** o Serviço de Alimentação de Previdência … | O limite mínimo de **uma** hora para repouso ou refeição poderá … / … do Trabalho, Indústria e Comércio, quando **ouvido** o Serviço de Alimentação de Previdência … |
| `art73_par1` | Art. 73, § 1º | … noturno será computada como de 52 **(cinquenta e dois)** minutos e 30 (trinta) segundos. / … (cinquenta e dois) minutos e 30 **(trinta)** segundos. | … noturno será computada como de 52 ‸ minutos e 30 segundos. / … como de 52 minutos e 30 ‸ segundos. |
| `art73_par2` | Art. 73, § 2º | … o trabalho executado entre as 22 **(vinte duas)** horas de um dia e as … / … de um dia e as 5 **(cinco)** horas do dia seguinte. | … o trabalho executado entre as 22 ‸ horas de um dia e as … / … de um dia e as 5 ‸ horas do dia seguinte. |
| `art74_par4` | Art. 74, § 4º | … coletiva ou acordo coletivo de trabalho. ‸ | … coletiva ou acordo coletivo de trabalho. **A A** |
| `art78_cpt` | Art. 78, caput | … à do salário mínimo por dia **normal.** | … à do salário mínimo por dia **normal da região, zona ou subzona.** |
| `art82_cpt` | Art. 82, caput | … soma dos valores daquelas parcelas na **região.** | … soma dos valores daquelas parcelas na **região, zona ou subzona.** |
| `art83_cpt` | Art. 83, caput | … o executado na habitação do empregado ‸ em oficina de família, por conta … | … o executado na habitação do empregado **ou** em oficina de família, por conta … |
| `art120_cpt` | Art. 120, caput | … concernente ao salário mínimo será passível **de** multa de cinquenta a dois mil … / … será passível de multa de cinquenta **a** dois mil cruzeiros, elevada ao dobro … | … concernente ao salário mínimo será passível **da** multa de cinquenta e dois mil … / … será passível da multa de cinquenta **e** dois mil cruzeiros, elevada ao dobro … |
| `art126_cpt` | Art. 126, caput | O Ministro do Trabalho, **Indústria** e Comércio expedirá as instruções necessárias … / O Ministro do Trabalho, Indústria e **Comércio** expedirá as instruções necessárias à fiscalização … / … Ministério, e, bem assim, aos fiscais **do** Institutos de Aposentadoria e Pensões, na … | O Ministro do Trabalho, **Industria** e Comercio, expedirá as instruções necessárias … / O Ministro do Trabalho, Industria e **Comercio,** expedirá as instruções necessárias à fiscalização … / … Ministério, e, bem assim, aos fiscais **dos** Institutos de Aposentadoria e Pensões na … |
| `art130_cpt_inc2` | Art. 130, caput, II | … quatro) dias corridos, quando houver tido ‸ 6 (seis) a 14 (quatorze) faltas; | … quatro) dias corridos, quando houver tido **de** 6 (seis) a 14 (quatorze) faltas; |
| `art131_cpt_inc1` | Art. 131, caput, I | nos casos referidos no art. 473; ‸ | nos casos referidos no art. 473; **Il-durante o licenciamento compulsório da empregada por motivo de maternidade ou aborto, observados os requisitos para percepção do salário-maternidade custeado pela Previdência Social;** |
| `art133_cpt_inc1` | Art. 133, caput, I | … emprego e não for readmitido dentro **dos** 60 (sessenta) dias subsequentes à sua … | … emprego e não for readmitido dentro **de** 60 (sessenta) dias subsequentes à sua … |
| `art133_par3` | Art. 133, § 3º | Para os fins previstos no inciso **III** deste artigo, a empresa comunicará ao … / … fins previstos no inciso III deste **artigo,** a empresa comunicará ao órgão local … / … do Trabalho, com antecedência mínima de **quinze** dias, as datas de início e … | Para os fins previstos no inciso **lIl** deste artigo a empresa comunicará ao … / … fins previstos no inciso lIl deste **artigo** a empresa comunicará ao órgão local … / … do Trabalho, com antecedência mínima de **15 (quinze)** dias, as datas de início e … |
| `art139_par1` | Art. 139, § 1º | As férias poderão ser gozadas em **dois** períodos anuais, desde que nenhum deles … / … poderão ser gozadas em dois períodos **anuais,** desde que nenhum deles seja inferior … | As férias poderão ser gozadas em **2 (dois)** períodos anuais desde que nenhum deles … / … ser gozadas em 2 (dois) períodos **anuais** desde que nenhum deles seja inferior … |
| `art144_cpt` | Art. 144, caput | … de trabalho, do regulamento da empresa, **da** convenção ou acordo coletivo, desde que … | … de trabalho, do regulamento da empresa, **de** convenção ou acordo coletivo, desde que … |
| `art150_par2` | Art. 150, § 2º | … no porto por prazo excedente de **seis** dias. | … no porto por prazo excedente de **6 (seis)** dias. |
| `art158_cpt_inc1` | Art. 158, caput, I | … o item II do artigo anterior; ‸ | … o item II do artigo anterior; **Il-colaborar com a empresa na aplicação dos dispositivos deste Capítulo.** |
| `art158_par1u_ali2` | Art. 158, Parágrafo único, b) | … de proteção individual fornecidos pela empresa. ‸ | … de proteção individual fornecidos pela empresa. **I I** |
| `art159_cpt` | Art. 159, caput | Mediante convênio autorizado pelo **Ministério** do Trabalho, poderão ser delegadas a … | Mediante convênio autorizado pelo **Ministro** do Trabalho, poderão ser delegadas a … |
| `art168_cpt_inc1` | Art. 168, caput, I | **na** admissão; | **a** admissão; |
| `art169_cpt` | Art. 169, caput | … doenças profissionais e das produzidas em **virtudes** de condições especiais de trabalho, comprovadas … | … doenças profissionais e das produzidas em **virtude** de condições especiais de trabalho, comprovadas … |
| `art172_cpt` | Art. 172, caput | **Os** pisos dos locais de trabalho não … | **0s** pisos dos locais de trabalho não … |
| `art176_par1u` | Art. 176, Parágrafo único | … preencha as condições de conforto térmico. ‸ | … preencha as condições de conforto térmico. **Art.. 177-Se as condições de ambiente se tornarem desconfortáveis, em virtude de instalações geradoras de frio ou de calor, será obrigatório o uso de vestimenta adequada para o trabalho em tais condições ou de capelas, anteparos, paredes duplas, isolam… |
| `art179_cpt` | Art. 179, caput | … serem observadas relativamente a instalações elétricas, **e** qualquer das fases de produção, transmissão, … / … transmissão, distribuição ou consumo de energia. ‸ | … serem observadas relativamente a instalações elétricas, **em** qualquer das fases de produção, transmissão, … / … transmissão, distribuição ou consumo de energia. **Art.. 180-Somente profissional qualificado poderá instalar, operar, inspecionar ou reparar instalações elétricas. Art.. 181-Os que t… |
| `art182_cpt_inc3` | Art. 182, caput, III | … recomendações de primeiros socorros e de **atendimento** médico e símbolo de perigo, segundo … | … recomendações de primeiros socorros e de **atendinento** médico e símbolo de perigo, segundo … |
| `art182_par1u` | Art. 182, Parágrafo único | … de pessoas nos locais de trabalho. ‸ | … de pessoas nos locais de trabalho. **l Art.. 183-As pessoas que trabalharem na movimentação de materiais deverão estar familiarizados com os métodos raciocinais de levantamento de cargas.** |
| `art187_cpt` | Art. 187, caput | … operam sob pressão deverão dispor de **válvulas** e outros dispositivos de segurança, que … | … operam sob pressão deverão dispor de **válvula** e outros dispositivos de segurança, que … |
| `art187_par1u` | Art. 187, Parágrafo único | … segura das tarefas de cada empregado. ‸ | … segura das tarefas de cada empregado. **Art.. 188-As caldeiras serão periodicamente submetidas a inspeções de segurança, por engenheiro ou empresa especializada, inscritos no Ministério do Trabalho, de conformidade com as instruções que, para esse fim, forem expedidas.** |
| `art195_par1` | Art. 195, § 1º | … deste, com o objetivo de caracterizar ‸ ou delimitar as atividades insalubres ou … | … deste, com o objetivo de caracterizar **e classificar** ou delimitar as atividades insalubres ou … |
| `art195_par2` | Art. 195, § 2º | … Sindicato em favor de grupo de **associados,** o juiz designará perito habilitado na … | … Sindicato em favor de grupo de **associado,** o juiz designará perito habilitado na … |
| `art196_cpt` | Art. 196, caput | … serão devidos a contar da data **de** inclusão da respectiva atividade nos quadros … / … respectiva atividade nos quadros aprovados pelo **Ministério** do Trabalho, respeitadas as normas do … / … do Trabalho, respeitadas as normas do **art.** 11. | … serão devidos a contar da data **da** inclusão da respectiva atividade nos quadros … / … respectiva atividade nos quadros aprovados pelo **Ministro** do Trabalho, respeitadas as normas do … / … do Trabalho, respeitadas as normas do **artigo** 11. Art.. 197-Os materiais e substâncias … |
| `art198_cpt` | Art. 198, caput | É de 60 **(sessenta) quilogramas** o peso máximo que um empregado … | É de 60 **kg (sessenta quilogramas)** o peso máximo que um empregado … |
| `art200_cpt_inc5` | Art. 200, caput, V | … a este, de água potável, alojamento **e** profilaxia de endemias; | … a este, de água potável, alojamento ‸ profilaxia de endemias; |
| `art200_par1u` | Art. 200, Parágrafo único | … explosivos, as normas a que se **refere** este artigo serão expedidas de acordo … | … explosivos, as normas a que se **referem** este artigo serão expedidas de acordo … |
| `art224_par1` | Art. 224, § 1º | … estabelecida neste artigo ficará compreendida entre **7 (sete)** e 22 (vinte e duas) horas, … / … ficará compreendida entre 7 (sete) e **22 (vinte** e duas) horas, assegurando-se ao empregado, … / … 7 (sete) e 22 (vinte e **duas)** horas, assegurando-se ao empregado, no horário … | … estabelecida neste artigo ficará compreendida entre **sete** e vinte e duas horas, assegurando-se … / … artigo ficará compreendida entre sete e **vinte** e duas horas, assegurando-se ao empregado, … / … compreendida entre sete e vinte e **duas** horas, assegurando-se ao empregado, no horário … |
| `art227_cpt` | Art. 227, caput | … respectivos operadores a duração máxima de **6 (seis)** horas contínuas de trabalho por dia … | … respectivos operadores a duração máxima de **seis** horas contínuas de trabalho por dia … |
| `art232_par1u` | Art. 232, Parágrafo único | … tempo de duração excedente será pago ‸ um acréscimo de 25% sobre o … / … excedente será pago um acréscimo de **25%** sobre o salário da hora normal. | … tempo de duração excedente será pago **com** um acréscimo de 25 % (vinte … / … será pago com um acréscimo de **25 % (vinte e cinco por cento)** sobre o salário da hora normal. |
| `art234_cpt` | Art. 234, caput | … e seus ajudantes não excederá de **6 (seis)** horas diárias, assim distribuídas: | … e seus ajudantes não excederá de **seis** horas diárias, assim distribuídas: |
| `art234_par1u` | Art. 234, Parágrafo único | … normal e observado um intervalo de **duas** horas para folga, entre o período … / … ajudantes ter a duração prorrogada por **duas** horas diárias, para exibições extraordinárias. | … normal e observado um intervalo de **2 (duas)** horas para folga, entre o período … / … ajudantes ter a duração prorrogada por **2 (duas)** horas diárias, para exibições extraordinárias. |
| `art235-4_cpt` | Art. 235-D, caput | Nas ‸ de longa distância viagens com duração … / Nas de longa distância **viagens** com duração superior a 7 (sete) … | Nas **viagens** de longa distância com duração superior … / Nas viagens de longa distância ‸ com duração superior a 7 (sete) … |
| `art237_cpt_ali1` | Art. 237, caput, a) | … e seções, engenheiros residentes, chefes de **depósito,** inspetores e demais empregados que exercem … | … e seções, engenheiros residentes, chefes de **depósitos,** inspetores e demais empregados que exercem … |
| `art238_cpt` | Art. 238, caput | Será computado como de trabalho **efetivo,** todo o tempo em que o … / … como de trabalho efetivo, todo o **tempo** em que o empregado estiver à … / … o empregado estiver à disposição da **Estrada.** | Será computado como de trabalho **efetivo** todo o tempo, em que o … / … como de trabalho efetivo todo o **tempo,** em que o empregado estiver à … / … o empregado estiver à disposição da **estrada. (Restaurado pelo Decreto-lei nº 5, de 4.4.1966)** |
| `art238_par1` | Art. 238, § 1º | … terminação e início dos mesmos serviços. ‸ | … terminação e início dos mesmos serviços. **(Restaurado pelo Decreto-lei nº 5, de 4.4.1966)** |
| `art238_par2` | Art. 238, § 2º | … direito à percepção de horas extraordinárias. ‸ | … direito à percepção de horas extraordinárias. **(Restaurado pelo Decreto-lei nº 5, de 4.4.1966)** |
| `art238_par3` | Art. 238, § 3º | … trabalho será contado desde a hora **de** saída da casa da turma até … / … o serviço em qualquer ponto compreendido **dentro** dos limites da respectiva turma. Quando … / … dos limites da sua turma, ser-lhe-á **também** computado como de trabalho efetivo o … | … trabalho será contado desde a hora **da** saída da casa da turma até … / … o serviço em qualquer ponto compreendido **centro** dos limites da respectiva turma. Quando … / … dos limites da sua turma, ser-lhe-á **tambem** computado como de trabalho efetivo o … |
| `art238_par4` | Art. 238, § 4º | … trabalho, não mediar intervalo superior a **1 (uma)** hora, será esse intervalo computado como … / … superior a 1 (uma) hora, será **esse** intervalo computado como de trabalho efetivo. / … será esse intervalo computado como de **trabalho** efetivo. | … trabalho, não mediar intervalo superior a **uma** hora, será essa intervalo computado como … / … intervalo superior a uma hora, será **essa** intervalo computado como de trabaIho efetivo. … / … será essa intervalo computado como de **trabaIho** efetivo. (Restaurado pelo Decreto-lei nº 5, … |
| `art238_par5` | Art. 238, § 5º | … Esse tempo não será inferior a **1 (uma)** hora, exceto para o pessoal da … / … referida categoria em serviço de trens. ‸ | … Esse tempo não será inferior a **uma** hora, exceto para o pessoal da … / … referida categoria em serviço de trens. **(Restaurado pelo Decreto-lei nº 5, de 4.4.1966)** |
| `art238_par6` | Art. 238, § 6º | … ou telefônicas e edifícios, não será **contado** como de trabalho efetivo o tempo … / … não será contado como de trabalho **efetivo** o tempo de viagem para o … / … serviço, sempre que não exceder de **1 (uma)** hora, seja para ida ou para … | … ou telefônicas e edifícios, não será **contado,** como de trabalho efetivo, o tempo … / … não será contado, como de trabalho **efetivo,** o tempo de viagem para o … / … serviço, sempre que não exceder de **uma** hora, seja para ida ou para … |
| `art239_cpt` | Art. 239, caput | Para o pessoal da categoria **c,** a prorrogação do trabalho independe de … / … os serviços de equipagens de trens **como** destacamentos nos trechos das linhas de … / … ser observada a duração normal de **8 (oito)** horas de trabalho. | Para o pessoal da categoria **"c,"** a prorrogação do trabalho independe de … / … os serviços de equipagens de trens **com** destacamentos nos trechos das linhas de … / … ser observada a duração normal de **oito** horas de trabalho. |
| `art239_par2` | Art. 239, § 2º | … o pessoal da equipagem de trens, **e** que se refere o presente artigo, … | … o pessoal da equipagem de trens, **a** que se refere o presente artigo, … |
| `art240_cpt` | Art. 240, caput | … pela possibilidade de revezamento de turmas, **assegurado** ao pessoal um repouso correspondente e … / … a ocorrência ao Ministério do Trabalho, **Indústria** e Comércio, dentro de 10 (dez) … / … ao Ministério do Trabalho, Indústria e **Comércio,** dentro de 10 (dez) dias da … | … pela possibilidade de revezamento de turmas, **assegurando** ao pessoal um repouso correspondente e … / … a ocorrência ao Ministério do Trabalho, **Industria** e Comercio, dentro de 10 (dez) … / … ao Ministério do Trabalho, Industria e **Comercio,** dentro de 10 (dez) dias da … |
| `art241_cpt` | Art. 241, caput | … excedentes das do horário normal de **8 (oito)** horas serão pagas como serviço extraordinário … / … serviço extraordinário na seguinte base: as **2 (duas)** primeiras com o acréscimo de 25% … / … cento) sobre o salário-hora normal; as **2 (duas)** subsequentes com um adicional de 50% … | … excedentes das do horário normal de **oito** horas serão pagas como serviço extraordinário … / … serviço extraordinário na seguinte base: as **duas** primeiras com o acréscimo de 25% … / … cento) sobre o salário-hora normal; as **duas** subsequentes com um adicional de 50% … |
| `art241_par1u` | Art. 241, Parágrafo único | Para o pessoal da categoria **c,** a primeira hora será majorada de … / … 50% (cinquenta por cento) e as **2 (duas)** subsequentes com o de 60% (sessenta … | Para o pessoal da categoria **"c,"** a primeira hora será majorada de … / … 50% (cinquenta por cento) e as **duas** subsequentes com o de 60% (sessenta … |
| `art243_cpt` | Art. 243, caput | … entretanto, assegurado o repouso contínuo de **10 (dez)** horas, no mínimo, entre 2 (dois) … / … 10 (dez) horas, no mínimo, entre **2 (dois)** períodos de trabalho e descanso semanal. | … entretanto, assegurado o repouso contínuo de **dez** horas, no mínimo, entre dois períodos … / … de dez horas, no mínimo, entre **dois** períodos de trabalho e descanso semanal. |
| `art244_cpt` | Art. 244, caput | … ferro poderão ter empregados extranumerários, de **sobreaviso** e de prontidão, para executarem serviços … / … empregados que faltem à escala organizada. ‸ | … ferro poderão ter empregados extranumerários, de **sobre-aviso** e de prontidão, para executarem serviços … / … empregados que faltem à escala organizada. **(Restaurado pelo Decreto-lei nº 5, de 4.4.1966)** |
| `art244_par1` | Art. 244, § 1º | … "extranumerário" o empregado não efetivo, candidato **à** efetivação, que se apresentar normalmente ao … / … efetivação, que se apresentar normalmente ao **serviço,** embora só trabalhe quando for necessário. … / … receberá os dias de trabalho efetivo. ‸ | … "extranumerário" o empregado não efetivo, candidato ‸ efetivação, que se apresentar normalmente ao … / … efetivação, que se apresentar normalmente ao **servico,** embora só trabalhe quando for necessário. … / … receberá os dias de trabalho efetivo. **(Restaurado pelo Decreto-lei nº 5, de 4.4.1966… |
| `art244_par2` | Art. 244, § 2º | Considera-se de **"sobreaviso"** o empregado efetivo, que permanecer em … / … para o serviço. Cada escala de **"sobreaviso"** será, no máximo, de 24 (vinte … / … de "sobreaviso" será, no máximo, de **24 (vinte** e quatro) horas. As horas de … | Considera-se de **"sobre-aviso"** o empregado efetivo, que permanecer em … / … para o serviço. Cada escala de **"sobre-aviso"** será, no máximo, de vinte e … / … de "sobre-aviso" será, no máximo, de **vinte** e quatro horas, As horas de … |
| `art244_par3` | Art. 244, § 3º | Considera-se ‸ "prontidão" o empregado que ficar nas … / … empregado que ficar nas dependências da **Estrada,** aguardando ordens. A escala de prontidão … / … de prontidão será, no máximo, de **12 (doze)** horas. As horas de prontidão serão, … | Considera-se **de** "prontidão" o empregado que ficar nas … / … empregado que ficar nas dependências da **estrada,** aguardando ordens. A escala de prontidão … / … de prontidão será, no máximo, de **doze** horas. As horas de prontidão serão, … |
| `art244_par4` | Art. 244, § 4º | … empregado, houver facilidade de alimentação, as **12 (doze)** horas de prontidão, a que se … / … de alimentação, as 12 (doze) horas **de** prontidão, a que se refere o … / … não existir essa facilidade, depois de **6 (seis)** horas de prontidão, haverá sempre um … | … empregado, houver facilidade de alimentação, as **doze** horas do prontidão, a que se … / … facilidade de alimentação, as doze horas **do** prontidão, a que se refere o … / … não existir essa facilidade, depois de **seis** horas de prontidão, haverá sempre um … |
| `art247_cpt` | Art. 247, caput | … para cada empresa pelo Departamento Nacional **de** Estradas de Ferro. | … para cada empresa pelo Departamento Nacional **da** Estradas de Ferro. |
| `art248_cpt` | Art. 248, caput | Entre as horas **zero** e 24 (vinte e quatro) de … | Entre as horas **0 (zero)** e 24 (vinte e quatro) de … |
| `art253_cpt` | Art. 253, caput | … que movimentam mercadorias do ambiente quente ‸ normal para o frio e vice-versa, … | … que movimentam mercadorias do ambiente quente **ou** normal para o frio e vice-versa, … |
| `art297_cpt` | Art. 297, caput | … da Previdência Social e aprovadas pelo **Ministro** do Trabalho, Indústria e Comércio. / … e aprovadas pelo Ministro do Trabalho, **Indústria** e Comércio. / … pelo Ministro do Trabalho, Indústria e **Comércio.** | … da Previdência Social e aprovadas pelo **Ministério** do Trabalho, Industria e Comercio. / … e aprovadas pelo Ministério do Trabalho, **Industria** e Comercio. / … pelo Ministério do Trabalho, Industria e **Comercio.** |
| `art299_cpt` | Art. 299, caput | Quando nos trabalhos de subsolo **ocorrerem** acontecimentos que possam comprometer a vida … / … que possam comprometer a vida ou **a** saúde do empregado, deverá a empresa … / … à autoridade regional do trabalho, do **Ministro** do Trabalho, Indústria e Comércio. | Quando nos trabalhos de subsolo **ocorrer** acontecimentos que possam comprometer a vida … / … que possam comprometer a vida ou ‸ saúde do empregado, deverá a empresa … / … à autoridade regional do trabalho, do **Ministério** do Trabalho, Industria e Comercio. |
| `art300_cpt` | Art. 300, caput | … juízo da autoridade competente em matéria **de higiene** e segurança do trabalho, dos serviços … / … competente em matéria de higiene e **segurança** do trabalho, dos serviços no subsolo … / … para os de superfície, é a **emprêsa** obrigada a realizar essa transferência, assegurando … | … juízo da autoridade competente em matéria **da segurança** e da medicina do trabalho, dos … / … competente em matéria da segurança e **da medicina** do trabalho, dos serviços no subsolo … / … para os de superfície, é a **empresa** obrigada a realizar essa transferência, assegurando … |
| `art304_par1u` | Art. 304, Parágrafo único | … permitido nesta Seção. Em tais casos, **porém,** o excesso deve ser comunicado à … / … Fiscalização do Departamento Nacional do Trabalho **e** às Delegacias Regionais do Ministério do … / … Delegacias Regionais do Ministério do Trabalho, **Indústria** e Comércio, dentro de 5 (cinco) … | … permitido nesta Seção. Em tais casos, **porém** o excesso deve ser comunicado à … / … Fiscalização do Departamento Nacional do Trabalho **ou** às Delegacias Regionais do Ministério do … / … Delegacias Regionais do Ministério do Trabalho, **Industria** e Comercio, dentro de 5 (cinco) … |
| `art306_cpt` | Art. 306, caput | … àqueles que exercem as funções de **redator-chefe e** secretário, subsecretário, chefe e subchefe de … | … àqueles que exercem as funções de **redator-chefe,** secretário, subsecretário, chefe e subchefe de … |
| `art313_par3` | Art. 313, § 3º | … que trata o presente artigo tem **caráter** puramente declaratório e não implica no … / … implica no reconhecimento de direitos que **decorem** do exercício remunerado e profissional do … | … que trata o presente artigo tem **carater** puramente declaratório e não implica no … / … implica no reconhecimento de direitos que **decorrem** do exercício remunerado e profissional do … |
| `art326_cpt` | Art. 326, caput | … ou pretender exercer as funções de **químico,** é obrigado ao uso da Carteira … / … de químico, é obrigado ao uso **da** Carteira de Trabalho e Previdência Social, … / … Trabalho e Previdência Social, devendo os **profissionais,** que se encontrarem nas condições das … | … ou pretender exercer as funções de **químico** é obrigado ao uso de Carteira … / … de químico é obrigado ao uso **de** Carteira de Trabalho e Previdência Social, … / … Trabalho e Previdência Social, devendo os **profissionais** que se encontrarem nas condições das … |
| `art326_par1` | Art. 326, § 1º | A requisição de **Carteiras** de Trabalho e Previdência Social para … | A requisição de **Carteira** de Trabalho e Previdência Social para … |
| `art326_par1_ali4` | Art. 326, § 1º, d) | ter, se diplomado ‸ estrangeiro, o respectivo diploma revalidado nos … | ter, se diplomado **no** estrangeiro, o respectivo diploma revalidado nos … |
| `art326_par2_ali2` | Art. 326, § 2º, b) | … atestado comprobatório de se achar o **requerente,** na hipótese da alínea "c" do … / … tempo da publicação do Decreto nº **24.693,** de 12 de julho de 1934, … / … no caso de residirem os interessados **os** municípios do interior; | … atestado comprobatório de se achar o **requerente** na hipótese da alínea "c" do … / … tempo da publicação do Decreto nº **24.693** de 12 de julho de 1934, … / … no caso de residirem os interessados **nos** municípios do interior; |
| `art326_par2_ali3` | Art. 326, § 2º, c) | de **três** exemplares de fotografia exigida pelo artigo … / … três exemplares de fotografia exigida pelo **artigo** 329 e de uma folha com … / … exigida pelo artigo 329 e de **uma** folha com as declarações que devam … | de **3 (três)** exemplares de fotografia exigida pelo art. … / … (três) exemplares de fotografia exigida pelo **art.** 329 e de 1 (uma) folha … / … exigida pelo art. 329 e de **1 (uma)** folha com as declarações que devem … |
| `art327_cpt` | Art. 327, caput | … diploma fica sujeito à taxa de **30 cruzeiros.** | … diploma fica sujeito à taxa de **Cr$ 30,00 (trinta cruzeiros).** |
| `art328_cpt` | Art. 328, caput | … registro os diplomas, certificados de diplomas, **cargas** e outros títulos, bem como atestados … / … Secretaria do Estado das Relações Exteriores, **acompanhados** estes últimos da respectiva tradução, feita … | … registro os diplomas, certificados de diplomas, **cartas** e outros títulos, bem como atestados … / … Secretaria do Estado das Relações Exteriores, **companhados** estes últimos da respectiva tradução, feita … |
| `art329_cpt_ali5` | Art. 329, caput, e) | … e o número do registro no **respectivo** Ministério do Trabalho, Indústria e Comércio; / … registro no respectivo Ministério do Trabalho, **Indústria** e Comércio; / … respectivo Ministério do Trabalho, Indústria e **Comércio;** | … e o número do registro no ‸ Ministério do Trabalho, Industria e Comercio; / … do registro no Ministério do Trabalho, **Industria** e Comercio; / … no Ministério do Trabalho, Industria e **Comercio;** |
| `art329_par1u` | Art. 329, Parágrafo único | … se refere o § 1º do **art. 325** deverá, em vez das declarações indicadas … | … se refere o § 1º do ‸ deverá, em vez das declarações indicadas … |
| `art330_cpt` | Art. 330, caput | A **Carteira de Trabalho e Previdência Social,** expedida nos termos desta Seção, é … / … Trabalho e Previdência Social, expedida nos **termos desta Seção,** é obrigatória para o exercício da … / … obrigatória para o exercício da profissão, **substitui** em todos os casos o diploma … | A **carteira profissional,** expedida nos têrmos deste secção, é … / A carteira profissional, expedida nos **têrmos deste secção,** é obrigatória para o exercício da … / … obrigatória para o exercício da profissão, **substitue** em todos os casos o diploma … |
| `art334_cpt_ali2` | Art. 334, caput, b) | … elaboração de pareceres, atestados e projetos **da** especialidade e sua execução, perícia civil … / … de laboratórios ou departamentos químicos, de **indústrias** e empresas comerciais; | … elaboração de pareceres, atestados e projetos **de** especialidade e sua execução, perícia civil … / … de laboratórios ou departamentos químicos, de **indústria** e empresas comerciais; |
| `art343_cpt_ali1` | Art. 343, caput, a) | … trata o art. 326 e seus **parágrafos** 1º e 2º e o art. … | … trata o art. 326 e seus **§§** 1º e 2º e o art. … |
| `art344_cpt` | Art. 344, caput | … auxiliar a fiscalização, no tocante à **observância** da alínea "c" do artigo anterior. | … auxiliar a fiscalização, no tocante à **observação** da alínea "c" do artigo anterior. |
| `art346_cpt_ali3` | Art. 346, caput, c) | … ou o seu registro profissional no **respectivo** Ministério do Trabalho, Indústria e Comércio. / … profissional no respectivo Ministério do Trabalho, **Indústria** e Comércio. / … respectivo Ministério do Trabalho, Indústria e **Comércio.** | … ou o seu registro profissional no ‸ Ministério do Trabalho, Industria e Comercio. / … registro profissional no Ministério do Trabalho, **Industria** e Comercio. / … no Ministério do Trabalho, Industria e **Comercio.** |
| `art349_cpt` | Art. 349, caput | … poderá exceder de 1/3 (um terço) **ao** dos profissionais brasileiros compreendidos nos respectivos … | … poderá exceder de 1/3 (um terço) **aos** dos profissionais brasileiros compreendidos nos respectivos … |
| `art351_par1u` | Art. 351, Parágrafo único | … para impor penalidades as autoridades de **1ª** instância incumbidas da fiscalização dos preceitos … | … para impor penalidades as autoridades de **primeira** instância incumbidas da fiscalização dos preceitos … |
| `art352_par1` | Art. 352, § 1º | … geral de atividades industriais e comerciais **compreendem-se,** além de outras que venham a … / … a ser determinadas em portaria do **do** Ministro do Trabalho, Indústria e Comércio, … / … portaria do do Ministro do Trabalho, **Indústria** e Comércio, as exercidas: | … geral de atividades industriais e comerciais **compreende-se,** além de outras que venham a … / … a ser determinadas em portaria do ‸ Ministro do Trabalho, Industria e Comercio, … / … em portaria do Ministro do Trabalho, **Industria** e Comercio, as exercidas: |
| `art352_par1_ali4` | Art. 352, § 1º, d) | na indústria **de** pesca; | na indústria **da** pesca; |
| `art353_cpt` | Art. 353, caput | … residindo no País há mais de **10 (dez)** anos, tenham cônjuge ou filho brasileiro, … | … residindo no País há mais de **dez** anos, tenham cônjuge ou filho brasileiro, … |
| `art354_cpt` | Art. 354, caput | A proporcionalidade será de **dois terços** de empregados brasileiros, podendo, entretanto, ser … | A proporcionalidade será de **2/3 (dois terços)** de empregados brasileiros, podendo, entretanto, ser … |
| `art355_cpt` | Art. 355, caput | … filiais e agências em que trabalhem **três** ou mais empregados. | … filiais e agências em que trabalhem **3 (três)** ou mais empregados. |
| `art360_cpt` | Art. 360, caput | … repartições competentes do Ministério do Trabalho, **Indústria e Comércio,** de 2 de maio a 30 … | … repartições competentes do Ministério do Trabalho, ‸ de 2 de maio a 30 … |
| `art362_par1` | Art. 362, § 1º | … ano seguinte àquele a que se **referirem** e estarão sujeitas à taxa correspondente … / … à taxa correspondente a 1/10 (um **décimo)** do salário-mínimo regional. Sem elas nenhum … / … eles subordinadas, nem será renovada autorização **à** empresa estrangeira para funcionar no País. | … ano seguinte àquele a que se **referiram** e estarão sujeitas à taxa correspondente … / … à taxa correspondente a 1/10 (um **décimo** do salário-mínimo regional. Sem elas nenhum … / … eles subordinadas, nem será renovada autorização **a** empresa estrangeira para funcionar no País. |
| `art370_cpt` | Art. 370, caput | … a que se refere a Seção **II** deste Capítulo à Delegacia do Trabalho … | … a que se refere a Seção **Il** deste Capítulo à Delegacia do Trabalho … |
| `art377_cpt` | Art. 377, caput | … hipótese alguma, a redução de salário. ‸ | … hipótese alguma, a redução de salário. **I** |
| `art383_cpt` | Art. 383, caput | … prevista no art. 71, § 3º. ‸ | … prevista no art. 71, § 3º. **019) 019)** |
| `art393_cpt` | Art. 393, caput | … últimos meses de trabalho, bem como **aos** direitos e vantagens adquiridos, sendo-lhe ainda … | … últimos meses de trabalho, bem como **os** direitos e vantagens adquiridos, sendo-lhe ainda … |
| `art394-1_cpt_inc2` | Art. 394-A, caput, II | … consideradas insalubres em grau médio ou **mínimo, quando apresentar atestado de saúde, emitido por médico de confiança da mulher, que recomende o afastamento** durante a gestação; | … consideradas insalubres em grau médio ou **mínimo,,** durante a gestação; |
| `art394-1_cpt_inc3` | Art. 394-A, caput, III | atividades consideradas insalubres em qualquer **grau, quando apresentar atestado de saúde, emitido por médico de confiança da mulher, que recomende o afastamento** durante a lactação. | atividades consideradas insalubres em qualquer **grau,,** durante a lactação. |
| `art396_par1` | Art. 396, §1º | … meses poderá ser dilatado, a critério **de** autoridade competente. | … meses poderá ser dilatado, a critério **da** autoridade competente. |
| `art404_cpt` | Art. 404, caput | … entre as 22 (vinte e duas) **horas** e as 5 (cinco) horas. | … entre as 22 (vinte e duas) ‸ e as 5 (cinco) horas. |
| `art405_par3_ali1` | Art. 405, § 3º, a) | prestado de qualquer **modo** em teatros de revista, cinemas, boates, … / … modo em teatros de revista, cinemas, **boates,** cassinos, cabarés, dancings e estabelecimentos análogos; | prestado de qualquer **modo,** em teatros de revista, cinemas, buates, … / … modo, em teatros de revista, cinemas, **buates,** cassinos, cabarés, dancings e estabelecimentos análogos; |
| `art407_par1u` | Art. 407, Parágrafo único | Quando a empresa ‸ tomar as medidas possíveis e recomendadas … | Quando a empresa **não** tomar as medidas possíveis e recomendadas … |
| `art410_cpt` | Art. 410, caput | O Ministro do Trabalho, **Indústria** e Comércio poderá derrogar qualquer proibição … / O Ministro do Trabalho, Indústria e **Comércio** poderá derrogar qualquer proibição decorrente do … / … do quadro a que se refere ‸ alínea "a" do art. 405 quando … | O Ministro do Trabalho, **Industria** e Comercio poderá derrogar qualquer proibição … / O Ministro do Trabalho, Industria e **Comercio** poderá derrogar qualquer proibição decorrente do … / … do quadro a que se refere **a** alínea "a" do art. 405 quando … |
| `art413_cpt_inc1` | Art. 413, caput, I | … de acréscimo salarial, mediante convenção ou **acordo** coletivo nos termos do Título VI … / … mediante convenção ou acordo coletivo nos **termos** do Título VI desta Consolidação, desde … / … horas semanais ou outro inferior legalmente **fixado;** | … de acréscimo salarial, mediante convenção ou **acôrdo** coletivo nos têrmos do Título VI … / … mediante convenção ou acôrdo coletivo nos **têrmos** do Título VI desta Consolidação, desde … / … horas semanais ou outro inferior legalmente **fixada;** |
| `art415_cpt` | Art. 415, caput | … menores de 18 anos, sem distinção **de** sexo, empregados em empresas ou estabelecimentos … | … menores de 18 anos, sem distinção **do** sexo, empregados em empresas ou estabelecimentos … |
| `art416_cpt` | Art. 416, caput | … salvo a hipótese do art. 422. ‸ | … salvo a hipótese do art. 422. **art. 422** |
| `art425_cpt` | Art. 425, caput | … decência pública, bem como das regras **de higiene** e segurança do trabalho. / … como das regras de higiene e **segurança** do trabalho. | … decência pública, bem como das regras **da segurança** e da medicina do trabalho. / … como das regras da segurança e **da medicina** do trabalho. |
| `art441_cpt` | Art. 441, caput | … se refere o item I do **artigo** 405 será revisto bienalmente. | … se refere o item I do **art.** 405 será revisto bienalmente. |
| `art442-2_cpt` | Art. 442-B, caput | … afasta a qualidade de empregado prevista **no art. 3º desta Consolidação.** | … afasta a qualidade de empregado prevista **no.** |
| `art454_par1u` | Art. 454, Parágrafo único | … de reverter em favor do empregado **a** plena propriedade desse invento. | … de reverter em favor do empregado **da** plena propriedade desse invento. |
| `art456_cpt` | Art. 456, caput | … será feita pelas anotações constantes da **Carteira de Trabalho e Previdência Social** ou por instrumento escrito e suprida … | … será feita pelas anotações constantes da **carteira profissional** ou por instrumento escrito e suprida … |
| `art456_par1u` | Art. 456, Parágrafo único | **À** falta de prova ou inexistindo cláusula … / … de prova ou inexistindo cláusula expressa **a** tal respeito, entender-se-á que o empregado … | **A** falta de prova ou inexistindo cláusula … / … de prova ou inexistindo cláusula expressa **e** tal respeito, entender-se-á que o empregado … |
| `art458_par1` | Art. 458, § 1º | Os **valores** atribuídos às prestações in natura deverão … / Os valores atribuídos às prestações **in natura** deverão ser justos e razoáveis, não … / … dos percentuais das parcelas componentes do **salário mínimo (artigos** 81 e 82). | Os **valôres** atribuídos às prestações "in natura" deverão … / Os valôres atribuídos às prestações **"in natura"** deverão ser justos e razoáveis, não … / … dos percentuais das parcelas componentes do **salário-mínimo (arts.** 81 e 82). |
| `art458_par4` | Art. 458, § 4º | … valor da habitação pelo número de **co-ocupantes,** vedada, em qualquer hipótese, a utilização … | … valor da habitação pelo número de **co-habitantes,** vedada, em qualquer hipótese, a utilização … |
| `art460_cpt` | Art. 460, caput | … direito a perceber salário igual ao **daquele** que, na mesma empresa, fizer serviço … / … que, na mesma empresa, fizer serviço **equivalente,** ou do que for habitualmente pago … | … direito a perceber salário igual ao **daquela** que, na mesma empresa, fizer serviço … / … que, na mesma empresa, fizer serviço **equivalente** ou do que for habitualmente pago … |
| `art462_par1` | Art. 462, § 1º | … empregado, o desconto será lícito, desde ‸ que esta possibilidade tenha sido acordada … | … empregado, o desconto será lícito, desde **de** que esta possibilidade tenha sido acordada … |
| `art462_par2` | Art. 462, § 2º | É vedado à **empresa** que mantiver armazém para venda de … / … de mercadorias aos empregados ou serviços **destinados** a proporcionar-lhes prestações in natura exercer … / … ou serviços destinados a proporcionar-lhes prestações ‸ in natura exercer qualquer coação ou … | É vedado à **emprêsa** que mantiver armazém para venda de … / … de mercadorias aos empregados ou serviços **estimados** a proporcionar-lhes prestações " in natura … / … ou serviços estimados a proporcionar-lhes prestações **"** in natura " exercer qualquer coação … |
| `art462_par3` | Art. 462, § 3º | Sempre que não **for** possível o acesso dos empregados a … / … armazéns ou serviços não mantidos pela **empresa,** é lícito à autoridade competente determinar … / … de lucro e sempre em benefício **dos** empregados. | Sempre que não **fôr** possível o acesso dos empregados a … / … armazéns ou serviços não mantidos pela **Emprêsa,** é lícito à autoridade competente determinar … / … de lucro e sempre em benefício **das** empregados. |
| `art468_cpt` | Art. 468, caput | … das respectivas condições por mútuo consentimento, ‸ ainda assim, desde que não resultem, … / … respectivas condições por mútuo consentimento, ainda **assim,** desde que não resultem, direta ou … | … das respectivas condições por mútuo consentimento, **e** ainda assim desde que não resultem, … / … condições por mútuo consentimento, e ainda **assim** desde que não resultem, direta ou … |
| `art469_par1` | Art. 469, § 1º | Não estão compreendidos na proibição deste **artigo** os empregados que exerçam cargos de … / … deste artigo os empregados que exerçam **cargos** de confiança e aqueles cujos contratos … | Não estão compreendidos na proibição deste **artigo:** os empregados que exerçam cargo de … / … deste artigo: os empregados que exerçam **cargo** de confiança e aqueles cujos contratos … |
| `art472_par1` | Art. 472, § 1º | … baixa ou a terminação do encargo ‸ que estava obrigado. | … baixa ou a terminação do encargo **a** que estava obrigado. |
| `art475_par1` | Art. 475, § 1º | … contrato de trabalho, nos termos dos **artigos** 477 e 478, salvo na hipótese … | … contrato de trabalho, nos termos dos **arts.** 477 e 478, salvo na hipótese … |
| `art481_cpt` | Art. 481, caput | … por prazo determinado, que contiverem cláusula **assecuratória** do direito recíproco de rescisão antes … | … por prazo determinado, que contiverem cláusula **asseguratória** do direito recíproco de rescisão antes … |
| `art483_cpt_ali1` | Art. 483, caput, a) | … às suas forças, defesos por lei, **contrário** aos bons costumes, ou alheios ao … | … às suas forças, defesos por lei, **contrários** aos bons costumes, ou alheios ao … |
| `art485_cpt` | Art. 485, caput | … indenização a que se referem os **artigos** 477 e 497. | … indenização a que se referem os **art.** 477 e 497. |
| `art487_cpt_inc2` | Art. 487, caput, II | … mês, ou que tenham mais de **doze** meses de serviço na empresa. | … mês, ou que tenham mais de **12 (doze)** meses de serviço na empresa. |
| `art487_par2` | Art. 487, § 2º | … de aviso prévio por parte do **empregado,** dá ao empregador direito de descontar … / … parte do empregado, dá ao empregador ‸ direito de descontar os salários correspondentes … | … de aviso prévio por parte do **empregado** dá ao empregador o direito de … / … parte do empregado dá ao empregador **o** direito de descontar os salários correspondentes … |
| `art487_par3` | Art. 487, § 3º | … acordo com a média dos últimos **doze** meses de serviço. | … acordo com a média dos últimos **12 (doze)** meses de serviço. |
| `art488_par1u` | Art. 488, Parágrafo único | … (um) dia, na hipótese do inciso **I,** e por 7 (sete) dias corridos, … / … dias corridos, na hipótese do inciso **II** do art. 487 desta Consolidação. | … (um) dia, na hipótese do inciso **l,** e por 7 (sete) dias corridos, … / … dias corridos, na hipótese do inciso **lI** do art. 487 desta Consolidação. |
| `art489_cpt` | Art. 489, caput | … parte notificante reconsiderar o ato, antes **do** seu termo, à outra parte é … | … parte notificante reconsiderar o ato, antes **de** seu termo, à outra parte é … |
| `art489_par1u` | Art. 489, Parágrafo único | … a vigorar, como se o aviso ‸ não tivesse sido dado. | … a vigorar, como se o aviso **prévio** não tivesse sido dado. |
| `art490_cpt` | Art. 490, caput | O **empregado** que, durante o prazo do aviso … | O **empregador** que, durante o prazo do aviso … |
| `art491_cpt` | Art. 491, caput | … das faltas consideradas pela lei como **justa** para a rescisão, perde o direito … | … das faltas consideradas pela lei como **justas** para a rescisão, perde o direito … |
| `art494_cpt` | Art. 494, caput | … se tornará efetiva após o inquérito **em** que se verifique a procedência da … | … se tornará efetiva após o inquérito **e** que se verifique a procedência da … |
| `art495_cpt` | Art. 495, caput | … a que teria direito no período **de** suspensão. | … a que teria direito no período **da** suspensão. |
| `art499_par2` | Art. 499, § 2º | … tempo de serviço nos termos dos **artigos** 477 e 478. | … tempo de serviço nos termos dos **arts.** 477 e 478. |
| `art499_par3` | Art. 499, § 3º | … em dobro da indenização prescrita nos **artigos** 477 e 478. | … em dobro da indenização prescrita nos **arts.** 477 e 478. |
| `art500_cpt` | Art. 500, caput | … Social ou da Justiça do Trabalho. ‸ | … Social ou da Justiça do Trabalho. **(Revigorado com nova redação, pela Lei nº 5.584, de 26.6.1970)** |
| `art501_cpt` | Art. 501, caput | … à vontade do empregador, e para ‸ realização do qual este não concorreu, … | … à vontade do empregador, e para **a** realização do qual este não concorreu, … |
| `art502_cpt_inc1` | Art. 502, caput, I | sendo estável, nos termos dos **artigos** 477 e 478; | sendo estável, nos termos dos **arts.** 477 e 478; |
| `art503_cpt` | Art. 503, caput | … respeitado, em qualquer caso, o salário **mínimo.** | … respeitado, em qualquer caso, o salário **mínimo da região.** |
| `art505_cpt` | Art. 505, caput | … rurais os dispositivos constantes dos Capítulos **I, II** e VI do presente Título. | … rurais os dispositivos constantes dos Capítulos **l, lI** e VI do presente Título. |
| `art511_par1` | Art. 511, § 1º | … empreendem atividades idênticas, similares ou conexas, **constitui** o vínculo social básico que se … | … empreendem atividades idênticas, similares ou conexas, **constitue** o vínculo social básico que se … |
| `art513_cpt_ali1` | Art. 513, caput, a) | representar, perante as autoridades administrativas e **judiciárias,** os interesses gerais da respectiva categoria … / … respectiva categoria ou profissão liberal ou **os** interesses individuais dos associados relativos à … / … os interesses individuais dos associados relativos **à** atividade ou… | representar, perante as autoridades administrativas e **judiciárias** os interesses gerais da respectiva categoria … / … respectiva categoria ou profissão liberal ou ‸ interesses individuais dos associados relativos á … / … ou interesses individuais dos associados relativos **á** atividade ou profi… |
| `art513_cpt_ali4` | Art. 513, caput, d) | colaborar com o Estado, como **órgãos** técnicos e consultivos, no estudo e … / … Estado, como órgãos técnicos e consultivos, **no** estudo e solução de problemas que … / … e consultivos, no estudo e solução **de** problemas que se relacionam com a … | colaborar com o Estado, como **orgãos** técnicos e consultivos, na estudo e … / … Estado, como orgãos técnicos e consultivos, **na** estudo e solução dos problemas que … / … e consultivos, na estudo e solução **dos** problemas que se relacionam com a … |
| `art513_cpt_ali5` | Art. 513, caput, e) | … profissionais ou das profissões liberais representadas. ‸ | … profissionais ou das profissões liberais representadas. **Parágrafo Único. Os sindicatos de empregados terão, outrossim, a prerrogativa de fundar e manter agências de colocação.** |
| `art514_par1u_ali2` | Art. 514, Parágrafo único, b) | fundar e manter escolas **de** alfabetização e pré-vocacionais. / … e manter escolas de alfabetização e **pré-vocacionais.** | fundar e manter escolas **do** alfabetização e prevocacionais. / … e manter escolas do alfabetização e **prevocacionais.** |
| `art515_cpt_ali1` | Art. 515, caput, a) | reunião de **1/3 (um terço),** no mínimo, de empresas legalmente constituídas, … / … terço), no mínimo, de empresas legalmente **constituídas,** sob a forma individual ou de … / … de associação de empregadores; ou de **1/3 (um terço)** dos que integrem a mesma categoria … | reunião de **um terço,** no mínimo, de empresas legalmente constituidas, … / … terço, no mínimo, de empresas legalmente **constituidas,** sob a forma individual ou de … / … de associação de empregadores; ou de **um terço** dos que integrem a mesma categoria … |
| `art517_par2` | Art. 517, § 2º | … lhe for determinada é facultado ao **Sindicato** instituir delegacias ou seções para melhor … / … facultado ao Sindicato instituir delegacias ou **seções** para melhor proteção dos associados e … | … lhe for determinada é facultado ao **sindicato** instituir delegacias ou secções para melhor … / … facultado ao sindicato instituir delegacias ou **secções** para melhor proteção dos associados e … |
| `art518_par1_ali6` | Art. 518, § 1º, f) | as condições em que se dissolverá **a** associação. | as condições em que se dissolverá ‸ associação. |
| `art519_cpt` | Art. 519, caput | … a juízo do Ministro do Trabalho, **Indústria e Comércio,** constituindo elementos para essa apreciação, entre … | … a juízo do Ministro do Trabalho, ‸ constituindo elementos para essa apreciação, entre … |
| `art520_cpt` | Art. 520, caput | Reconhecida como sindicato a associação profissional, **ser-lhe-á** expedida carta de reconhecimento, assinada pelo … / … expedida carta de reconhecimento, assinada pelo **Ministro** do Trabalho, Indústria e Comércio, na … / … será especificada a representação econômica ou **profissional,** conferi… | Reconhecida como sindicato a associação profissional, **ser-Ihe-á** expedida carta de reconhecimento, assinada pelo … / … expedida carta de reconhecimento, assinada pelo **ministro** do Trabalho, Indústria e Comércio, na … / … será especificada a representação econômica ou **profissional** conferid… |
| `art522_par3` | Art. 522, § 3º | **Constituirá** atribuição exclusiva da Diretoria do Sindicato … | **Constituirão** atribuição exclusiva da Diretoria do Sindicato … |
| `art524_par2` | Art. 524, § 2º | … estipulado para a votação, instalar-se-á, em **assembléia eleitoral** pública e permanente, na sede do … / … pública e permanente, na sede do **sindicato,** a mesa apuradora para a qual … / … na sede do sindicato, a mesa **apuradora** para a qual serão enviadas, imediatamente … | … estipulado para a votação, instalar-se-á, em **Assembléia Eleitoral** pública e permanente, na sede do … / … pública e permanente, na sede do **Sindicato,** a mesa apuradora, para a qual … / … na sede do Sindicato, a mesa **apuradora,** para a qual serão enviadas, imediatamente, … |
| `art524_par3` | Art. 524, § 3º | … por membro do Ministério Público do **Trabalho,** ou pessoa de notória idoneidade, designada … / … Trabalho, ou pessoa de notória idoneidade, **designada** pelo Procurador-Geral da Justiça do Trabalho … | … por membro do Ministério Público do **Trabalho** ou pessoa de notória idoneidade, designado … / … Trabalho ou pessoa de notória idoneidade, **designado** pelo Procurador-Geral da Justiça do Trabalho … |
| `art524_par5` | Art. 524, § 5º | … sendo atingido o coeficiente legal para **a** eleição, o Ministério do Trabalho, Indústria … / … a eleição, o Ministério do Trabalho, **Indústria** e Comércio declarará a vacância da … / … o Ministério do Trabalho, Indústria e **Comércio** declarará a vacância da administração, a … | … sendo atingido o coeficiente legal para ‸ eleição, o Ministério do Trabalho, Industria … / … para eleição, o Ministério do Trabalho, **Industria** e Comercio declarará a vacância da … / … o Ministério do Trabalho, Industria e **Comercio** declarará a vacância da administração, a … |
| `art526_cpt` | Art. 526, caput | Os empregados do **sindicato** serão nomeados pela diretoria respectiva ad … / … serão nomeados pela diretoria respectiva ad **referendum** da Assembléia Geral, não podendo recair … / … estiverem nas condições previstas nos itens **"II," "IV," "V," "VI," "VII"** e "VIII" do art. 530 e, … | Os empregados do **Sindicato** serão nomeados pela diretoria respectiva ad … / … serão nomeados pela diretoria respectiva ad **referendum,** da Assembléia Geral, não podendo recair … / … estiverem nas condições previstas nos itens **II, IV, V, Vl, VII** e VlIl do art. 530 e, … |
| `art527_cpt_ali2` | Art. 527, caput, b) | tratando-se de sindicato de **empregados,** ou de agentes ou trabalhadores autônomos … / … trabalhadores autônomos ou de profissionais liberais, **além** do nome, idade, estado civil, nacionalidade, … / … número e a série da respectiva **Carteira de Trabalho e Previdência Social** e o número da ins… | tratando-se de sindicato de **empregados** ou de agentes ou trabalhadores autônomos … / … trabalhadores autônomos ou de profissionais liberais, **alem** do nome, idade, estado civil, nacionalidade, … / … número e a série da respectiva **carteira profissional** e o número da inscrição na … |
| `art529_cpt_ali1` | Art. 529, caput, a) | ter o associado mais de **6 (seis)** meses de inscrição no Quadro Social … | ter o associado mais de **seis** meses de inscrição no Quadro Social … |
| `art529_par1u` | Art. 529, Parágrafo único | … associados o voto nas eleições sindicais. ‸ | … associados o voto nas eleições sindicais. **com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946) com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946) com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946) com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)** |
| `art531_par2` | Art. 531, § 2º | Havendo somente uma chapa **registrada** para as eleições, poderá a Assembléia, … / … registrada para as eleições, poderá a **Assembléia,** em última convocação, ser realizada 2 … / … eleições, poderá a Assembléia, em última **convocação,** ser realizada 2 (duas) horas após … | Havendo somente uma chapa **registada** para as eleições, poderá a assembléia … / … registada para as eleições, poderá a **assembléia** em última convocação ser realizada duas … / … eleições, poderá a assembléia em última **convocação** ser realizada duas horas após à … |
| `art531_par3` | Art. 531, § 3º | Concorrendo mais de uma **chapa,** poderá o Ministério do Trabalho, Indústria … / … o Ministério do Trabalho, Indústria e **Comércio,** designar o Presidente da sessão eleitoral, … / … Trabalho, Indústria e Comércio, designar o **Presidente** da sessão eleitoral, desde que o … | Concorrendo mais de uma **chapa** poderá o Ministério do Trabalho, Indústria … / … o Ministério do Trabalho, Indústria e **Comércio** designar o presidente da sessão eleitoral, … / … Trabalho, Indústria e Comércio designar o **presidente** da sessão eleitoral, desde que o … |
| `art532_cpt` | Art. 532, caput | … do mandato dos dirigentes em exercício. ‸ | … do mandato dos dirigentes em exercício. **com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946, com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946. com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)** |
| `art532_par1` | Art. 532, § 1º | Não havendo protesto na ata da **Assembléia Eleitoral** ou recurso interposto por algum dos … / … algum dos candidatos, dentro de 15 **(quinze) dias,** a contar da data das eleições, … / … data das eleições, a posse da **Diretoria** eleita independerá da aprovação das eleições … | Não havendo protesto na ata da **assembléia eleitoral** ou recurso interposto por algum dos … / … algum dos candidatos, dentro de 15 **dias** a contar da data das eleições, … / … data das eleições, a posse da **diretoria** eleita independerá, da aprovação das, eleições … |
| `art532_par2` | Art. 532, § 2º | **Competirá** à Diretoria em exercício, dentro de … / Competirá à **Diretoria** em exercício, dentro de 30 (trinta) … / … Diretoria em exercício, dentro de 30 **(trinta)** dias da realização das eleições e … | **Competirá,** à diretoria em exercício, dentro de … / Competirá, à **diretoria** em exercício, dentro de 30 dias … / … diretoria em exercício, dentro de 30 ‸ dias da realização das eleições" e … |
| `art532_par4` | Art. 532, § 4º | … parágrafo anterior, a posse da nova **Diretoria** deverá se verificar dentro de 30 … / … deverá se verificar dentro de 30 **(trinta)** dias subsequentes ao término do mandato … | … parágrafo anterior, a posse da nova **diretoria** deverá se verificar dentro de 30 … / … deverá se verificar dentro de 30 ‸ dias subsequentes ao término do mandato … |
| `art534_cpt` | Art. 534, caput | … similares ou conexas, organizarem-se em federação. ‸ | … similares ou conexas, organizarem-se em federação. **com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)** |
| `art534_par1` | Art. 534, § 1º | … profissões em que deva ser constituída ‸ nova entidade, a criação desta não … | … profissões em que deva ser constituída **a** nova entidade, a criação desta não … |
| `art534_par3` | Art. 534, § 3º | É **permitida** a qualquer federação, para o fim … / … determinado município ou região a ela **filiados,** mas a união não terá direito … | É **permitido** a qualquer federação, para o fim … / … determinado município ou região a ela **filiados;** mas a união não terá direito … |
| `art535_par2` | Art. 535, § 2º | … federações de Sindicatos de empregados terão ‸ denominação de: Confederação Nacional dos Trabalhadores … | … federações de Sindicatos de empregados terão **a** denominação de: Confederação Nacional dos Trabalhadores … |
| `art535_par4` | Art. 535, § 4º | … a sindicalização dessas atividades ou profissões. ‸ | … a sindicalização dessas atividades ou profissões. **com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946) com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946) com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946** |
| `art538_cpt_ali3` | Art. 538, caput, c) | Conselho Fiscal. ‸ | Conselho Fiscal. **com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)** |
| `art538_par1` | Art. 538, § 1º | A **diretoria** será constituída no mínimo de 3 … / … (três) membros se comporá o Conselho **Fiscal** os quais serão eleitos pelo Conselho … / … com mandato por 3 (três) anos. ‸ | A **Diretoria** será constituída no mínimo de 3 … / … (três) membros se comporá o Conselho **Fiscal,** os quais serão eleitos pelo Conselho … / … com mandato por 3 (três) anos. **com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)** |
| `art538_par4` | Art. 538, § 4º | … Representantes será formado pelas delegações dos **sindicatos** ou das federações filiadas, constituída cada … / … pelas delegações dos sindicatos ou das **federações** filiadas, constituída cada delegação de 2 … / … constituída cada delegação de 2 (dois) **membros** com mandato por 3 (três) anos… | … Representantes será formado pelas delegações dos **Sindicatos** ou das Federações filiadas, constituída cada … / … pelas delegações dos Sindicatos ou das **Federações** filiadas, constituída cada delegação de 2 … / … constituída cada delegação de 2 (dois) **membros,** com mandato por 3 (três) ano… |
| `art539_cpt` | Art. 539, caput | … II e III do presente Capítulo. ‸ | … II e III do presente Capítulo. **com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)** |
| `art540_cpt` | Art. 540, caput | A **toda empresa** ou indivíduo que exerçam respectivamente atividade … / … desde que satisfaçam as exigências desta **Lei,** assiste o direito de ser admitido … / … o direito de ser admitido no **Sindicato** da respectiva categoria, salvo o caso … | A **tôda emprêsa,** ou indivíduo que exerçam respectivamente atividade … / … desde que satisfaçam as exigências desta **lei,** assiste o direito de ser admitido … / … o direito de ser admitido no **sindicato** da respectiva categoria. |
| `art540_par2` | Art. 540, § 2º | … contribuição, não podendo, entretanto, exercer cargo **da** administração sindical ou de representação econômica … | … contribuição, não podendo, entretanto, exercer cargo **de** administração sindical ou de representação econômica … |
| `art541_par1u` | Art. 541, Parágrafo único | … que se refere o art. 577. ‸ | … que se refere o art. 577. **com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)** |
| `art542_cpt` | Art. 542, caput | … ou profissão recorrer, dentro de 30 **(trinta)** dias, para autoridade competente do Ministério … / … dentro de 30 (trinta) dias, para ‸ autoridade competente do Ministério do Trabalho, … / … Ministério do Trabalho, Indústria e Comércio. ‸ | … ou profissão recorrer, dentro de 30 ‸ dias, para a autoridade competente do … / … recorrer, dentro de 30 dias, para **a** autoridade competente do Ministério do Trabalho, … / … Ministério do Trabalho, Indústria e Comércio. **com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)** |
| `art543_par6` | Art. 543, § 6º | A **empresa** que, por qualquer modo, procurar impedir … / … empresa que, por qualquer modo, procurar **impedir** que o empregado se associe a … | A **emprêsa** que, por qualquer modo, procurar impedi … / … emprêsa que, por qualquer modo, procurar **impedi** que o empregado se associe a … |
| `art544_cpt_inc9` | Art. 544, caput, IX | na concessão de bolsas de **estudos** para si ou para seus filhos, … / … obedecida a legislação que regule a **matéria.** | na concessão de bolsas de **estudo** para si ou para seus filhos, … / … obedecida a legislação que regule a **matéria.)** |
| `art545_par1u` | Art. 545, Parágrafo único | … descontado deverá ser feito até o **(10º)** décimo dia subsequente ao do desconto, … | … descontado deverá ser feito até o ‸ décimo dia subsequente ao do desconto, … |
| `art547_cpt` | Art. 547, caput | … se tratando de atividades não econômicas. ‸ | … se tratando de atividades não econômicas. **com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)** |
| `art548_cpt_ali1` | Art. 548, caput, a) | … e arrecadadas na forma do Capítulo **III** deste Título; | … e arrecadadas na forma do Capítulo **lIl** deste Título; |
| `art549_par1` | Art. 549, § 1º | … prévia pela Caixa Econômica Federal ou **pelo** Banco Nacional da Habitação ou, ainda, … | … prévia pela Caixa Econômica Federal ou **pele** Banco Nacional da Habitação ou, ainda, … |
| `art549_par4` | Art. 549, § 4º | Nas hipóteses previstas **nos §§** 2º e 3º a decisão somente … | Nas hipóteses previstas **no §** 2º e 3º a decisão somente … |
| `art549_par7` | Art. 549, § 7º | … nos orçamentos anuais das entidades sindicais. ‸ | … nos orçamentos anuais das entidades sindicais. **com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946) com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)** |
| `art550_par2` | Art. 550, § 2º | … apresentarem insuficientes para o atendimento das **despesas** ou não acrescidas nos orçamentos correntes, … / … o atendimento das despesas ou não **acrescidas** nos orçamentos correntes, poderão ser ajustadas … | … apresentarem insuficientes para o atendimento das **despesas,** ou não incluídas nos orçamentos correntes, … / … o atendimento das despesas, ou não **incluídas** nos orçamentos correntes, poderão ser ajustadas … |
| `art550_par3_ali2` | Art. 550, § 3º, b) | … para as quais não se tenha **consignado** crédito específico. | … para as quais não se tenha **cosignado** crédito específico. |
| `art550_par5` | Art. 550, § 5º | … receitas arrecadadas e as despesas compromissadas. ‸ | … receitas arrecadadas e as despesas compromissadas. **com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)** |
| `art551_par3` | Art. 551, § 3º | … do livro Diário, encadernado, como folhas **seguidas** e tipograficamente numeradas, para a escrituração, … | … do livro Diário, encadernado, como folhas **seguida** e tipograficamente numeradas, para a escrituração, … |
| `art551_par7` | Art. 551, § 7º | … atenderão às mesmas formalidades exigidas para **o** livro Diário, inclusive no que se … | … atenderão às mesmas formalidades exigidas para **a** livro Diário, inclusive no que se … |
| `art553_cpt_ali2` | Art. 553, caput, b) | … diretores por prazo não superior a **trinta** dias; | … diretores por prazo não superior a **30 (trinta)** dias; |
| `art553_cpt_ali4` | Art. 553, caput, d) | fechamento de **sindicato, federação** ou confederação por prazo nunca superior … / fechamento de sindicato, federação ou **confederação** por prazo nunca superior a seis … / … confederação por prazo nunca superior a **seis** meses; | fechamento de **Sindicato, Federação** ou Confederação por prazo nunca superior … / fechamento de Sindicato, Federação ou **Confederação** por prazo nunca superior a 6 … / … Confederação por prazo nunca superior a **6 (seis)** meses; |
| `art553_par2` | Art. 553, § 2º | … preventivo de cargo ou representação sindicais ‸ seus exercentes, com fundamento em elementos … / … do fato e da autoria denunciados. ‸ | … preventivo de cargo ou representação sindicais **de** seus exercentes, com fundamento em elementos … / … do fato e da autoria denunciados. **com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)** |
| `art554_cpt` | Art. 554, caput | **Destituída** a administração na hipótese da alínea … / … a administração na hipótese da alínea **"c"** do artigo anterior, o Ministro do … / … alínea "c" do artigo anterior, o **Ministro** do Trabalho, Indústria e Comércio nomeará … | **Destituida** a administração na hipótese da alínea … / … a administração na hipótese da alínea **c** do artigo anterior, o ministro do … / … alínea c do artigo anterior, o **ministro** do Trabalho, Indústria e Comércio nomeará … |
| `art555_cpt_ali1` | Art. 555, caput, a) | … constituição e funcionamento estabelecidas nesta Lei; ‸ | … constituição e funcionamento estabelecidas nesta Lei; **com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)** |
| `art556_cpt` | Art. 556, caput | … não importará no cancelamento de seu **registro,** nem, consequentemente, a sua dissolução, que … / … que regulam a dissolução das associações **civis.** | … não importará no cancelamento de seu **registo,** nem, consequentemente, a sua dissolução, que … / … que regulam a dissolução das associações **civís.** |
| `art557_cpt` | Art. 557, caput | … trata o art. 553 serão impostas: ‸ | … trata o art. 553 serão impostas: **Redação restabelecida pelo Decreto-lei nº 8.987-A, de 1946** |
| `art557_cpt_ali1` | Art. 557, caput, a) | as das alíneas **"a"** e "b," pelo Delegado Regional do … / as das alíneas "a" e **"b,"** pelo Delegado Regional do Trabalho, com … / … das alíneas "a" e "b," pelo **Delegado Regional** do Trabalho, com recurso para o … | as das alíneas **a** e b, pelo diretor geral do … / as das alíneas a e **b,** pelo diretor geral do Departamento Nacional … / … das alíneas a e b, pelo **diretor geral do Departamento Nacional** do Trabalho, com recurso para o … |
| `art557_cpt_ali2` | Art. 557, caput, b) | as demais, pelo **Ministro** de Estado. / as demais, pelo Ministro de Estado. ‸ | as demais, pelo **ministro** de Estado. Redação restabelecida pelo Decreto-lei … / as demais, pelo ministro de Estado. **Redação restabelecida pelo Decreto-lei nº 8.987-A, de 1946** |
| `art557_par1` | Art. 557, § 1º | Quando se **tratar** de associações de grau superior, as … / … superior, as penalidades serão impostas pelo **Ministro** de Estado, salvo se a pena … / … Estado, salvo se a pena for **de** cassação da carta de reconhecimento de … | Quando se **trata** de associações de grau superior, as … / … superior, as penalidades serão impostas pelo **ministro** de Estado, salvo se a pena … / … Estado, salvo se a pena for **da** cassação da carta de reconhecimento de … |
| `art557_par2` | Art. 557, § 2º | … que seja assegurada defesa ao acusado. ‸ | … que seja assegurada defesa ao acusado. **Redação restabelecida pelo Decreto-lei nº 8.987-A, de 1946** |
| `art559_cpt` | Art. 559, caput | … mediante proposta do Ministro do Trabalho, **Indústria e Comércio,** fundada em razões de utilidade pública, … / … "d" do art. 513 deste Capítulo. ‸ | … mediante proposta do Ministro do Trabalho, ‸ fundada em razões de utilidade pública, … / … "d" do art. 513 deste Capítulo. **com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)** |
| `art562_cpt` | Art. 562, caput | … das entidades sindicais de grau superior. ‸ | … das entidades sindicais de grau superior. **om vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)** |
| `art564_cpt` | Art. 564, caput | … indiretamente, o exercício de atividade econômica. ‸ | … indiretamente, o exercício de atividade econômica. **com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)** |
| `art566_par1u` | Art. 566, Parágrafo único | … da União, dos Estados e Municípios. ‸ | … da União, dos Estados e Municípios. **com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)** |
| `art570_cpt` | Art. 570, caput | Os **Sindicatos** constituir-se-ão, normalmente, por categorias econômicas ou … / … constituir-se-ão, normalmente, por categorias econômicas ou **profissionais** específicas, na conformidade da discriminação do … / … específicas, na conformidade da discriminação do **Quadro de Atividades** e Profis… | Os **sindicatos** constituir-se-ão, normalmente, por categorias econômicas ou … / … constituir-se-ão, normalmente, por categorias econômicas ou **profissionais,** específicas, na conformidade da discriminação do … / … específicas, na conformidade da discriminação do **quadro das atividades** e prof… |
| `art570_par1u` | Art. 570, Parágrafo único | … constante do Quadro de Atividades e **Profissões.** | … constante do Quadro de Atividades e **Profissões., com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)** |
| `art571_cpt` | Art. 571, caput | … desde que o novo sindicato, a **juízo** da Comissão do Enquadramento Sindical, ofereça … / … regular e de ação sindical eficiente. ‸ | … desde que o novo sindicato, a **juizo** da Comissão do Enquadramento Sindical, ofereça … / … regular e de ação sindical eficiente. **com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)** |
| `art572_cpt` | Art. 572, caput | Os **Sindicatos** que se constituírem por categorias similares … / Os Sindicatos que se **constituírem** por categorias similares ou conexas, nos … / … adotarão denominação em que fiquem, tanto **quanto possível,** explicitamente mencionadas as atividades ou profissões … | Os **sindicatos** que se constituirem por categorias similares … / Os sindicatos que se **constituirem** por categorias similares ou conexas, nos … / … adotarão denominação em que fiquem, tanto **como possivel,** explicitamente mencionadas as atividades ou profissões … |
| `art574_cpt` | Art. 574, caput | … das empresas congêneres, de tipo diferente. ‸ | … das empresas congêneres, de tipo diferente. **com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)** |
| `art574_par1u` | Art. 574, Parágrafo único | Compete à Comissão **do** Enquadramento Sindical definir, de modo genérico, … / … modo genérico, com a aprovação do **Ministro** do Trabalho, Indústria e Comércio, a … / … das empresas industriais de tipo artesanal. ‸ | Compete à Comissão **de** Enquadramento Sindical definir, de modo genérico, … / … modo genérico, com a aprovação do **ministro** do Trabalho, Indústria e Comércio, a … / … das empresas industriais de tipo artesanal. **com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)** |
| `art575_par2` | Art. 575, § 2º | … à aprovação do Ministro do Trabalho, **Indústria** e Comércio. / … do Ministro do Trabalho, Indústria e **Comércio.** | … à aprovação do Ministro do Trabalho, **Industria** e Comercio. com vigência suspensa pelo … / … do Ministro do Trabalho, Industria e **Comercio. com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946) com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)** |
| `art576_cpt_inc2` | Art. 576, caput, II | 1 (um) representante do **Deparatamento** Nacional de Mão-de-Obra; | 1 (um) representante do **Departamento** Nacional de Mão-de-Obra; |
| `art579_cpt` | Art. 579, caput | … disposto no art. 591 desta Consolidação. ‸ | … disposto no art. 591 desta Consolidação. **com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946) 50,00** |
| `art580_cpt_inc1` | Art. 580, caput, I | **na** importância correspondente à remuneração de um … / … seja a forma da referida remuneração; ‸ | **Na** importância correspondente à remuneração de um … / … seja a forma da referida remuneração; **Il-para os agentes ou trabalhadores autônomos e para os profissionais liberais, numa importância correspondente a 30% (trinta por cento) do maior valor-de-referência fixado pelo Poder Executivo, vige… |
| `art580_par3` | Art. 580, § 3º | É **fixado** em 60% (sessenta por cento) do … / … 800.000 (oitocentas mil) vezes o maior **valor-de-referência** para efeito do cálculo da contribuição … / … cálculo da contribuição máxima, respeitada a **tabela** progressiva constante do item III. | É **fixada** em 60% (sessenta por cento) do … / … 800.000 (oitocentas mil) vezes o maior **valor-de-referência,** para efeito do cálculo da contribuição … / … cálculo da contribuição máxima, respeitada a **Tabela** progressiva constante do item III. |
| `art580_par5` | Art. 580, § 5º | … obrigadas ao registro de capital social, **considerarão** como capital, para efeito do cálculo … | … obrigadas ao registro de capital social, **consideração,** como capital, para efeito do cálculo … |
| `art580_par6` | Art. 580, § 6º | … exercem atividade econômica com fins lucrativos. ‸ | … exercem atividade econômica com fins lucrativos. **com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946) com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946) com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)** |
| `art581_cpt` | Art. 581, caput | … das correspondentes operações econômicas, fazendo a **devida** comunicação às Delegacias Regionais do Trabalho, … / … às Delegacias Regionais do Trabalho, conforme **a** localidade da sede da empresa, sucursais, … | … das correspondentes operações econômicas, fazendo a **devid a** comunicação às Delegacias Regionais do Trabalho, … / … às Delegacias Regionais do Trabalho, conforme ‸ localidade da sede da empresa, sucursais, … |
| `art583_par2` | Art. 583, § 2º | … contribuição sindical será remetido ao respectivo **sindicato;** na falta deste, à correspondente entidade … / … o caso, ao Ministério do Trabalho. ‸ | … contribuição sindical será remetido ao respectivo **Sindicato;** na falta deste, à correspondente entidade … / … o caso, ao Ministério do Trabalho. **com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)** |
| `art585_par1u` | Art. 585, Parágrafo único | … de quitação da contribuição, dada por **Sindicato** de profissionais liberais, o empregador deixará … / … desconto a que se refere o **art.** 582. / … que se refere o art. 582. ‸ | … de quitação da contribuição, dada por **sindicato** de profissionais liberais, o empregador deixará … / … desconto a que se refere o **Art.** 582. com vigência suspensa pelo Decreto-lei … / … que se refere o Art. 582. **com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946) com vigência susp… |
| `art587_cpt` | Art. 587, caput | … para o exercício da respectiva atividade. ‸ | … para o exercício da respectiva atividade. **com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946) com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946) com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)** |
| `art589_cpt` | Art. 589, caput | … instruções que forem expedidas pelo Ministro **no** Trabalho: | … instruções que forem expedidas pelo Ministro **do** Trabalho: |
| `art592_cpt` | Art. 592, caput | … sindicatos, na conformidade dos respectivos estatutos, **visando** aos seguintes objetivos: | … sindicatos, na conformidade dos respectivos estatutos, **usando** aos seguintes objetivos: |
| `art592_cpt_inc2_ali12` | Art. 592, caput, II, l) | prevenção de acidentes **ao** trabalho; | prevenção de acidentes **do** trabalho; |
| `art592_cpt_inc2_ali13` | Art. 592, caput, II, m) | finalidades **desportivas** e sociais; | finalidades **deportivas** e sociais; |
| `art592_cpt_inc2_ali14` | Art. 592, caput, II, n) | educação e formação **profissional;** | educação e formação **profissicinal.** |
| `art592_cpt_inc3_ali6` | Art. 592, caput, III, f) | **bibliotecas;** | **bibiotecas;** |
| `art592_cpt_inc4_ali1` | Art. 592, caput, IV, a) | **assistência** técnica e jurídica; | **auisténcia** técnica e jurídica; |
| `art592_par2` | Art. 592, § 2º | … sindicatos poderão destacar, em seus orçamentos **anuais** até 20% (vinte por cento) dos … / … em seus orçamentos anuais até 20% **(vinte** por cento) dos recursos da contribuição … / … por cento) dos recursos da contribuição **sindical,** para o custeio das suas atividades … | … sindicatos poderão destacar, em seus orçamentos **anuais,** até 20% (vinco por cento) dos … / … em seus orçamentos anuais, até 20% **(vinco** por cento) dos recursos da contribuição … / … por cento) dos recursos da contribuição **sindical** para o custeio das suas atividades … |
| `art598_cpt` | Art. 598, caput | … de Cr$ 10,00 (dez cruzeiros) a ‸ 10.000,00 (dez mil cruzeiros) pelas infrações … / … (dez mil cruzeiros) pelas infrações deste **capítulo** impostas no Distrito Federal pela autoridade … / … autoridades regionais do Ministério do Trabalho, **Indústria** e Comércio. | … de Cr$ 10,00 (dez cruzeiros) a **Cr$** 10.000,00 (dez mil cruzeiros) pelas infrações … / … (dez mil cruzeiros) pelas infrações deste **Capítulo** impostas no Distrito Federal pela autoridade … / … autoridades regionais do Ministério do Trabalho, **Industria** e Comercio. |
| `art600_cpt` | Art. 600, caput | … do prazo referido neste Capítulo, quando **espontâneo** será acrescido da multa de 10% … / … de 10% (dez por cento), nos **trinta** primeiros dias, com o adicional de … / … além de juros de mora de **1%** (um por cento) ao mês e … | … do prazo referido neste Capítulo, quando **espontâneo,** será acrescido da multa de 10% … / … de 10% (dez por cento), nos **30 (trinta)** primeiros dias, com o adicional de … / … além de juros de mora de **1 %** (um por cento) ao mês e … |
| `art603_cpt` | Art. 603, caput | … pagamentos, sob pena da multa cabível. ‸ | … pagamentos, sob pena da multa cabível. **A** |
| `art605_cpt` | Art. 605, caput | … publicação de editais concernentes ao recolhimento **da contribuição** sindical, durante 3 (três) dias, nos … / … dias da data fixada para depósito **bancário.** | … publicação de editais concernentes ao recolhimento **do imposto** sindical, durante 3 (três) dias, nos … / … dias da data fixada para depósito **bancário., com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946) com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)** |
| `art606_cpt` | Art. 606, caput | … dívida a certidão expedida pelas autoridades ‸ do Ministério do Trabalho e Previdência … / … do Ministério do Trabalho e Previdência **social.** | … dívida a certidão expedida pelas autoridades **regionais** do Ministério do Trabalho e Previdência … / … do Ministério do Trabalho e Previdência **Social. com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)** |
| `art606_par1` | Art. 606, § 1º | O **Ministério** do Trabalho, Indústria e Comércio baixará … / … das quais deverá constar a individualização **do** contribuinte, a indicação do débito e … | O **Ministro** do Trabalho, Indústria e Comércio baixará … / … das quais deverá constar a individualização **de** contribuinte, a indicação do débito e … |
| `art606_par2` | Art. 606, § 2º | … os fins da cobrança judicial do **contribuição sindical** são extensivos às entidades sindicais, com … / … foro especial, os privilégios da Fazenda **Pública** para a cobrança da dívida ativa. / … os privilégios da Fazenda Pública para **a** cobrança da dívida ativa. | … os fins da cobrança judicial do **imposto sindical,** são extensivos às entidades sindicais, com … / … foro especial, os privilégios da Fazenda **Pública,** para cobrança da dívida ativa. / … os privilégios da Fazenda Pública, para ‸ cobrança da dívida ativa. |
| `art607_cpt` | Art. 607, caput | … ou autárquicas a prova da quitação **da respectiva contribuição** sindical e a de recolhimento da … / … contribuição sindical e a de recolhimento **da contribuição** sindical, descontada dos respectivos empregados. / … a de recolhimento da contribuição sindical, **descontada** dos respectivos emp… | … ou autárquicas a prova da quitação **do respectivo imposto** sindical e a de recolhimento do … / … imposto sindical e a de recolhimento **do imposto** sindical, descontado dos respectivos empregados. / … a de recolhimento do imposto sindical, **descontado** dos respectivos empregados. |
| `art608_cpt` | Art. 608, caput | … sejam exibidas as provas de quitação **da contribuição** sindical, na forma do artigo anterior. | … sejam exibidas as provas de quitação **do imposto** sindical, na forma do artigo anterior. |
| `art608_par1u` | Art. 608, Parágrafo único | A **não-observância** do disposto neste artigo acarretará, de … / … referidos, bem como dos mencionados no **art.** 607. | A **não observância** do disposto neste artigo acarretará, de … / … referidos, bem como dos mencionados no **artigo** 607. |
| `art611_cpt` | Art. 611, caput | Convenção Coletiva de Trabalho é o **acordo** de caráter normativo, pelo qual dois … / … das respectivas representações, às relações individuais **do** trabalho. | Convenção Coletiva de Trabalho é o **acôrdo** de caráter normativo, pelo qual dois … / … das respectivas representações, às relações individuais **de** trabalho. |
| `art611_par1` | Art. 611, § 1º | … Acordos Coletivos com uma ou mais **empresas** da correspondente categoria econômica, que estipulem … / … de trabalho, aplicáveis no âmbito da **empresa** ou das empresas acordantes às respectivas … / … no âmbito da empresa ou das **empresas** acordantes às respectivas relações de trabalho. | … Acordos Coletivos com uma ou mais **emprêsas** da correspondente categoria econômica, que estipulem … / … de trabalho, aplicáveis no âmbito da **emprêsa** ou das acordantes respectivas relações de … / … no âmbito da emprêsa ou das ‸ acordantes respectivas relações de trabalho. |
| `art611_par2` | Art. 611, § 2º | As Federações e, na falta **destas,** as Confederações representativas de categorias econômicas … | As Federações e, na falta **desta,** as Confederações representativas de categorias econômicas … |
| `art612_cpt` | Art. 612, caput | … de Assembléia Geral especialmente convocada para **esse** fim, consoante o disposto nos respectivos … / … e dos interessados, no caso de **Acordo** e, em segunda, de 1/3 (um … / … e, em segunda, de 1/3 (um **terço)** dos membros. | … de Assembléia Geral especialmente convocada para **êsse** fim, consoante o disposto nos respectivos … / … e dos interessados, no caso de **Acôrdo,** e, em segunda, de 1/3 (um … / … e, em segunda, de 1/3 (um **têrço)** dos mesmos. |
| `art613_cpt_inc5` | Art. 613, caput, V | **normas** para a conciliação das divergências surgidas … / normas para a conciliação das divergências **surgidas** entre os convenentes por motivos da … | **Normas** para a conciliação das divergências sugeridas … / Normas para a conciliação das divergências **sugeridas** entre os convenentes por motivos da … |
| `art614_par2` | Art. 614, § 2º | … Convenções e dos Acordos deverão ser **afixadas** de modo visível, pelos Sindicatos convenentes, … / … respectivas sedes e nos estabelecimentos das **empresas** compreendidas no seu campo de aplicação, … | … Convenções e dos Acordos deverão ser **afixados** de modo visível, pelos Sindicatos convenentes, … / … respectivas sedes e nos estabelecimentos das **emprêsas** compreendidas no seu campo de aplicação, … |
| `art615_par2` | Art. 615, § 2º | As modificações **introduzidas** em Convenção ou Acordo, por força … / As modificações introduzidas em Convenção ou **Acordo,** por força de revisão ou de … / … introduzidas em Convenção ou Acordo, por **força** de revisão ou de revogação parcial … | As modificações **introduzidos** em Convenção ou Acôrdo, por fôrça … / As modificações introduzidos em Convenção ou **Acôrdo,** por fôrça de revisão ou de … / … introduzidos em Convenção ou Acôrdo, por **fôrça** de revisão ou de revogação parcial … |
| `art616_par2` | Art. 616, § 2º | … Trabalho ou órgãos regionais do Ministério **do** Trabalho e Previdência Social ou se … / … do Ministério do Trabalho e Previdência **Social** ou se malograr a negociação entabulada, … / … Social ou se malograr a negociação **entabulada,** é facultada aos Sindicatos ou empresas … | … Trabalho ou órgãos regionais do Ministério **de** Trabalho e Previdência Social, ou se … / … do Ministério de Trabalho e Previdência **Social,** ou se malograr a negociação entabolada, … / … Social, ou se malograr a negociação **entabolada,** é facultada aos Sindicatos ou emprêsas … |
| `art618_cpt` | Art. 618, caput | As **empresas** e instituições que não estiverem acrescidas … / … empresas e instituições que não estiverem **acrescidas** no enquadramento sindical a que se … / … art. 577 desta Consolidação poderão celebrar **Acordos** Coletivos de Trabalho com os Sindicatos … | As **emprêsas** e instituições que não estiverem incluídas … / … emprêsas e instituições que não estiverem **incluídas** no enquadramento sindical a que se … / … art. 577 desta Consolidação poderão celebrar **Acôrdos** Coletivos de Trabalho com os Sindicatos … |
| `art621_cpt` | Art. 621, caput | As Convenções e os Acordos poderão **incluir,** entre suas cláusulas, disposição sobre a … / … os Acordos poderão incluir, entre suas **cláusulas,** disposição sobre a constituição e funcionamento … / … poderão incluir, entre suas cláusulas, disposição **sobre** a constituição e funcionamento de co… | As Convenções e os Acordos poderão **incluir** entre suas cláusulas disposição sôbre a … / … os Acordos poderão incluir entre suas **cláusulas** disposição sôbre a constituição e funcionamento … / … poderão incluir entre suas cláusulas disposição **sôbre** a constituição e funcionamento de comissõe… |
| `art625-1_cpt` | Art. 625-A, caput | … Conciliação Prévia, de composição paritária, com **representantes** dos empregados e dos empregadores, com … / … conciliar os conflitos individuais do trabalho. ‸ | … Conciliação Prévia, de composição paritária, com **representante** dos empregados e dos empregadores, com … / … conciliar os conflitos individuais do trabalho. **Parágrafo único. As Comissões referidas no caput deste artigo poderão ser constituídas por grupos de empresas ou ter caráter intersindi… |
| `art625-2_cpt_inc1` | Art. 625-B, caput, I | … membros será indicada pelo empregador e **a** outra metade eleita pelos empregados, em … / … outra metade eleita pelos empregados, em **escrutínio secreto,** fiscalizado pelo sindicato da categoria profissional; / … em escrutínio secreto, fiscalizado pelo sindicato **da** categoria profissional; | … membros será indicada pelo empregador e ‸ outra metade eleita pelos empregados, em … / … outra metade eleita pelos empregados, em **escrutínio,secreto,** fiscalizado pelo sindicato de categoria profissional; / … empregados, em escrutínio,secreto, fiscalizado pelo sindicato **de** categoria profis… |
| `art625-4_par3` | Art. 625-D, § 3º | … será a circunstância declarada na petição **inicial** da ação intentada perante a Justiça … | … será a circunstância declarada na petição ‸ da ação intentada perante a Justiça … |
| `art625-4_par4` | Art. 625-D, § 4º | … o interessado optará por uma delas **para** submeter a sua demanda, sendo competente … | … o interessado optará por uma delas ‸ submeter a sua demanda, sendo competente … |
| `art628_par2` | Art. 628, § 2º | … registrará o agente da inspeção sua **vista** ao estabelecimento, declarando a data e … / … bem como o resultado da inspeção, **nele** consignando, se for o caso, todas … / … resultado da inspeção, nele consignando, se **for** o caso, todas as irregularidades verificadas … | … registrará o agente da inspeção sua **visita** ao estabelecimento, declarando a data e … / … bem como o resultado da inspeção, **nêle** consignando, se fôr o caso, tôdas … / … resultado da inspeção, nêle consignando, se **fôr** o caso, tôdas as irregularidades verificadas … |
| `art628_par3` | Art. 628, § 3º | Comprovada **a má-fé** do agente da inspeção, quanto à … / … de qualquer elemento no livro, responderá **ele** por falta grave no cumprimento do … / … suspensão até 30 (trinta) dias, instaurando-se, **obrigatoriamente,** em caso de reincidência, inquérito administrativo. | Comprovada **má fé** do agente da inspeção, quanto à … / … de qualquer elemento no livro, responderá **êle** por falta grave no cumprimento do … / … suspensão até 30 (trinta) dias, instaurando-se, **obrigatòriamente,** em caso de reincidência, inquérito administrativo. |
| `art630_par2` | Art. 630, § 2º | A credencial a que se refere **este** artigo deverá ser devolvida para inutilização, … / … para inutilização, sob as penas da **lei,** em casos de provimento em outro … / … penas da lei, em casos de **provimento** em outro cargo público, exoneração ou … | A credencial a que se refere **êste** artigo deverá ser devolvida para inutilização, … / … para inutilização, sob as penas da **lei** em casos de provimentos em outro … / … penas da lei em casos de **provimentos** em outro cargo público, exoneração ou … |
| `art630_par3` | Art. 630, § 3º | … da inspeção terá livre acesso a **todas as** dependências dos estabelecimentos sujeitos ao regime … / … ao regime da legislação, sendo as **empresas,** por seus dirigentes ou prepostos, obrigadas … / … empresas, por seus dirigentes ou prepostos, **obrigadas** a prestar-lhes os esclarecimentos nec… | … da inspeção terá livre acesso a **tôdas** dependências dos estabelecimentos sujeitos ao regime … / … ao regime da legislação, sendo as **emprêsas,** por seus dirigentes ou prepostos, obrigados … / … emprêsas, por seus dirigentes ou prepostos, **obrigados** a prestar-lhes os esclarecimentos necess… |
| `art630_par4` | Art. 630, § 4º | … da lei nos locais de trabalho, **somente** se admitindo, por exceção, a critério … / … sejam os mesmos apresentados em dia **e** hora previamente fixados pelo agente da … / … mesmos apresentados em dia e hora **previamente** fixados pelo agente da inspeção. | … da lei nos locais de trabalho, **sòmente** se admitindo, por exceção, a critério … / … sejam os mesmos apresentados em dia ‸ hora prèviamente fixados pelo agente da … / … os mesmos apresentados em dia hora **prèviamente** fixados pelo agente da inspeção. |
| `art630_par6` | Art. 630, § 6º | … a multa de valor igual a **½** salário mínimo regional até 5 (cinco) … / … salário mínimo regional até 5 (cinco) **vezes esse** salário, levando-se em conta, além das … | … a multa de valor igual a **meio (1/2)** salário mínimo regional até 5 (cinco) … / … salário mínimo regional até 5 (cinco) **vêzes êsse** salário, levando-se em conta, além das … |
| `art635_cpt` | Art. 635, caput | De **toda** decisão que impuser multa por infração … / … e não havendo forma especial de **processo,** caberá recurso para Diretor-Geral do Departamento … / … especial de processo, caberá recurso para ‸ Diretor-Geral do Departamento ou Serviço do … | De **tôda** decisão que impuser multa por infração … / … e não havendo forma especial de **processo** caberá recurso para o Diretor-Geral Departamento … / … especial de processo caberá recurso para **o** Diretor-Geral Departamento ou Serviço do Ministério … |
| `art636_par2` | Art. 636, § 2º | … será realizada por meio de edital, **publicado** no órgão oficial, quando o infrator … | … será realizada por meio de edital, **publicada** no órgão oficial, quando o infrator … |
| `art636_par4` | Art. 636, § 4º | As guias de depósito **ou** recolhimento serão emitidas em 3 (três) … / … e o recolhimento da multa deverá **proceder-se** dentro de 5 (cinco) dias às … / … a receita a crédito do Ministério **do** Trabalho e Previdência Social. | As guias de depósito **eu** recolhimento serão emitidas em 3 (três) … / … e o recolhimento da multa deverá **preceder-se** dentro de 5 (cinco) dias às … / … a receita a crédito do Ministério **da** Trabalho e Previdência Social. |
| `art640_cpt` | Art. 640, caput | … a cobrança amigável das multas antes **do** encaminhamento dos processos à cobrança executiva. | … a cobrança amigável das multas antes ‸ encaminhamento dos processos à cobrança executiva. |
| `art643_par2` | Art. 643, § 2º | … a acidentes do trabalho continuam sujeitas **à** justiça ordinária, na forma do Decreto … / … justiça ordinária, na forma do Decreto **nº** 24.637, de 10 de julho de … | … a acidentes do trabalho continuam sujeitas **a** justiça ordinária, na forma do Decreto … / … justiça ordinária, na forma do Decreto **n.** 24.637, de 10 de julho de … |
| `art654_par3` | Art. 654, § 3º | Os **Juízes Substitutos** serão nomeados após aprovação em concurso … / … do Trabalho da Região, válido por **dois** anos e prorrogável, a critério do … | Os **juízes substitutos** serão nomeados após aprovação em concurso … / … do Trabalho da Região, válido por **2 (dois)** anos e prorrogável, a critério do … |
| `art654_par5` | Art. 654, § 5º | O preenchimento dos cargos **de Presidente** de Junta, vagos ou criados por … / … de Presidente de Junta, vagos ou **criados** por lei, será feito dentro de … | O preenchimento dos cargos **do presidente** de Junta, vagos ou criadas por … / … do presidente de Junta, vagos ou **criadas** por lei, será feito dentro de … |
| `art655_par2` | Art. 655, § 2º | Nos Territórios a posse dar-se-á perante **o** juiz de Direito da capital, que … | Nos Territórios a posse dar-se-á perante **a** juiz de Direito da capital, que … |
| `art657_cpt` | Art. 657, caput | Os **Presidentes** de Juntas e os Presidentes Substitutos … / Os Presidentes de **Juntas** e os Presidentes Substitutos perceberão os … / Os Presidentes de Juntas e os **Presidentes Substitutos** perceberão os vencimentos fixados em lei. | Os **presidentes** de Junta e os presidentes substitutos … / Os presidentes de **Junta** e os presidentes substitutos perceberão os … / Os presidentes de Junta e os **presidentes substitutos** perceberão os vencimentos fixados em lei. |
| `art659_cpt_inc7` | Art. 659, caput, VII | … dos membros e funcionários da Junta; ‸ | … dos membros e funcionários da Junta; **VlIl-apresentar ao Presidente do Tribunal Regional, até 15 de fevereiro de cada ano, o relatório dos trabalhos do ano anterior;** |
| `art659_cpt_inc9` | Art. 659, caput, IX | … medida liminar, até decisão final do **processo** em reclamações trabalhistas que visem a … / … efeito transferência disciplinada pelos parágrafos do **art.** 469 desta Consolidação; / … pelos parágrafos do art. 469 desta **Consolidação;** | … medida liminar, até decisão final do **processo,** em reclamações trabalhistas que visem a … / … efeito transferência disciplinada pelos parágrafos do **artigo** 469 desta Consolidação. / … pelos parágrafos do artigo 469 desta **Consolidação.** |
| `art661_cpt_ali6` | Art. 661, caput, f) | contar mais de **dois** anos de efetivo exercício na profissão … | contar mais de **2 (dois)** anos de efetivo exercício na profissão … |
| `art662_par1` | Art. 662, § 1º | Para esse fim, cada **sindicato** de empregadores e de empregados, com … / … Junta, no todo ou em parte, **procederá** na ocasião determinada pela Presidente do … / … em parte, procederá na ocasião determinada **pela** Presidente do Tribunal Regional, à escolha … | Para esse fim, cada **Sindicato** de empregadores e de empregados, com … / … Junta, no todo ou em parte, **procederá,** na ocasião determinada pelo Presidente do … / … em parte, procederá, na ocasião determinada **pelo** Presidente do Tribunal Regional, à escolha … |
| `art663_par1` | Art. 663, § 1º | … este artigo, assim como nos casos **do** impedimento, morte ou renúncia, sua substituição … / … far-se-á pelo suplente, mediante convocação do **presidente** da Junta. | … este artigo, assim como nos casos **de** impedimento, morte ou renúncia, sua substituição … / … far-se-á pelo suplente, mediante convocação do **Presidente** da Junta. |
| `art666_cpt` | Art. 666, caput | … que comparecerem, até o máximo de **vinte** por mês, os vogais das Juntas … | … que comparecerem, até o máximo de **20 (vinte)** por mês, os vogais das Juntas … |
| `art670_cpt` | Art. 670, caput | Os Tribunais Regionais **compor-se-ão:** 1ª Região, de 54 (cinquenta e … / Os Tribunais Regionais compor-se-ão: 1ª **Região,** de 54 (cinquenta e quatro) juízes, … / … Tribunais Regionais compor-se-ão: 1ª Região, de **54 (cinquenta e quatro) juízes, sendo 36 (trinta e seis)** togados, vitalícios, e… | Os Tribunais Regionais **das** 1ª e 2ª Regiões compor-se-ão de … / Os Tribunais Regionais das 1ª **e 2ª Regiões compor-se-ão** de onze juízes togados, vitalícios, e … / … 1ª e 2ª Regiões compor-se-ão de **onze juízes** togados, vitalícios, e de seis juízes … |
| `art670_par2` | Art. 670, § 2º | … togados, e menos de onze, um **deles** será escolhido dentre advogados, um dentre … / … os demais dentre juízes do Trabalho **Presidentes** de Junta da respectiva Região, na … | … togados, e menos de onze, um **dêles** será escolhido dentre advogados, um dentre … / … os demais dentre juízes do Trabalho **Presidente** de Junta da respectiva Região, na … |
| `art672_cpt` | Art. 672, caput | … do Presidente, da metade e mais **um** do número de seus juízes, dos … / … seus juízes, dos quais, no mínimo, **1 (um)** representante dos empregados e outro dos … | … do Presidente, da metade e mais **um,** do número de seus juízes, dos … / … seus juízes, dos quais, no mínimo, **um** representante dos empregados e outro dos … |
| `art672_par1` | Art. 672, § 1º | … somente poderão deliberar presentes, pelo menos, **3 (três)** dos seus juízes, entre eles os … / … 3 (três) dos seus juízes, entre **eles** os 2 (dois) classistas. Para a … / … dos seus juízes, entre eles os **2 (dois)** classistas. Para a integração desse quorum, … | … somente poderão deliberar presentes, pelo menos, **três** dos seus juízes, entre êles os … / … menos, três dos seus juízes, entre **êles** os dois classistas. Para a integração … / … dos seus juízes, entre êles os **dois** classistas. Para a integração dêsse quorum, … |
| `art672_par2` | Art. 672, § 2º | … lei ou ato do poder público **(art. 116** da Constituição). | … lei ou ato do poder público **(artigo 111** da Constituição). |
| `art672_par4` | Art. 672, § 4º | … despacho do Presidente, do Vice-Presidente ou **do** Relator, ocorrendo empate, prevalecerá a decisão … | … despacho do Presidente, do Vice-Presidente ou **de** Relator, ocorrendo empate, prevalecerá a decisão … |
| `art674_cpt` | Art. 674, caput | … o território nacional é dividido nas **24** regiões seguintes: 1ª Região-Estado do Rio … / … dividido nas 24 regiões seguintes: 1ª **Região-Estado do** Rio de Janeiro; (Lei nº 5.839, … / … seguintes: 1ª Região-Estado do Rio de **Janeiro; (Lei nº 5.839, de 5/12/1972)** 2ª Região-Estado de São Paul… | … o território nacional é dividido nas **oito** regiões seguintes: 1ª Região-Estados da Guanabara, … / … dividido nas oito regiões seguintes: 1ª **Região-Estados da Guanabara,** Rio de Janeiro e Espírito Santo; … / … 1ª Região-Estados da Guanabara, Rio de **Janeiro e Espírito Santo;** 2ª Região-Est… |
| `art674_par1u` | Art. 674, Parágrafo único | … Região), Recife (6ª Região), Fortaleza (7ª **Região),** Belém (8ª Região), Curitiba (9ª Região), … / … Região), Fortaleza (7ª Região), Belém (8ª **Região), Curitiba (9ª Região), Brasília (10ª Região), Manaus (11ª Região), Florianópolis (12ª Região), João Pessoa (13ª Região), Porto Velho (14ª Regi… | … Região), Recife (6ª Região), Fortaleza (7ª **Região) e** Belém (8ª Região). / … Fortaleza (7ª Região) e Belém (8ª ‸ Região). / … (7ª Região) e Belém (8ª Região). ‸ |
| `art678_cpt_inc2_ali3` | Art. 678, caput, II, c) | impor multas e demais penalidades relativas **a** atos de sua competência jurisdicional, e … | impor multas e demais penalidades relativas **e** atos de sua competência jurisdicional, e … |
| `art680_cpt` | Art. 680, caput | … aos Tribunais Regionais, ou suas Turmas: ‸ | … aos Tribunais Regionais, ou suas Turmas: **(Restabelecido com nova redação pela Lei nº 5.442, de 24.5.1968)** |
| `art680_cpt_ali2` | Art. 680, caput, b) | fiscalizar o **cumprimento** de suas próprias decisões; | fiscalizar o **comprimento** de suas próprias decisões; |
| `art682_cpt_inc7` | Art. 682, caput, VII | convocar suplentes dos vogais do **Conselho,** nos impedimentos destes; | convocar suplentes dos vogais do **Tribunal,** nos impedimentos destes; |
| `art682_cpt_inc10` | Art. 682, caput, X | … nos casos de dissídio coletivo, a **força** necessária, sempre que houver ameaça de … / … houver ameaça de perturbação da ordem; ‸ | … nos casos de dissídio coletivo, a **fôrça** necessária, sempre que houver ameaça de … / … houver ameaça de perturbação da ordem; **Xl-exercer correição, pelo menos uma vez por ano, sôbre as Juntas, ou parcialmente, sempre que se fizer necessário, e solicitá-la, quando julgar conveniente, ao Presi… |
| `art682_par3` | Art. 682, § 3º | … Juiz representante classista e seu respectivo **Suplente,** é facultado ao Presidente do Tribunal … / … do Tribunal Regional designar um dos **Vogais** de Junta de Conciliação e Julgamento … | … Juiz representante classista e seu respectivo **suplente,** é facultado ao Presidente do Tribunal … / … do Tribunal Regional designar um dos **Juízes classistas** de Junta de Conciliação e Julgamento … |
| `art685_cpt` | Art. 685, caput | … listas para esse fim encaminhadas ao **presidente** do Tribunal Superior do Trabalho pelas … / … grau superior com sede nas respectivas **regiões. (Expressões "Conselhos Regionais" e "Conselho Nacional" substituídas respectivamente por "Tribunais Regionais" e "Tribunal Superior" pelo Decreto-Lei… | … listas para esse fim encaminhadas ao **Presidente** do Tribunal Superior do Trabalho pelas … / … grau superior com sede nas respectivas **Regiões.** |
| `art685_par1` | Art. 685, § 1º | … grau superior, na ocasião determinada pelo **presidente** do Tribunal Superior do Trabalho, organizará, … / … maioria de votos, uma lista de **três** nomes. | … grau superior, na ocasião determinada pelo **Presidente** do Tribunal Superior do Trabalho, organizará, … / … maioria de votos, uma lista de **3 (três)** nomes. |
| `art687_cpt` | Art. 687, caput | Os **juízes representantes classistas** dos Tribunais Regionais tomam posse perante … | Os **vogais** dos Tribunais Regionais tomam posse perante … |
| `art688_cpt` | Art. 688, caput | … das listas a que se refere ‸ art. 685, ou na forma indicada … / … 686 e, bem assim, as dos **artigos** 665 e 667. | … das listas a que se refere **o** art. 685, ou na forma indicada … / … 686 e, bem assim, as dos **arts.** 665 e 667. |
| `art689_cpt` | Art. 689, caput | … de quinze por mês, perceberão os **Juízes** representantes classistas e suplentes dos Tribunais … / … os Juízes representantes classistas e suplentes **dos Tribunais Regionais** a gratificação fixada em lei. | … de quinze por mês, perceberão os **juízes** representantes classistas e suplentes a gratificação … / … os juízes representantes classistas e suplentes ‸ a gratificação fixada em lei. |
| `art689_par1u` | Art. 689, Parágrafo único | Os **Juízes** representantes classistas que retiverem processos além … / Os Juízes representantes **classistas** que retiverem processos além dos prazos … / … Regimento Interno dos Tribunais Regionais, sofrerão, **automaticamente,** na gratificação mensal a que teriam … | Os **juízes** representantes classistas, que retiverem processos além … / Os juízes representantes **classistas,** que retiverem processos além dos prazos … / … Regimento Interno dos Tribunais Regionais, sofrerão, **automàticamente,** na gratificação mensal a que teriam … |
| `art694_cpt` | Art. 694, caput | … União junto à Justiça do Trabalho. ‸ | … União junto à Justiça do Trabalho. **(Restabelecido com nova redação dada pela Lei nº 5.442, de 24.5.1968)** |
| `art696_cpt` | Art. 696, caput | … o não comparecimento do membro do **Tribunal,** sem motivo justificado, a mais de … | … o não comparecimento do membro do **Conselho,** sem motivo justificado, a mais de … |
| `art701_cpt` | Art. 701, caput | … serão públicas e começarão às 14 **(quatorze)** horas, terminando às 17 (dezessete) horas; … / … 14 (quatorze) horas, terminando às 17 **(dezessete)** horas; mas poderão ser prorrogadas pelo … | … serão públicas e começarão às 14 ‸ horas, terminando às 17 horas; mas … / … às 14 horas, terminando às 17 ‸ horas; mas poderão ser prorrogadas pelo … |
| `art701_par1` | Art. 701, § 1º | … comunicadas aos seus membros com 24 **(vinte e quatro)** horas, no mínimo, de antecedência. | … comunicadas aos seus membros com 24 ‸ horas, no mínimo, de antecedência. |
| `art702_cpt_inc2_ali3` | Art. 702, caput, II, c) | … embargos das decisões das Turmas, quando **estas** divirjam entre si ou de decisão … | … embargos das decisões das Turmas, quando **esta** divirjam entre si ou de decisão … |
| `art702_par2_ali2` | Art. 702, § 2º, b) | … e das Juntas de Conciliação e **Julgamento** ou juízes de direito, nos casos … / … Conciliação e Julgamento ou juízes de **direito,** nos casos previstos em lei; | … e das Juntas de Conciliação e **julgamento** ou juízes de dirieto, nos casos … / … Conciliação e julgamento ou juízes de **dirieto,** nos casos previstos em lei; |
| `art707_cpt_ali8` | Art. 707, caput, h) | … aos servidores do Tribunal, bem como **impor-lhes** as penas disciplinares que excederem da … | … aos servidores do Tribunal, bem como **impor-Ihes** as penas disciplinares que excederem da … |
| `art710_cpt` | Art. 710, caput | Cada Junta terá **1 (uma) secretaria,** sob a direção de funcionário que … / … a direção de funcionário que o **Presidente** designar, para exercer a função de … | Cada Junta terá **uma Secretaria,** sob a direção de funcionário que … / … a direção de funcionário que o **presidente** designar, para exercer a função de … |
| `art712_cpt_ali1` | Art. 712, caput, a) | … da Secretaria, velando pela boa ordem **de** serviço; | … da Secretaria, velando pela boa ordem **do** serviço; |
| `art712_cpt_ali10` | Art. 712, caput, j) | executar os demais trabalhos que **lhe** forem atribuídos pelo Presidente da Junta. / … trabalhos que lhe forem atribuídos pelo **Presidente** da Junta. | executar os demais trabalhos que **lhes** forem atribuídos pelo presidente da Junta. / … trabalhos que lhes forem atribuídos pelo **presidente** da Junta. |
| `art719_cpt` | Art. 719, caput | Competem à **secretaria** dos Tribunais, além das atribuições estabelecidas … / Competem à secretaria dos **Tribunais,** além das atribuições estabelecidas no art. … | Competem à **Secretaria** dos Conselhos, além das atribuições estabelecidas … / Competem à Secretaria dos **Conselhos,** além das atribuições estabelecidas no art. … |
| `art719_cpt_ali2` | Art. 719, caput, b) | … de um fichário de jurisprudência do **Tribunal,** para consulta dos interessados. | … de um fichário de jurisprudência do **Conselho,** para consulta dos interessados. |
| `art720_cpt` | Art. 720, caput | … forem fixadas no regimento interno dos **Tribunais.** | … forem fixadas no regimento interno dos **Conselhos.** |
| `art721_cpt` | Art. 721, caput | … realização dos atos decorrentes da execução **aos** julgados das Juntas de Conciliação e … | … realização dos atos decorrentes da execução **dos** julgados das Juntas de Conciliação e … |
| `art721_par3` | Art. 721, § 3º | … Oficial de Justiça Avaliador, para cumprimento **do** ato, o prazo previsto no art. … | … Oficial de Justiça Avaliador, para cumprimento **da** ato, o prazo previsto no art. … |
| `art733_cpt` | Art. 733, caput | As infrações de disposições deste **título,** para as quais não haja penalidades … / … cominadas, serão punidas com a multa ‸ Cr$ 50,00 (cinquenta cruzeiros) a Cr$ … | As infrações de disposições deste **Título,** para as quais não haja penalidades … / … cominadas, serão punidas com a multa **de** Cr$ 50,00 (cinquenta cruzeiros) a Cr$ … |
| `art734_cpt` | Art. 734, caput | O **Ministro** do Trabalho, Indústria e Comércio poderá … / O Ministro do Trabalho, **Indústria** e Comércio poderá rever, ex officio, … / O Ministro do Trabalho, Indústria e **Comércio** poderá rever, ex officio, dentro do … | O **ministro** do Trabalho, Industria e Comercio, poderá … / O ministro do Trabalho, **Industria** e Comercio, poderá rever, ex-officio, dentro … / O ministro do Trabalho, Industria e **Comercio,** poderá rever, ex-officio, dentro do prazo … |
| `art734_cpt_ali1` | Art. 734, caput, a) | as decisões da Câmara **de** Previdência Social, quando proferidas pelo voto … | as decisões da Câmara **da** Previdência Social, quando proferidas pelo voto … |
| `art734_cpt_ali2` | Art. 734, caput, b) | as decisões do presidente do Tribunal **Superior** do Trabalho em matéria de previdência … | as decisões do presidente do Tribunal **Nacional** do Trabalho em matéria de previdência … |
| `art740_cpt_ali2` | Art. 740, caput, b) | **24 (vinte e quatro)** Procuradorias Regionais, que funcionarão junto aos … | **8 (oito)** Procuradorias Regionais, que funcionarão junto aos … |
| `art760_cpt` | Art. 760, caput | A Procuradoria da Previdência Social terá **um** Secretaria dirigida por um chefe designado … | A Procuradoria da Previdência Social terá **uma** Secretaria dirigida por um chefe designado … |
| `art789-1_cpt_inc2` | Art. 789-A, caput, II | … oficiais de justiça, por diligência certificada: ‸ | … oficiais de justiça, por diligência certificada: **a. em zona urbana: R$ 11,06 (onze reais e seis centavos); b. em zona rural: R$ 22,13 (vinte e dois reais e treze centavos);** |
| `art803_cpt_ali3` | Art. 803, caput, c) | Juízos e Tribunais **de** Trabalho e orgãos da Justiça Ordinária; / Juízos e Tribunais de Trabalho e **orgãos** da Justiça Ordinária; | Juízos e Tribunais **do** Trabalho e órgãos da Justiça Ordinária; / Juízos e Tribunais do Trabalho e **órgãos** da Justiça Ordinária; |
| `art808_cpt_ali2` | Art. 808, caput, b) | **pelo Tribunal Superior** do Trabalho, os suscitados entre Tribunais … / … à jurisdição de Tribunais Regionais diferentes; **(Expressões "Conselho Nacional" e "Conselhos Regionais" substituídas respectivamente por "Tribunal Superior" e "Tribunais Regionais" pelo Decreto-Lei nº 9.797, de 9/9/1946)** | **pela Câmara de Justiça** do Trabalho, os suscitados entre Tribunais … / … à jurisdição de Tribunais Regionais diferentes; ‸ |
| `art809_cpt_inc2` | Art. 809, caput, II | **O** Tribunal Regional, logo que der entrada … | **no** Tribunal Regional, logo que der entrada … |
| `art834_cpt` | Art. 834, caput | … e sua notificação aos litigantes, ou ‸ seus patronos, consideram-se realizadas nas próprias … | … e sua notificação aos litigantes, ou **a** seus patronos, consideram-se realizadas nas próprias … |
| `art841_cpt` | Art. 841, caput | … escrivão ou secretário, dentro de 48 ‸ horas, remeterá a segunda via da … / … petição, ou do termo, ao reclamado, **notificando-o,** ao mesmo tempo, para comparecer à … / … será a primeira desimpedida, depois de **cinco** dias. | … escrivão ou secretário, dentro de 48 **(quarenta e oito)** horas, remeterá a segunda via da … / … petição, ou do termo, ao reclamado, **notificando-o** ao mesmo tempo, para comparecer à … / … será a primeira desimpedida, depois de **5 (cinco)** dias. |
| `art868_par1u` | Art. 868, Parágrafo único | … em execução, bem como o prazo **da** sua vigência, o qual não poderá … | … em execução, bem como o prazo **de** sua vigência, o qual não poderá … |
| `art873_cpt` | Art. 873, caput | … mais de 1 (um) ano de ‸ vigência, caberá revisão das decisões que … | … mais de 1 (um) ano de **sua** vigência, caberá revisão das decisões que … |
| `art887_par1` | Art. 887, § 1º | … cinco dias após o despacho que ‸ determinou a avaliação, será o avaliador … | … cinco dias após o despacho que **o** determinou a avaliação, será o avaliador … |
| `art888_cpt` | Art. 888, caput | Concluída a avaliação, dentro de **10 (dez)** dias, contados da data da nomeação … / … da nomeação do avaliador, seguir-se-á a **arrematação** que será anunciada por edital afixado … / … por edital afixado na sede do **Juízo** ou Tribunal e publicado no jornal … | Concluída a avaliação, dentro de **dez** dias, contados da data da nomeação … / … da nomeação do avaliador, seguir-se-á a **arrematação,** que será anunciada por edital afixado … / … por edital afixado na sede do **juízo** ou tribunal e publicado no jornal … |
| `art893_par1` | Art. 893, § 1º | … apreciação do merecimento das decisões interlocutórias **somente** em recursos da decisão definitiva. / … merecimento das decisões interlocutórias somente em **recursos** da decisão definitiva. | … apreciação do merecimento das decisões interlocutórias **sòmente** em recurso da decisão definitiva. / … merecimento das decisões interlocutórias sòmente em **recurso** da decisão definitiva. |
| `art900_cpt` | Art. 900, caput | … em prazo igual ao que tiver ‸ o recorrente. | … em prazo igual ao que tiver **tido** o recorrente. |
| `art904_cpt` | Art. 904, caput | … que incorrerem as autoridades da Justiça ‸ Trabalho serão aplicadas pela autoridade ou … / … Trabalho serão aplicadas pela autoridade ou **Tribunal** imediatamente superior, conforme o caso, ex … / … Tribunal imediatamente superior, conforme o caso, **ex officio,** ou mediante representação de qu… | … que incorrerem as autoridades da Justiça **do** Trabalho serão aplicadas pela autoridade ou … / … Trabalho serão aplicadas pela autoridade ou **tribunal** imediatamente superior, conforme o caso, ex-officio, … / … tribunal imediatamente superior, conforme o caso, **ex-officio,** ou mediante repre… |
| `art904_par1u` | Art. 904, Parágrafo único | **Tratando-se** de membro do Tribunal Superior do … / … será competente para a imposição de **sanções** o Senado Federal. / … para a imposição de sanções o **Senado** Federal. | **Tratando** de membro do Tribunal Superior do … / … será competente para a imposição de **execuções** o Conselho Federal. / … para a imposição de execuções o **Conselho** Federal. |
| `art905_cpt` | Art. 905, caput | Tomando conhecimento do fato imputado, o **juiz,** ou Tribunal, competente mandará notificar o … / … do fato imputado, o juiz, ou **Tribunal, competente** mandará notificar o acusado, para apresentar, … / … acusado, para apresentar, no prazo de **quinze** dias, defesa por escrito. | Tomando conhecimento do fato imputado, o **Juiz,** ou Tribunal competente, mandará notificar o … / … do fato imputado, o Juiz, ou **Tribunal competente,** mandará notificar o acusado, para apresentar, … / … acusado, para apresentar, no prazo de **15 (quinze)** dias, defesa por escrito. |
| `art905_par1` | Art. 905, § 1º | … de testemunhas, até ao máximo de **cinco.** Nesse caso, será marcada audiência para … | … de testemunhas, até ao máximo de **5 (cinco).** Nesse caso, será marcada audiência para … |
| `art905_par2` | Art. 905, § 2º | … deverá ser proferido no prazo de **dez** dias. | … deverá ser proferido no prazo de **10 (dez)** dias. |
| `art913_par1u` | Art. 913, Parágrafo único | … Trabalho às normas contidas nesta Consolidação. **(Expressões "Conselho Nacional" e "Conselhos Regionais" substituídas respectivamente por "Tribunal Superior" e "Tribunais Regionais" pelo Decreto-Lei nº 9.797, de 9/9/1946)** | … Trabalho às normas contidas nesta Consolidação. ‸ |
| `art917_cpt` | Art. 917, caput | … estabelecimentos às exigências contidas no capítulo **"Da** Segurança e da Medicina do Trabalho." … / … exigências contidas no capítulo "Da Segurança **e da Medicina** do Trabalho." Compete ainda àquela autoridade … / … a obrigatoriedade do uso da Carteira **de Trabalho e Previdência social,** pa… | … estabelecimentos às exigências contidas no capítulo **"De Higiene e** Segurança do Trabalho." Compete ainda àquela … / … no capítulo "De Higiene e Segurança ‸ do Trabalho." Compete ainda àquela autoridade … / … a obrigatoriedade do uso da Carteira **Profissional,** para os atuais empregados. |
| `art921_cpt` | Art. 921, caput | … não estiverem incluídas no enquadramento sindical **de** que trata o art. 577 poderão … | … não estiverem incluídas no enquadramento sindical **em** que trata o art. 577 poderão … |
| `art922_cpt` | Art. 922, caput | … 301 regerá somente as relações de **emprego** iniciadas depois da vigência desta Consolidação. / … iniciadas depois da vigência desta Consolidação. ‸ | … 301 regerá somente as relações de **empregos** iniciadas depois da vigência desta Consolidação. … / … iniciadas depois da vigência desta Consolidação. **1º GRUPO-Indústria da alimentação Atividades ou categorias econômicas \| 1º GRUPO-Trabalhadores na indústria de alimentação Categorias profissio… |

### Situação (16)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art235-3_par9` | Art. 235-C, § 9º | (revogado) | As horas relativas ao tempo de espera serão indenizadas na proporção de 30% (trinta por cento) do salário-hora normal. |
| `art235-4_par1` | Art. 235-D, § 1º | (revogado) | É permitido o fracionamento do repouso semanal em 2 (dois) períodos, sendo um destes de, no mínimo, 30 (trinta) horas ininterruptas, a serem cumpridos na mesma semana e em continuidade a um período de repouso diário, que deverão ser usufruídos no retorno da viagem. |
| `art235-4_par2` | Art. 235-D, § 2º | (revogado) | A cumulatividade de descansos semanais em viagens de longa distância de que trata o caput fica limitada ao número de 3 (três) descansos consecutivos. |
| `art235-4_par5` | Art. 235-D, § 5º | (revogado) | Nos casos em que o empregador adotar 2 (dois) motoristas trabalhando no mesmo veículo, o tempo de repouso poderá ser feito com o veículo em movimento, assegurado o repouso mínimo de 6 (seis) horas consecutivas fora do veículo em alojamento externo ou, se na cabine leito, com o veículo estacionado,… |
| `art235-5_cpt_inc3` | Art. 235-E, caput, III | (revogado) | nos casos em que o empregador adotar 2 (dois) motoristas no curso da mesma viagem, o descanso poderá ser feito com o veículo em movimento, respeitando-se os horários de jornada de trabalho, assegurado, após 72 (setenta e duas) horas, o repouso em alojamento externo ou, se em poltrona correspondente… |
| `art311_cpt_ali3` | Art. 311, caput, c) | (revogado) | prova de que não responde a processo ou não sofreu condenação por crime contra a segurança nacional; |
| `art431_par1u` | Art. 431, Parágrafo único | (vetado) | Aos candidatos rejeitados pela seleção profissional deverá ser dada, tanto quanto possível, orientação profissional para ingresso em atividade mais adequada às qualidades e aptidões que tiverem demonstrado. |
| `art453_par2` | Art. 453, § 2º | (revogado) | O ato de concessão de benefício de aposentadoria a empregado que não tiver completado 35 (trinta e cinco) anos de serviço, se homem, ou trinta, se mulher, importa em extinção do vínculo empregatício. |
| `art594_cpt` | Art. 594, caput | (revogado) | O "Fundo Social Sindical" será gerido e aplicado pela Comissão do Imposto Sindical em objetivos que atendam aos interesses gerais da organização sindical nacional ou à assistência social aos trabalhadores. com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)) com vigência suspensa pelo Decre… |
| `art636_par1` | Art. 636, § 1º | (revogado) | O recurso só terá seguimento se o interessado o instruir com a prova do depósito da multa. |
| `art670_par1` | Art. 670, § 1º | (vetado) | Há um primeiro suplente e um segundo suplente para o presidente e um suplente para cada vogal. |
| `art702_cpt_inc1_ali6` | Art. 702, caput, I, f) | (revogado) | estabelecer ou alterar súmulas e outros enunciados de jurisprudência uniforme, pelo voto de pelo menos dois terços de seus membros, caso a mesma matéria já tenha sido decidida de forma idêntica por unanimidade em, no mínimo, dois terços das turmas em pelo menos dez sessões diferentes em cada uma de… |
| `art702_par3` | Art. 702, § 3º | (revogado) | As sessões de julgamento sobre estabelecimento ou alteração de súmulas e outros enunciados de jurisprudência deverão ser públicas, divulgadas com, no mínimo, trinta dias de antecedência, e deverão possibilitar a sustentação oral pelo Procurador-Geral do Trabalho, pelo Conselho Federal da Ordem dos… |
| `art702_par4` | Art. 702, § 4º | (revogado) | O estabelecimento ou a alteração de súmulas e outros enunciados de jurisprudência pelos Tribunais Regionais do Trabalho deverão observar o disposto na alínea f do inciso I e no § 3o deste artigo, com rol equivalente de legitimados para sustentação oral, observada a abrangência de sua circunscrição… |
| `art790-2_cpt` | Art. 790-B, caput | (revogado) | A responsabilidade pelo pagamento dos honorários periciais é da parte sucumbente na pretensão objeto da perícia, |
| `art791-1_par4` | Art. 791-A, § 4º | (revogado) | Vencido o beneficiário da justiça gratuita, as obrigações decorrentes de sua sucumbência ficarão sob condição suspensiva de exigibilidade e somente poderão ser executadas se, nos dois anos subsequentes ao trânsito em julgado da decisão que as certificou, o credor demonstrar que deixou de existir a… |

### Só no Acervo (27)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art131_cpt_inc2` | Art. 131, caput, II | durante o licenciamento compulsório da empregada por motivo de maternidade ou aborto, observados os requisitos para percepção do salário-maternidade custeado pela Previdência Social. | — |
| `art154_cpt` | Art. 154, caput | A observância, em todos os locais de trabalho, do disposto neste Capítulo, não desobriga as empresas do cumprimento de outras disposições que, com relação à matéria, sejam incluídas em códigos de obras ou regulamentos sanitários dos Estados ou Municípios em que se situem os respectivos estabelecime… | — |
| `art158_cpt_inc2` | Art. 158, caput, II | colaborar com a empresa na aplicação dos dispositivos deste Capítulo. | — |
| `art177_cpt` | Art. 177, caput | Se as condições de ambiente se tornarem desconfortáveis, em virtude de instalações geradoras de frio ou de calor, será obrigatório o uso de vestimenta adequada para o trabalho em tais condições ou de capelas, anteparos, paredes duplas, isolamento térmico e recursos similares, de forma que os empreg… | — |
| `art178_cpt` | Art. 178, caput | As condições de conforto térmico dos locais de trabalho devem ser mantidas dentro dos limites fixados pelo Ministério do Trabalho. | — |
| `art180_cpt` | Art. 180, caput | Somente profissional qualificado poderá instalar, operar, inspecionar ou reparar instalações elétricas. | — |
| `art181_cpt` | Art. 181, caput | Os que trabalharem em serviços de eletricidade ou instalações elétricas devem estar familiarizados com os métodos de socorro a acidentados por choque elétrico. | — |
| `art183_cpt` | Art. 183, caput | As pessoas que trabalharem na movimentação de materiais deverão estar familiarizadas com os métodos racionais de levantamento de cargas. | — |
| `art188_cpt` | Art. 188, caput | As caldeiras serão periodicamente submetidas a inspeções de segurança, por engenheiro ou empresa especializada, inscritos no Ministério do Trabalho, de conformidade com as instruções que, para esse fim, forem expedidas. | — |
| `art188_par1` | Art. 188, § 1º | Toda caldeira será acompanhada de "Prontuário", com documentação original do fabricante, abrangendo, no mínimo: especificação técnica, desenhos, detalhes, provas e testes realizados durante a fabricação e a montagem, características funcionais e a pressão máxima de trabalho permitida (PMTP), esta ú… | — |
| `art188_par2` | Art. 188, § 2º | O proprietário da caldeira deverá organizar, manter atualizado e apresentar, quando exigido pela autoridade competente, o Registro de Segurança, no qual serão anotadas, sistematicamente, as indicações das provas efetuadas, inspeções, reparos e quaisquer outras ocorrências. | — |
| `art188_par3` | Art. 188, § 3º | Os projetos de instalação de caldeiras, fornos e recipientes sob pressão deverão ser submetidos à aprovação prévia do órgão regional competente em matéria de segurança do trabalho. | — |
| `art189_cpt` | Art. 189, caput | Serão consideradas atividades ou operações insalubres aquelas que, por sua natureza, condições ou métodos de trabalho, exponham os empregados a agentes nocivos à saúde, acima dos limites de tolerância fixados em razão da natureza e da intensidade do agente e do tempo de exposição aos seus efeitos. | — |
| `art190_cpt` | Art. 190, caput | O Ministério do Trabalho aprovará o quadro das atividades e operações insalubres e adotará normas sobre os critérios de caracterização da insalubridade, os limites de tolerância aos agentes agressivos, meios de proteção e o tempo máximo de exposição do empregado a esses agentes. | — |
| `art190_par1u` | Art. 190, Parágrafo único | As normas referidas neste artigo incluirão medidas de proteção do organismo do trabalhador nas operações que produzem aerodispersóides tóxicos, irritantes, alergênicos ou incômodos. | — |
| `art197_cpt` | Art. 197, caput | Os materiais e substâncias empregados, manipulados ou transportados nos locais de trabalho, quando perigosos ou nocivos à saúde, devem conter, no rótulo, sua composição, recomendações de socorro imediato e o símbolo de perigo correspondente, segundo a padronização internacional. | — |
| `art197_par1u` | Art. 197, Parágrafo único | Os estabelecimentos que mantenham as atividades previstas neste artigo afixarão, nos setores de trabalho atingidos, avisos ou cartazes, com advertência quanto aos materiais e substâncias perigosos ou nocivos à saúde. | — |
| `art467_par1u` | Art. 467, Parágrafo único | O disposto no caput não se aplica à União, aos Estados, ao Distrito Federal, aos Municípios e às suas autarquias e fundações públicas. | — |
| `art513_par1u` | Art. 513, Parágrafo único | Os Sindicatos de empregados terão, outrossim, a prerrogativa de fundar e manter agências de colocação. | — |
| `art580_cpt_inc2` | Art. 580, caput, II | para os agentes ou trabalhadores autônomos e para os profissionais liberais, numa importância correspondente a 30% (trinta por cento) do maior valor-de-referência fixado pelo Poder Executivo, vigente à época em que é devida a contribuição sindical, arredondada para Cr$ 1,00 (um cruzeiro) a fração p… | — |
| `art625-1_par1u` | Art. 625-A, Parágrafo único | As Comissões referidas no caput deste artigo poderão ser constituídas por grupos de empresas ou ter caráter intersindical. | — |
| `art659_cpt_inc8` | Art. 659, caput, VIII | apresentar ao Presidente do Tribunal Regional, até 15 de fevereiro de cada ano, o relatório dos trabalhos do ano anterior; | — |
| `art682_cpt_inc11` | Art. 682, caput, XI | exercer correição, pelo menos uma vez por ano, sobre as Juntas, ou parcialmente, sempre que se fizer necessário, e solicitá-la, quando julgar conveniente, ao Presidente do Tribunal de Apelação relativamente aos juízes de Direito investidos na administração da Justiça do Trabalho; | — |
| `art682_cpt_inc12` | Art. 682, caput, XII | distribuir os feitos, designando os vogais que os devem relatar; | — |
| `art693_par3` | Art. 693, § 3º | Na lista de que trata o parágrafo anterior figurarão somente brasileiros natos, de reconhecida idoneidade, maiores de 25 anos, quites com o serviço militar, que estejam no gozo de seus direitos civis e políticos e contem mais de dois anos de efetivo exercício da profissão ou se encontrem no desempe… | — |
| `art789-1_cpt_inc2_ali1` | Art. 789-A, caput, II, a) | em zona urbana: R$ 11,06 (onze reais e seis centavos); | — |
| `art789-1_cpt_inc2_ali2` | Art. 789-A, caput, II, b) | em zona rural: R$ 22,13 (vinte e dois reais e treze centavos); | — |

### Só no Planalto (7)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art153_par1u_dup2` | Art. 153, Parágrafo único | — | Em caso de reincidência, embaraço ou resistência à fiscalização, emprego de artifício ou simulação com o objetivo de fraudar a lei, a multa será aplicada em dobro. Art. . 154 - A observância, em todos os locais de trabalho, do disposto neste Capitulo, não desobriga as empresas do cumprimento de out… |
| `art187_par1` | Art.187, § 1º | — | Toda caldeira será acompanhada de "Prontuário", com documentação original do fabricante, abrangendo, no mínimo: especificação técnica, desenhos, detalhes, provas e testes realizados durante a fabricação e a montagem, características funcionais e a pressão máxima de trabalho permitida (PMTP), esta ú… |
| `art187_par2` | Art.187, § 2º | — | O proprietário da caldeira deverá organizar, manter atualizado e apresentar, quando exigido pela autoridade competente, o Registro de Segurança, no qual serão anotadas, sistematicamente, as indicações das provas efetuadas, inspeções, reparos e quaisquer outras ocorrências. |
| `art187_par3` | Art.187, § 3º | — | Os projetos de instalação de caldeiras, fornos e recipientes sob pressão deverão ser submetidos à aprovação prévia do órgão regional competente em matéria de segurança do trabalho. Art. . 189 - Serão consideradas atividades ou operações insalubres aquelas que, por sua natureza, condições ou métodos… |
| `art187_par1u_dup2` | Art.187, Parágrafo único | — | As normas referidas neste artigo incluirão medidas de proteção do organismo do trabalhador nas operações que produzem aerodispersóides tóxicos, irritantes, alérgicos ou incômodos. |
| `art196_par1u` | Art.196, Parágrafo único | — | Os estabelecimentos que mantenham as atividades previstas neste artigo afixarão, nos setores de trabalho atingidas, avisos ou cartazes, com advertência quanto aos materiais e substâncias perigosos ou nocivos à saúde. |
| `art634_par1u` | Art. 634, Parágrafo único | — | A aplicação da multa não eximirá o infrator da responsabilidade em que incorrer por infração das leis penais. |

<details>
<summary>Só forma (410)</summary>

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art1_cpt` | Art. 1º, caput | … as relações individuais e coletivas de **trabalho** nela previstas. | … as relações individuais e coletivas de **trabalho,** nela previstas. |
| `art5_cpt` | Art. 5º, caput | … trabalho de igual valor corresponderá salário **igual** sem distinção de sexo. | … trabalho de igual valor corresponderá salário **igual,** sem distinção de sexo. |
| `art7_cpt` | Art. 7º, caput | Os preceitos constantes da presente **Consolidação,** salvo quando for, em cada caso, … / … constantes da presente Consolidação, salvo quando **for,** em cada caso, expressamente determinado em … | Os preceitos constantes da presente **Consolidação** salvo quando fôr em cada caso, … / … constantes da presente Consolidação salvo quando **fôr** em cada caso, expressamente determinado em … |
| `art7_cpt_ali4` | Art. 7º, caput, d) | … assegure situação análoga à dos funcionários **públicos;** | … assegure situação análoga à dos funcionários **públicos.** |
| `art8_cpt` | Art. 8º, caput | … falta de disposições legais ou contratuais, **decidirão** conforme o caso, pela jurisprudência, por … | … falta de disposições legais ou contratuais, **decidirão,** conforme o caso, pela jurisprudência, por … |
| `art13_par1` | Art. 13, § 1º | O disposto neste artigo aplica-se, **igualmente** a quem: | O disposto neste artigo aplica-se, **igualmente,** a quem: |
| `art29_par1` | Art. 29, § 1º | … seja sua forma de pagamento, seja **ele** em dinheiro ou em utilidades, bem … | … seja sua forma de pagamento, seja **êle** em dinheiro ou em utilidades, bem … |
| `art29-2_cpt` | Art. 29-B, caput | … R$ 600,00 (seiscentos reais) por empregado **prejudicado.** | … R$ 600,00 (seiscentos reais) por empregado **prejudicado.)** |
| `art37_par1u` | Art. 37, Parágrafo único | Não comparecendo o reclamado, lavrar-se-á **termo** de ausência, sendo considerado revel e … / … ausência, sendo considerado revel e confesso **sobre** os termos da reclamação feita, devendo … / … considerado revel e confesso sobre os **termos** da reclamação feita, devendo as anotações … | Não comparecendo o reclamado, lavrar-se-á **têrmo** de ausência, sendo considerado revel e … / … ausência, sendo considerado revel e confesso **sôbre** os têrmos da reclamação feita, devendo … / … considerado revel e confesso sôbre os **têrmos** da reclamação feita, devendo as anotações … |
| `art39_cpt` | Art. 39, caput | … as alegações feitas pelo reclamado versam **sobre** a não existência de relação de … / … a não existência de relação de **emprego,** ou sendo impossível verificar essa condição … / … meios administrativos, será o processo encaminhado **à** Justiça do Trabalho, ficando, nesse caso, … | … as alegações feitas pelo reclamado versam **sôbre** a não existência de relação de … / … a não existência de relação de **emprêgo** ou sendo impossível verificar essa condição … / … meios administrativos, será o processo encaminhado **a** Justiça do Trabalho ficando, nesse caso, … |
| `art39_par1` | Art. 39, § 1º | Se não houver **acordo,** a Junta de Conciliação e Julgamento, … | Se não houver **acôrdo,** a Junta de Conciliação e Julgamento, … |
| `art39_par2` | Art. 39, § 2º | … processo trabalhista de qualquer natureza, quando **for** verificada a falta de anotações na … / … hipótese, mandar proceder, desde logo, àquelas **sobre** as quais não houver controvérsia. / … àquelas sobre as quais não houver **controvérsia.** | … processo trabalhista de qualquer natureza, quando **fôr** verificada a falta de anotações na … / … hipótese, mandar proceder, desde logo, àquelas **sôbre** as quais não houver controvérsia / … àquelas sôbre as quais não houver **controvérsia** |
| `art40_cpt_inc1` | Art. 40, caput, I | **nos** casos de dissídio na Justiça do … / … na Justiça do Trabalho entre a **empresa** e o empregado por motivo de … / … o empregado por motivo de salário, **férias,** ou tempo de serviço; | **Nos** casos de dissídio na Justiça do … / … na Justiça do Trabalho entre a **emprêsa** e o empregado por motivo de … / … o empregado por motivo de salário, **férias** ou tempo de serviço; |
| `art40_cpt_inc3` | Art. 40, caput, III | **para** cálculo de indenização por acidente do … | **Para** cálculo de indenização por acidente do … |
| `art48_cpt` | Art. 48, caput | … autoridades regionais do Ministério do Trabalho, **Indústria** e Comércio, nos Estados e no … / … do Ministério do Trabalho, Indústria e **Comércio,** nos Estados e no Território do … | … autoridades regionais do Ministério do Trabalho, **Industria** e Comercio, nos Estados e no … / … do Ministério do Trabalho, Industria e **Comercio,** nos Estados e no Território do … |
| `art49_cpt` | Art. 49, caput | … Carteiras de Trabalho e Previdência Social, **considerar-se-á** crime de falsidade, com as penalidades … | … Carteiras de Trabalho e Previdência Social, **considerar-se-á,** crime de falsidade, com as penalidades … |
| `art49_cpt_inc1` | Art. 49, caput, I | **fazer,** no todo ou em parte, qualquer … | **Fazer,** no todo ou em parte, qualquer … |
| `art49_cpt_inc2` | Art. 49, caput, II | **afirmar,** falsamente a sua própria identidade, filiação, … | **Afirmar** falsamente a sua própria identidade, filiação, … |
| `art49_cpt_inc3` | Art. 49, caput, III | **servir-se** de documentos, por qualquer forma falsificados; | **Servir-se** de documentos, por qualquer forma falsificados; |
| `art49_cpt_inc5` | Art. 49, caput, V | **anotar** dolosamente em Carteira de Trabalho e … / … ou declarar em juízo ou fora **dele,** data de admissão em emprego diversa … / … fora dele, data de admissão em **emprego** diversa da verdadeira. | **Anotar** dolosamente em Carteira de Trabalho e … / … ou declarar em juízo ou fora **dêle,** data de admissão em emprêgo diversa … / … fora dêle, data de admissão em **emprêgo** diversa da verdadeira. |
| `art51_cpt` | Art. 51, caput | … de valor igual a 3 (três) **vezes** o salário-mínimo regional aquele que, comerciante … / … 3 (três) vezes o salário-mínimo regional **aquele** que, comerciante ou não, vender ou … | … de valor igual a 3 (três) **vêzes** o salário-mínimo regional aquêle que, comerciante … / … 3 (três) vêzes o salário-mínimo regional **aquêle** que, comerciante ou não, vender ou … |
| `art52_cpt` | Art. 52, caput | … esta à multa de valor igual **à** metade do salário-mínimo regional. / … de valor igual à metade do **salário-mínimo** regional. | … esta à multa de valor igual **á** metade do salário mínimo regional. / … de valor igual á metade do **salário mínimo** regional. |
| `art55_cpt` | Art. 55, caput | … a 1 (um) salário-mínimo regional a **empresa** que infringir o art. 13 e … | … a 1 (um) salário-mínimo regional a **emprêsa** que infringir o art. 13 e … |
| `art62_cpt_inc2` | Art. 62, caput, II | … diretores e chefes de departamento ou **filial;** | … diretores e chefes de departamento ou **filial.** |
| `art68_par1u` | Art. 68, Parágrafo único | … domingos, cabendo ao Ministro do Trabalho, **Indústria** e Comércio expedir instruções em que … / … ao Ministro do Trabalho, Indústria e **Comércio** expedir instruções em que sejam especificadas … | … domingos, cabendo ao Ministro do Trabalho, **Industria** e Comercio, expedir instruções em que … / … ao Ministro do Trabalho, Industria e **Comercio,** expedir instruções em que sejam especificadas … |
| `art70_cpt` | Art. 70, caput | … feriados nacionais e feriados religiosos, nos **termos** da legislação própria. | … feriados nacionais e feriados religiosos, nos **têrmos** da legislação própria. |
| `art73_cpt` | Art. 73, caput | … o trabalho noturno terá remuneração superior **à** do diurno e, para esse efeito, … / … sua remuneração terá um acréscimo de **20%** (vinte por cento), pelo menos, sobre … | … o trabalho noturno terá remuneração superior **a** do diurno e, para esse efeito, … / … sua remuneração terá um acréscimo de **20 %** (vinte por cento), pelo menos, sobre … |
| `art75_cpt` | Art. 75, caput | Os infratores dos dispositivos do presente **capítulo** incorrerão na multa de cinquenta a … / … aplicada em dobro no caso de **reincidência,** e oposição à fiscalização ou desacato … | Os infratores dos dispositivos do presente **Capítulo** incorrerão na multa de cinquenta a … / … aplicada em dobro no caso de **reincidência** e oposição à fiscalização ou desacato … |
| `art75_par1u` | Art. 75, Parágrafo único | … autoridades regionais do Ministério do Trabalho, **Indústria** e Comércio. / … do Ministério do Trabalho, Indústria e **Comércio.** | … autoridades regionais do Ministério do Trabalho, **Industria** e Comercio. / … do Ministério do Trabalho, Industria e **Comercio.** |
| `art78_par1u` | Art. 78, Parágrafo único | Quando o **salário mínimo** mensal do empregado à comissão ou … / … o salário mínimo mensal do empregado **à** comissão ou que tenha direito à … / … à comissão ou que tenha direito **à** percentagem for integrado por parte fixa … | Quando o **salário-mínimo** mensal do empregado a comissão ou … / Quando o salário-mínimo mensal do empregado **a** comissão ou que tenha direito a … / … a comissão ou que tenha direito **a** percentagem for integrado por parte fixa … |
| `art81_cpt` | Art. 81, caput | … será determinado pela fórmula Sm = **a+b+c+d+e,** em que a, b, c, d, … / … fórmula Sm = a+b+c+d+e, em que **a, b, c, d,** e e representam, respectivamente, o valor … / … que a, b, c, d, e **e** representam, respectivamente, o valor das despesas … | … será determinado pela fórmula Sm = **a + b + c + d + e,** em que "a," "b," "c," "d" … / … + d + e, em que **"a," "b," "c," "d"** e "e" representam, respectivamente, o valor … / … que "a," "b," "c," "d" e **"e"** representam, respectivamente, o valor das despesas … |
| `art81_par3` | Art. 81, § 3º | O Ministério do Trabalho, **Indústria** e Comércio fará, periodicamente, a revisão … / O Ministério do Trabalho, Indústria e **Comércio** fará, periodicamente, a revisão dos quadros … | O Ministério do Trabalho, **Industria** e Comercio fará, periodicamente, a revisão … / O Ministério do Trabalho, Industria e **Comercio** fará, periodicamente, a revisão dos quadros … |
| `art118_cpt` | Art. 118, caput | … mínimo terá direito, não obstante qualquer **contrato,** ou convenção em contrário, a reclamar … | … mínimo terá direito, não obstante qualquer **contrato** ou convenção em contrário, a reclamar … |
| `art131_cpt_inc3` | Art. 131, caput, III | … atestada pelo Instituto Nacional do Seguro **Social (INSS),** excetuada a hipótese do inciso IV … | … atestada pelo Instituto Nacional do Seguro **Social-INSS,** excetuada a hipótese do inciso IV … |
| `art131_cpt_inc4` | Art. 131, caput, IV | justificada pela **empresa** entendendo-se como tal a que não … | justificada pela **empresa,** entendendo-se como tal a que não … |
| `art131_cpt_inc6` | Art. 131, caput, VI | … dias em que não tenha havido **serviço** salvo na hipótese do inciso III … | … dias em que não tenha havido **serviço,** salvo na hipótese do inciso III … |
| `art132_cpt` | Art. 132, caput | O tempo de trabalho anterior **a** apresentação do empregado para serviço militar … | O tempo de trabalho anterior **à** apresentação do empregado para serviço militar … |
| `art139_par2` | Art. 139, § 2º | … ao órgão local do Ministério do **Trabalho** com a antecedência mínima de 15 … | … ao órgão local do Ministério do **Trabalho,** com a antecedência mínima de 15 … |
| `art139_par3` | Art. 139, § 3º | Em igual **prazo** o empregador enviará cópia da aludida … | Em igual **prazo,** o empregador enviará cópia da aludida … |
| `art142_par2` | Art. 142, § 2º | Quando o salário for pago por **tarefa,** tomar-se-á por base a média da … / … por tarefa, tomar-se-á por base a **média** da produção no período aquisitivo do … | Quando o salário for pago por **tarefa** tomar-se-á por base a media da … / … por tarefa tomar-se-á por base a **media** da produção no período aquisitivo do … |
| `art142_par6` | Art. 142, § 6º | … o valor deste não tiver sido **uniforme,** será computada a média duodecimal recebida … | … o valor deste não tiver sido **uniforme** será computada a média duodecimal recebida … |
| `art145_cpt` | Art. 145, caput | … caso, o do abono referido no **art.143** serão efetuados até 2 (dois) dias … | … caso, o do abono referido no **art. 143** serão efetuados até 2 (dois) dias … |
| `art147_cpt` | Art. 147, caput | … de trabalho se extinguir em prazo **predeterminado** antes de completar 12 (doze) meses … / … de completar 12 (doze) meses de **serviço** terá direito à remuneração relativa ao … | … de trabalho se extinguir em prazo **predeterminado,** antes de completar 12 (doze) meses … / … de completar 12 (doze) meses de **serviço,** terá direito à remuneração relativa ao … |
| `art150_par1` | Art. 150, § 1º | As férias poderão ser **concedidas** a pedido dos interessados e com … | As férias poderão ser **concedidas,** a pedido dos interessados e com … |
| `art150_par3` | Art. 150, § 3º | … artigo, deverão pedi-las, por escrito, ao **armador** antes do início da viagem, no … | … artigo, deverão pedi-las, por escrito, ao **armador,** antes do início da viagem, no … |
| `art150_par6` | Art. 150, § 6º | … 2 (dois) períodos de férias do **marítimo** mediante requerimento justificado: | … 2 (dois) períodos de férias do **marítimo,** mediante requerimento justificado: |
| `art162_par1u_ali2` | Art. 162, Parágrafo único, b) | o **número** mínimo de profissionais especializados exigido de … | o **numero** mínimo de profissionais especializados exigido de … |
| `art163_par1u` | Art. 163, Parágrafo único | … a composição e o funcionamento das **CIPAs.** | … a composição e o funcionamento das **CIPA (s).** |
| `art165_cpt` | Art. 165, caput | … titulares da representação dos empregados nas **CIPAs** não poderão sofrer despedida arbitrária, entendendo-se … | … titulares da representação dos empregados nas **CIPA (s)** não poderão sofrer despedida arbitrária, entendendo-se … |
| `art192_cpt` | Art. 192, caput | … e 10% (dez por cento) do **salário mínimo** da região, segundo se classifiquem nos … | … e 10% (dez por cento) do **salário-mínimo** da região, segundo se classifiquem nos … |
| `art193_cpt_inc2` | Art. 193, caput, II | … atividades profissionais de segurança pessoal ou **patrimonial;** | … atividades profissionais de segurança pessoal ou **patrimonial.** |
| `art200_cpt_inc3` | Art. 200, caput, III | … desmoronamentos e soterramentos, eliminação de poeiras, **gases etc.,** e facilidades de rápida saída dos … | … desmoronamentos e soterramentos, eliminação de poeiras, **gases, etc.** e facilidades de rápida saída dos … |
| `art200_cpt_inc4` | Art. 200, caput, IV | … portas e paredes, construção de paredes **contra fogo,** diques e outros anteparos, assim como … | … portas e paredes, construção de paredes **contra-fogo,** diques e outros anteparos, assim como … |
| `art200_cpt_inc6` | Art. 200, caput, VI | … cabíveis para eliminação ou atenuação desses **efeitos,** limites máximos quanto ao tempo de … / … trabalhador, exames médicos obrigatórios, limites de **idade,** controle permanente dos locais de trabalho … | … cabíveis para eliminação ou atenuação desses **efeitos** limites máximos quanto ao tempo de … / … trabalhador, exames médicos obrigatórios, limites de **idade** controle permanente dos locais de trabalho … |
| `art200_cpt_inc8` | Art. 200, caput, VIII | … de trabalho, inclusive nas sinalizações de **perigo;** | … de trabalho, inclusive nas sinalizações de **perigo.** |
| `art224_par2` | Art. 224, § 2º | As disposições **deste** artigo não se aplicam aos que … / … ou que desempenhem outros cargos de **confiança,** desde que o valor da gratificação … / … gratificação não seja inferior a um **terço** do salário do cargo efetivo. | As disposições **dêste** artigo não se aplicam aos que … / … ou que desempenhem outros cargos de **confiança** desde que o valor da gratificação … / … gratificação não seja inferior a um **têrço** do salário do cargo efetivo. |
| `art239_par4` | Art. 239, § 4º | … modelo aprovado pelo Ministro do Trabalho, **Indústria** e Comércio. / … pelo Ministro do Trabalho, Indústria e **Comércio.** | … modelo aprovado pelo Ministro do Trabalho, **Industria** e Comercio. / … pelo Ministro do Trabalho, Industria e **Comercio.** |
| `art248_par2` | Art. 248, § 2º | … médico, possam prejudicar a saúde do **tripulante,** serão executados por períodos não maiores … | … médico, possam prejudicar a saúde do **tripulante** serão executados por períodos não maiores … |
| `art250_cpt` | Art. 250, caput | … equivalente no dia seguinte ou no **subsequente,** dentro das do trabalho normal, ou … | … equivalente no dia seguinte ou no **subsequente** dentro das do trabalho normal, ou … |
| `art251_par1u` | Art. 251, Parágrafo único | … modelos organizados pelo Ministério do Trabalho, **Indústria** e Comércio, serão escriturados em dia … / … pelo Ministério do Trabalho, Indústria e **Comércio,** serão escriturados em dia pelo comandante … | … modelos organizados pelo Ministério do Trabalho, **Industria** e Comercio, serão escriturados em dia … / … pelo Ministério do Trabalho, Industria e **Comercio,** serão escriturados em dia pelo comandante … |
| `art253_par1u` | Art. 253, Parágrafo único | … mapa oficial do Ministério do Trabalho, **Indústria** e Comércio, a 15º (quinze graus), … / … do Ministério do Trabalho, Indústria e **Comércio,** a 15º (quinze graus), na quarta … | … mapa oficial do Ministério do Trabalho, **Industria** e Comercio, a 15º (quinze graus), … / … do Ministério do Trabalho, Industria e **Comercio,** a 15º (quinze graus), na quarta … |
| `art311_cpt_ali4` | Art. 311, caput, d) | **Carteira** de Trabalho e Previdência Social. / Carteira de **Trabalho** e Previdência Social. / Carteira de Trabalho e **Previdência Social.** | **carteira** de trabalho e previdência social. / carteira de **trabalho** e previdência social. / carteira de trabalho e **previdência social.** |
| `art311_par1` | Art. 311, § 1º | … será feita a necessária declaração na **Carteira** de Trabalho e Previdência Social. / … a necessária declaração na Carteira de **Trabalho** e Previdência Social. / … declaração na Carteira de Trabalho e **Previdência Social.** | … será feita a necessária declaração na **carteira** de trabalho e previdência social. / … a necessária declaração na carteira de **trabalho** e previdência social. / … declaração na carteira de trabalho e **previdência social.** |
| `art311_par2` | Art. 311, § 2º | … 60 dias para a apresentação da **Carteira** de Trabalho e Previdência Social, fazendo-se … / … para a apresentação da Carteira de **Trabalho** e Previdência Social, fazendo-se o registro … / … apresentação da Carteira de Trabalho e **Previdência Social,** fazendo-se o registro condicionado a essa… | … 60 dias para a apresentação da **carteira** de trabalho e previdência social, fazendo-se … / … para a apresentação da carteira de **trabalho** e previdência social, fazendo-se o registro … / … apresentação da carteira de trabalho e **previdência social,** fazendo-se o registro condicionado a essa… |
| `art312_cpt` | Art. 312, caput | … exigência constante do art. 311, letra **d,** da presente seção. | … exigência constante do art. 311, letra **"d,"** da presente seção. |
| `art312_par2` | Art. 312, § 2º | … diretores-proprietários regularmente inscritos será fornecido um **certificado,** do qual deverão constar o livro … | … diretores-proprietários regularmente inscritos será fornecido um **certificado** do qual deverão constar o livro … |
| `art313_cpt` | Art. 313, caput | Aqueles que, sem **caráter** profissional, exercerem atividades jornalísticas, visando fins … | Aqueles que, sem **carater** profissional, exercerem atividades jornalísticas, visando fins … |
| `art325_cpt_ali3` | Art. 325, caput, c) | … tempo da publicação do Decreto nº **24.693,** de 12 de julho de 1934, … | … tempo da publicação do Decreto nº **24.693** de 12 de julho de 1934, … |
| `art325_par2_ali1` | Art. 325, § 2º, a) | … de revalidação do diploma, se exerciam, **legitimamente** na República, a profissão de químico … | … de revalidação do diploma, se exerciam, **legitimamente,** na República, a profissão de químico … |
| `art326_par1_ali3` | Art. 326, § 1º, c) | … de químico, químico industrial, químico industrial **agrícola,** ou engenheiro químico, expedido por escola … | … de químico, químico industrial, químico industrial **agrícola** ou engenheiro químico, expedido por escola … |
| `art326_par1_ali6` | Art. 326, § 1º, f) | **achar-se,** o estrangeiro, ao ser promulgada a … | **achar-se** o estrangeiro, ao ser promulgada a … |
| `art326_par2_ali1` | Art. 326, § 2º, a) | do diploma devidamente **autenticado,** no caso da alínea "b" do … | do diploma devidamente **autenticado** no caso da alínea "b" do … |
| `art326_par3` | Art. 326, § 3º | … órgãos regionais do Ministério do Trabalho, **Indústria** e Comércio, nos Estados e no … / … do Ministério do Trabalho, Indústria e **Comércio,** nos Estados e no Território do … | … órgãos regionais do Ministério do Trabalho, **Industria** e Comercio, nos Estados e no … / … do Ministério do Trabalho, Industria e **Comercio,** nos Estados e no Território do … |
| `art328_par1u` | Art. 328, Parágrafo único | … Delegacias Regionais do Ministério do Trabalho, **Indústria** e Comércio, nos Estados, publicarão, periodicamente, … / … do Ministério do Trabalho, Indústria e **Comércio,** nos Estados, publicarão, periodicamente, a lista … | … Delegacias Regionais do Ministério do Trabalho, **Industria** e Comercio, nos Estados, publicarão, periodicamente, … / … do Ministério do Trabalho, Industria e **Comercio,** nos Estados, publicarão, periodicamente, a lista … |
| `art336_cpt` | Art. 336, caput | … de 12 de julho de 1934, **requer-se** como condição essencial, que os candidatos … | … de 12 de julho de 1934, **requer-se,** como condição essencial, que os candidatos … |
| `art342_cpt` | Art. 342, caput | … autoridades regionais do Ministério do Trabalho, **Indústria** e Comércio, nos Estados e Território … / … do Ministério do Trabalho, Indústria e **Comércio,** nos Estados e Território do Acre. | … autoridades regionais do Ministério do Trabalho, **Industria** e Comercio, nos Estados e Território … / … do Ministério do Trabalho, Industria e **Comercio,** nos Estados e Território do Acre. |
| `art345_cpt` | Art. 345, caput | Verificando-se, pelo Ministério do Trabalho, **Indústria** e Comércio, serem falsos os diplomas … / … pelo Ministério do Trabalho, Indústria e **Comércio,** serem falsos os diplomas ou outros … | Verificando-se, pelo Ministério do Trabalho, **Industria** e Comercio, serem falsos os diplomas … / … pelo Ministério do Trabalho, Industria e **Comercio,** serem falsos os diplomas ou outros … |
| `art347_cpt` | Art. 347, caput | **Àqueles** que exercerem a profissão de químico … | **Aqueles** que exercerem a profissão de químico … |
| `art348_cpt` | Art. 348, caput | … do Trabalho, sujeito à aprovação do **ministro,** ser cassadas as garantias asseguradas por … | … do Trabalho, sujeito à aprovação do **Ministro,** ser cassadas as garantias asseguradas por … |
| `art350_cpt` | Art. 350, caput | … de qualquer usina, fábrica, ou laboratório **industrial** ou de análise deverá, dentro de … | … de qualquer usina, fábrica, ou laboratório **indústrial** ou de análise deverá, dentro de … |
| `art350_par1` | Art. 350, § 1º | … o químico e o proprietário da **usina, fábrica** ou laboratório, será esse documento apresentado, … | … o químico e o proprietário da **usina fábrica,** ou laboratório, será esse documento apresentado, … |
| `art351_cpt` | Art. 351, caput | Os infratores dos dispositivos do presente **capítulo** incorrerão na multa de cinquenta a … | Os infratores dos dispositivos do presente **Capítulo** incorrerão na multa de cinquenta a … |
| `art352_par1_ali15` | Art. 352, § 1º, o) | nas empresas de **mineração.** | nas empresas de **mineração;** |
| `art354_par1u` | Art. 354, Parágrafo único | … de empregados, com as exceções desta **lei,** como ainda em relação à correspondente … | … de empregados, com as exceções desta **Lei,** como ainda em relação à correspondente … |
| `art357_cpt` | Art. 357, caput | … a juízo do Ministério do Trabalho, **Indústria** e Comércio haja falta de trabalhadores … / … do Ministério do Trabalho, Indústria e **Comércio** haja falta de trabalhadores nacionais. | … a juízo do Ministério do Trabalho, **Industria** e Comercio, haja falta de trabalhadores … / … do Ministério do Trabalho, Industria e **Comercio,** haja falta de trabalhadores nacionais. |
| `art358_cpt` | Art. 358, caput | … a juízo do Ministério do Trabalho, **Indústria** e Comércio à que é exercida … / … do Ministério do Trabalho, Indústria e **Comércio** à que é exercida por estrangeiro … | … a juízo do Ministério do Trabalho, **Industria** e Comercio, à que é exercida … / … do Ministério do Trabalho, Industria e **Comercio,** à que é exercida por estrangeiro … |
| `art358_cpt_ali2` | Art. 358, caput, b) | … mediante aprovação do Ministério do Trabalho, **Indústria** e Comércio houver quadro organizado em … / … do Ministério do Trabalho, Indústria e **Comércio** houver quadro organizado em carreira em … | … mediante aprovação do Ministério do Trabalho, **Industria** e Comercio, houver quadro organizado em … / … do Ministério do Trabalho, Industria e **Comercio,** houver quadro organizado em carreira em … |
| `art360_par2` | Art. 360, § 2º | … repartições competentes do Ministério do Trabalho, **Indústria** e Comércio, ou, onde não as … / … do Ministério do Trabalho, Indústria e **Comércio,** ou, onde não as houver, às … | … repartições competentes do Ministério do Trabalho, **Industria** e Comercio, ou, onde não as … / … do Ministério do Trabalho, Industria e **Comercio,** ou, onde não as houver, às … |
| `art362_par2` | Art. 362, § 2º | … de considerada pela repartição fiscalizadora, será **remetida, anualmente,** ao Departamento Nacional de Mão-de-Obra (DNMO), … | … de considerada pela repartição fiscalizadora, será **remetida anualmente** ao Departamento Nacional de Mão-de-Obra (DNMO), … |
| `art364_par1u` | Art. 364, Parágrafo único | … atender afinal ao cumprimento do texto **infringido,** poderá ser-lhe cassada a concessão ou … | … atender afinal ao cumprimento do texto **infringido** poderá ser-lhe cassada a concessão ou … |
| `art366_cpt` | Art. 366, caput | … art. 359 deste Capítulo, valerá, a **título** precário, como documento hábil, uma certidão, … | … art. 359 deste Capítulo, valerá, a **titulo** precário, como documento hábil, uma certidão, … |
| `art367_cpt` | Art. 367, caput | … por ato do Ministro do Trabalho, **Indústria** e Comércio, mediante representação fundamentada da … / … do Ministro do Trabalho, Indústria e **Comércio,** mediante representação fundamentada da associação sindical. | … por ato do Ministro do Trabalho, **Industria** e Comercio, mediante representação fundamentada da … / … do Ministro do Trabalho, Industria e **Comercio,** mediante representação fundamentada da associação sindical. |
| `art367_par1u` | Art. 367, Parágrafo único | … Estatística da Previdência e Trabalho deverá **promover** e manter em dia, estudos necessários … | … Estatística da Previdência e Trabalho deverá **promover,** e manter em dia, estudos necessários … |
| `art382_cpt` | Art. 382, caput | … de trabalho, haverá um intervalo de **11 (onze)** horas consecutivas, no mínimo, destinado ao … | … de trabalho, haverá um intervalo de **11(onze)** horas consecutivas, no mínimo, destinado ao … |
| `art388_cpt` | Art. 388, caput | … autoridade competente, o Ministro do Trabalho, **Indústria** e Comércio poderá estabelecer derrogações totais … / … o Ministro do Trabalho, Indústria e **Comércio** poderá estabelecer derrogações totais ou parciais … | … autoridade competente, o Ministro do Trabalho, **Industria** e Comercio poderá estabelecer derrogações totais … / … o Ministro do Trabalho, Industria e **Comercio** poderá estabelecer derrogações totais ou parciais … |
| `art389_cpt_inc3` | Art. 389, caput, III | … não seja exigida a troca de **roupa,** e outros, a critério da autoridade … | … não seja exigida a troca de **roupa** e outros, a critério da autoridade … |
| `art389_par1` | Art. 389, § 1º | … que trabalharem pelo menos 30 (trinta) **mulheres,** com mais de 16 (dezesseis) anos … / … mais de 16 (dezesseis) anos de **idade,** terão local apropriado onde seja permitido … | … que trabalharem pelo menos 30 (trinta) **mulheres** com mais de 16 (dezesseis) anos … / … mais de 16 (dezesseis) anos de **idade** terão local apropriado onde seja permitido … |
| `art389_par2` | Art. 389, § 2º | … cargo do SESI, do SESC, da **LBA,** ou de entidades sindicais. | … cargo do SESI, do SESC, da **LBA** ou de entidades sindicais. |
| `art390_cpt` | Art. 390, caput | … 20 (vinte) quilos para o trabalho **contínuo,** ou 25 (vinte e cinco) quilos … | … 20 (vinte) quilos para o trabalho **continuo,** ou 25 (vinte e cinco) quilos … |
| `art391_par1u` | Art. 391, Parágrafo único | … serão permitidos em regulamentos de qualquer **natureza,** contratos coletivos ou individuais de trabalho, … | … serão permitidos em regulamentos de qualquer **natureza** contratos coletivos ou individuais de trabalho, … |
| `art394_cpt` | Art. 394, caput | … desde que este seja prejudicial à **gestação.** | … desde que este seja prejudicial à **gestação.)** |
| `art397_cpt` | Art. 397, caput | O SESI, o SESC, a **LBA,** e outras entidades públicas destinadas à … | O SESI, o SESC, a **LBA** e outras entidades públicas destinadas à … |
| `art399_cpt` | Art. 399, caput | O Ministro do Trabalho, **Indústria** e Comércio conferirá diploma de benemerência … / O Ministro do Trabalho, Indústria e **Comércio** conferirá diploma de benemerência aos empregadores … | O Ministro do Trabalho, **Industria** e Comercio conferirá diploma de benemerência … / O Ministro do Trabalho, Industria e **Comercio** conferirá diploma de benemerência aos empregadores … |
| `art401_cpt` | Art. 401, caput | … autoridades competentes do Ministério do Trabalho, **Indústria** e Comércio ou por aquelas que … / … do Ministério do Trabalho, Indústria e **Comércio** ou por aquelas que exerçam funções … | … autoridades competentes do Ministério do Trabalho, **Industria** e Comercio ou por aquelas que … / … do Ministério do Trabalho, Industria e **Comercio** ou por aquelas que exerçam funções … |
| `art402_cpt` | Art. 402, caput | … o trabalhador de quatorze até dezoito **anos.** | … o trabalhador de quatorze até dezoito **anos** |
| `art405_cpt_inc1` | Art. 405, caput, I | … ou insalubres, constantes de quadro para **esse** fim aprovado pelo Diretor Geral do … | … ou insalubres, constantes de quadro para **êsse** fim aprovado pelo Diretor Geral do … |
| `art405_par3_ali2` | Art. 405, § 3º, b) | em **empresas** circenses, em funções de acrobata, saltimbanco, … / em empresas circenses, em funções de **acrobata,** saltimbanco, ginasta e outras semelhantes; | em **emprêsas** circenses, em funções de acróbata, saltimbanco, … / em emprêsas circenses, em funções de **acróbata,** saltimbanco, ginasta e outras semelhantes; |
| `art406_cpt` | Art. 406, caput | … a que se referem as letras **a** e b do § 3º do … / … se referem as letras a e **b** do § 3º do art. 405: | … a que se referem as letras **"a"** e "b" do § 3º do … / … se referem as letras "a" e **"b"** do § 3º do art. 405: |
| `art407_cpt` | Art. 407, caput | … saúde, ao seu desenvolvimento físico ou **à** sua moralidade, poderá ela obrigá-lo a … | … saúde, ao seu desenvolvimento físico ou **a** sua moralidade, poderá ela obrigá-lo a … |
| `art412_cpt` | Art. 412, caput | … intervalo de repouso, não inferior a **11 (onze)** horas. | … intervalo de repouso, não inferior a **11(onze)** horas. |
| `art413_cpt_inc2` | Art. 413, caput, II | excepcionalmente, por motivo de **força** maior, até o máximo de 12 … / … 12 (doze) horas, com acréscimo salarial **de** pelo menos 25% (vinte e cinco … / … horas, com acréscimo salarial de pelo **menos** 25% (vinte e cinco por cento) … | excepcionalmente, por motivo de **fôrça** maior, até o máximo de 12 … / … 12 (doze) horas, com acréscimo salarial **de,** pelo menos, 25% (vinte e cinco … / … horas, com acréscimo salarial de, pelo **menos,** 25% (vinte e cinco por cento) … |
| `art423_cpt` | Art. 423, caput | … não poderá fazer outras anotações na **Carteira** de Trabalho e Previdência Social além … / … fazer outras anotações na Carteira de **Trabalho** e Previdência Social além das referentes … / … anotações na Carteira de Trabalho e **Previdência Social** além das referentes ao salário, data … | … não poderá fazer outras anotações na **carteira** de trabalho e previdência social além … / … fazer outras anotações na carteira de **trabalho** e previdência social além das referentes … / … anotações na carteira de trabalho e **previdência social** além das referentes ao salário, data … |
| `art430_cpt_inc2` | Art. 430, caput, II | … dos Direitos da Criança e do **Adolescente;** | … dos Direitos da Criança e do **Adolescente.** |
| `art434_cpt` | Art. 434, caput | Os infratores das disposições **deste** Capítulo ficam sujeitos à multa de … / … (um) salário mínimo regional, aplicada tantas **vezes** quantos forem os menores empregados em … / … quantos forem os menores empregados em **desacordo** com a lei, não podendo, todavia, … | Os infratores das disposições **dêste** Capítulo ficam sujeitos à multa de … / … (um) salário mínimo regional, aplicada tantas **vêzes** quantos forem os menores empregados em … / … quantos forem os menores empregados em **desacôrdo** com a lei, não podendo, todavia, … |
| `art435_cpt` | Art. 435, caput | … da emissão de nova via a **empresa** que fizer na Carteira de Trabalho … / … na Carteira de Trabalho e Previdência **social,** anotação não prevista em lei. | … da emissão de nova via a **emprêsa** que fizer na Carteira de Trabalho … / … na Carteira de Trabalho e Previdência **Social** anotação não prevista em lei. |
| `art438_cpt` | Art. 438, caput | … para impor as penalidades previstas neste **capítulo:** | … para impor as penalidades previstas neste **Capítulo:** |
| `art438_cpt_ali2` | Art. 438, caput, b) | … delegados regionais do Ministério do Trabalho, **Indústria** e Comércio ou os funcionários por … / … do Ministério do Trabalho, Indústria e **Comércio** ou os funcionários por eles designados … | … delegados regionais do Ministério do Trabalho, **Industria** e Comercio ou os funcionários por … / … do Ministério do Trabalho, Industria e **Comercio** ou os funcionários por eles designados … |
| `art447_cpt` | Art. 447, caput | … como se a tivessem estatuído os **interessados,** na conformidade dos preceitos jurídicos adequados … | … como se a tivessem estatuído os **interessados** na conformidade dos preceitos jurídicos adequados … |
| `art449_par1` | Art. 449, § 1º | Na **falência,** constituirão créditos privilegiados a totalidade dos … | Na **falência** constituirão créditos privilegiados a totalidade dos … |
| `art451_cpt` | Art. 451, caput | … expressamente, for prorrogado mais de uma **vez,** passará a vigorar sem determinação de … | … expressamente, for prorrogado mais de uma **vez** passará a vigorar sem determinação de … |
| `art457_cpt` | Art. 457, caput | … salário devido e pago diretamente pelo **empregador** como contraprestação do serviço, as gorjetas … | … salário devido e pago diretamente pelo **empregador,** como contraprestação do serviço, as gorjetas … |
| `art458_cpt` | Art. 458, caput | … alimentação, habitação, vestuário ou outras prestações **in natura** que a empresa, por força do … / … in natura que a empresa, por **força** do contrato ou do costume, fornecer … | … alimentação, habitação, vestuário ou outras prestações **"in natura"** que a empresa, por fôrça do … / … "in natura" que a empresa, por **fôrça** do contrato ou do costume, fornecer … |
| `art461_par4` | Art. 461, § 4º | O trabalhador readaptado em nova **função,** por motivo de deficiência física ou … / … atestada pelo órgão competente da Previdência **Social,** não servirá de paradigma para fins … | O trabalhador readaptado em nova **função** por motivo de deficiência física ou … / … atestada pelo órgão competente da Previdência **Social** não servirá de paradigma para fins … |
| `art462_par4` | Art. 462, § 4º | … disposto neste Capítulo, é vedado às **empresas** limitar, por qualquer forma, a liberdade … / … forma, a liberdade dos empregados de **dispor** do seu salário. | … disposto neste Capítulo, é vedado às **emprêsas** limitar, por qualquer forma, a liberdade … / … forma, a liberdade dos empregados de **dispôr** do seu salário. |
| `art467_cpt` | Art. 467, caput | … de pagá-las acrescidas de cinquenta por **cento.** | … de pagá-las acrescidas de cinquenta por **cento."** |
| `art469_par2` | Art. 469, § 2º | É **lícita** a transferência quando ocorrer extinção do … | É **licita** a transferência quando ocorrer extinção do … |
| `art473_cpt_inc1` | Art. 473, caput, I | … ou pessoa que, declarada em sua **Carteira** de Trabalho e Previdência Social, viva … / … que, declarada em sua Carteira de **Trabalho** e Previdência Social, viva sob sua … / … em sua Carteira de Trabalho e **Previdência Social,** viva sob sua dependência econômica; | … ou pessoa que, declarada em sua **carteira** de trabalho e previdência social, viva … / … que, declarada em sua carteira de **trabalho** e previdência social, viva sob sua … / … em sua carteira de trabalho e **previdência social,** viva sob sua dependência econômica; |
| `art473_cpt_inc5` | Art. 473, caput, V | … fim de se alistar eleitor, nos **termos** da lei respectiva; / … alistar eleitor, nos termos da lei **respectiva;** | … fim de se alistar eleitor, nos **têrmos** da lei respectiva. / … alistar eleitor, nos têrmos da lei **respectiva.** |
| `art473_cpt_inc6` | Art. 473, caput, VI | … agosto de 1964 (Lei do Serviço **Militar);** | … agosto de 1964 (Lei do Serviço **Militar).** |
| `art473_cpt_inc7` | Art. 473, caput, VII | … para ingresso em estabelecimento de ensino **superior;** | … para ingresso em estabelecimento de ensino **superior.** |
| `art473_cpt_inc8` | Art. 473, caput, VIII | … necessário, quando tiver que comparecer a **juízo;** | … necessário, quando tiver que comparecer a **juízo.** |
| `art473_cpt_inc9` | Art. 473, caput, IX | … internacional do qual o Brasil seja **membro;** | … internacional do qual o Brasil seja **membro.** |
| `art473_cpt_inc11` | Art. 473, caput, XI | … até 6 (seis) anos em consulta **médica;** | … até 6 (seis) anos em consulta **médica.** |
| `art478_par4` | Art. 478, § 4º | Para os empregados que trabalhem **à** comissão ou que tenham direito a … | Para os empregados que trabalhem **a** comissão ou que tenham direito a … |
| `art479_cpt` | Art. 479, caput | … que, sem justa causa, despedir o **empregado,** será obrigado a pagar-lhe, a título … / … empregado, será obrigado a pagar-lhe, a **título** de indenização, e por metade, a … | … que, sem justa causa, despedir o **empregado** será obrigado a pagar-lhe, a titulo … / … empregado será obrigado a pagar-lhe, a **titulo** de indenização, e por metade, a … |
| `art482_cpt_ali10` | Art. 482, caput, j) | … mesmas condições, salvo em caso de **legítima-defesa,** própria ou de outrem; | … mesmas condições, salvo em caso de **legítima defesa,** própria ou de outrem; |
| `art482_cpt_ali11` | Art. 482, caput, k) | … superiores hierárquicos, salvo em caso de **legítima-defesa,** própria ou de outrem; | … superiores hierárquicos, salvo em caso de **legítima defesa,** própria ou de outrem; |
| `art482_cpt_ali12` | Art. 482, caput, l) | prática constante de jogos de **azar;** | prática constante de jogos de **azar.** |
| `art482_par1u` | Art. 482, Parágrafo único | … igualmente justa causa para dispensa de **empregado,** a prática, devidamente comprovada em inquérito … | … igualmente justa causa para dispensa de **empregado** a prática, devidamente comprovada em inquérito … |
| `art483_par3` | Art. 483, § 3º | Nas hipóteses das letras **d** e g, poderá o empregado pleitear … / Nas hipóteses das letras d e **g,** poderá o empregado pleitear a rescisão … | Nas hipóteses das letras **"d"** e "g," poderá o empregado pleitear … / Nas hipóteses das letras "d" e **"g,"** poderá o empregado pleitear a rescisão … |
| `art487_cpt` | Art. 487, caput | … sem justo motivo, quiser rescindir o **contrato,** deverá avisar a outra da sua … / … deverá avisar a outra da sua **resolução,** com a antecedência mínima de: | … sem justo motivo, quiser rescindir o **contrato** deverá avisar a outra da sua … / … deverá avisar a outra da sua **resolução** com a antecedência mínima de: |
| `art487_par1` | Art. 487, § 1º | … salários correspondentes ao prazo do aviso, **garantida, sempre,** a integração desse período no seu … | … salários correspondentes ao prazo do aviso, **garantida sempre** a integração desse período no seu … |
| `art501_par2` | Art. 501, § 2º | … de força maior que não afetar **substancialmente,** nem for suscetível de afetar, em … / … a situação econômica e financeira da **empresa,** não se aplicam as restrições desta … | … de força maior que não afetar **substâncialmente,** nem for suscetível de afetar, em … / … a situação econômica e financeira da **empresa** não se aplicam as restrições desta … |
| `art510_cpt` | Art. 510, caput | … de valor igual a 1 (um) **salário-mínimo regional** elevada ao dobro, no caso de … | … de valor igual a 1 (um) **salário mínimo regional,** elevada ao dobro, no caso de … |
| `art511_cpt` | Art. 511, caput | … como empregadores, empregados, agentes ou trabalhadores **autônomos,** ou profissionais liberais, exerçam, respectivamente, a … / … agentes ou trabalhadores autônomos, ou profissionais **liberais,** exerçam, respectivamente, a mesma atividade ou … | … como empregadores, empregados, agentes ou trabalhadores **autônomos** ou profissionais liberais exerçam, respectivamente, a … / … agentes ou trabalhadores autônomos ou profissionais **liberais** exerçam, respectivamente, a mesma atividade ou … |
| `art511_par4` | Art. 511, § 4º | … é homogênea e a associação é **natural.** | … é homogênea e a associação é **natural.,** |
| `art513_cpt` | Art. 513, caput | São prerrogativas dos **Sindicatos:** | São prerrogativas dos **sindicatos:** |
| `art514_cpt` | Art. 514, caput | São deveres dos **Sindicatos:** | São deveres dos **sindicatos:** |
| `art514_cpt_ali3` | Art. 514, caput, c) | promover a conciliação nos dissídios de **trabalho;** | promover a conciliação nos dissídios de **trabalho.** |
| `art514_par1u` | Art. 514, Parágrafo único | Os **Sindicatos** de empregados terão, outrossim, o dever … | Os **sindicatos** de empregados terão, outrossim, o dever … |
| `art515_cpt` | Art. 515, caput | … seguintes requisitos para serem reconhecidas como **Sindicatos:** | … seguintes requisitos para serem reconhecidas como **sindicatos:** |
| `art515_cpt_ali3` | Art. 515, caput, c) | exercício do cargo de **Presidente** por brasileiro nato, e dos demais … | exercício do cargo de **presidente** por brasileiro nato, e dos demais … |
| `art515_par1u` | Art. 515, Parágrafo único | O **Ministro** do Trabalho, Indústria, e Comércio poderá, … / … e Comércio poderá, excepcionalmente, reconhecer como **Sindicato** a associação cujo número de associados … / … a que se refere a alínea **"a."** | O **ministro** do Trabalho, Indústria, e Comércio poderá, … / … e Comércio poderá, excepcionalmente, reconhecer como **sindicato** a associação cujo número de associados … / … a que se refere a alínea **a.** |
| `art517_cpt` | Art. 517, caput | Os **Sindicatos** poderão ser distritais, municipais, intermunicipais, estaduais … / … de determinadas categorias ou profissões, o **Ministro** do Trabalho, Indústria, e Comércio poderá … / … ou profissões, o Ministro do Trabalho, **Indústria,** e Comércio poderá autorizar o reconhecimento … | Os **sindicatos** poderão ser distritais, municipais, intermunicipais, estaduais … / … de determinadas categorias ou profissões, o **ministro** do Trabalho, Indústria e Comércio poderá … / … ou profissões, o ministro do Trabalho, **Indústria** e Comércio poderá autorizar o reconhecimento … |
| `art517_par1` | Art. 517, § 1º | O **Ministro** do Trabalho, Indústria, e Comércio outorgará … / O Ministro do Trabalho, **Indústria,** e Comércio outorgará e delimitará a … / O Ministro do Trabalho, Indústria, e **Comércio** outorgará e delimitará a base territorial … | O **ministro** do Trabalho, Indústria e Comércio, outorgará … / O ministro do Trabalho, **Indústria** e Comércio, outorgará e delimitará a … / O ministro do Trabalho, Indústria e **Comércio,** outorgará e delimitará a base territorial … |
| `art518_cpt` | Art. 518, caput | … pedido de reconhecimento será dirigido ao **Ministro** do Trabalho, Indústria, e Comércio instruído … / … será dirigido ao Ministro do Trabalho, **Indústria,** e Comércio instruído com exemplar ou … / … ao Ministro do Trabalho, Indústria, e **Comércio instruído** com exemplar ou cópia autenticada… | … pedido de reconhecimento será dirigido ao **ministro** do Trabalho, Indústria e Comércio, instruido … / … será dirigido ao ministro do Trabalho, **Indústria** e Comércio, instruido com exemplar ou … / … ao ministro do Trabalho, Indústria e **Comércio, instruido** com exemplar ou cópia autenticada… |
| `art518_par1_ali3` | Art. 518, § 1º, c) | … de que a associação agirá como **órgão** de colaboração com os poderes públicos … | … de que a associação agirá como **orgão** de colaboração com os poderes públicos … |
| `art518_par2` | Art. 518, § 2º | … será regulado em instruções baixadas pelo **Ministro** do Trabalho, Indústria e Comércio. | … será regulado em instruções baixadas pelo **ministro** do Trabalho, Indústria e Comércio. |
| `art520_par1u` | Art. 520, Parágrafo único | … inadimplemento a sujeitará às sanções desta **Lei.** | … inadimplemento a sujeitará às sanções desta **lei.** |
| `art521_cpt_ali1` | Art. 521, caput, a) | … incompatíveis com as instituições e os **interesses** da Nação, bem como de candidaturas … / … candidaturas a cargos eletivos estranhos ao **Sindicato;** | … incompatíveis com as instituições e os **interêsses** da Nação, bem como de candidaturas … / … candidaturas a cargos eletivos estranhos ao **sindicato.** |
| `art521_cpt_ali2` | Art. 521, caput, b) | … com o de emprego remunerado pelo **Sindicato** ou por entidade sindical de grau … | … com o de emprego remunerado pelo **sindicato** ou por entidade sindical de grau … |
| `art521_cpt_ali3` | Art. 521, caput, c) | gratuidade do exercício dos cargos **eletivos;** | gratuidade do exercício dos cargos **eletivos.** |
| `art521_par1u` | Art. 521, Parágrafo único | … seu trabalho, poderá ser-lhe arbitrada pela **Assembléia Geral** uma gratificação nunca excedente da importância … | … seu trabalho, poderá ser-lhe arbitrada pela **assembléia geral** uma gratificação nunca excedente da importância … |
| `art522_par1` | Art. 522, § 1º | … elegerá, dentre os seus membros, o **Presidente** do Sindicato. / … os seus membros, o Presidente do **Sindicato.** | … elegerá, dentre os seus membros, o **presidente** do sindicato. / … os seus membros, o presidente do **sindicato.** |
| `art524_cpt` | Art. 524, caput | Serão sempre tomadas por escrutínio **secreto** na forma estatutária as deliberações da … / … tomadas por escrutínio secreto na forma **estatutária** as deliberações da assembléia geral concernentes … / … na forma estatutária as deliberações da **assembléia geral** concernentes aos seguintes assunt… | Serão sempre tomadas por escrutínio **secreto,** na forma estatutária, as deliberações da … / … tomadas por escrutínio secreto, na forma **estatutária,** as deliberações da Assembléia Geral concernentes … / … na forma estatutária, as deliberações da **Assembléia Geral** concernentes aos seguintes a… |
| `art524_cpt_ali1` | Art. 524, caput, a) | … de associado para representação da respectiva **categoria,** prevista em lei; | … de associado para representação da respectiva **categoria** prevista em lei; |
| `art524_cpt_ali4` | Art. 524, caput, d) | julgamento dos atos da **diretoria,** relativos a penalidades impostas a associados; | julgamento dos atos da **Diretoria,** relativos a penalidades impostas a associados; |
| `art524_cpt_ali5` | Art. 524, caput, e) | … trabalho. Neste caso, as deliberações da **assembléia geral** só serão consideradas válidas quando ela … / … dos estatutos da entidade sindical. O **"quorum"** para validade da assembléia será de … / … sindical. O "quorum" para validade da **assembléia** será de metade mais um dos … | … trabalho. Neste caso, as deliberações da **Assembléia Geral** só serão consideradas válidas quando ela … / … dos estatutos da entidade sindical. O **quorum** para validade da Assembléia será de … / … sindical. O quorum para validade da **Assembléia** será de metade mais um dos … |
| `art524_par1` | Art. 524, § 1º | … eleição para cargos de diretoria e **Conselho Fiscal** será realizada por escrutínio secreto, durante … / … contínuas, pelo menos, na sede do **sindicato,** na de suas delegacias e seções … | … eleição para cargos de diretoria e **conselho fiscal** será realizada por escrutínio secreto, durante … / … contínuas, pelo menos, na sede do **Sindicato,** na de suas delegacias e seções … |
| `art524_par4` | Art. 524, § 4º | … aludidos associados, proclamando o Presidente da **Mesa** apuradora em qualquer dessas hipóteses os … | … aludidos associados, proclamando o Presidente da **mesa** apuradora em qualquer dessas hipóteses os … |
| `art525_par1u_ali1` | Art. 525, Parágrafo único, a) | os **Delegados** do Ministério do Trabalho, Indústria e … / … do Ministério do Trabalho, Indústria e **Comércio** especialmente designados pelo Ministro ou por … / … Indústria e Comércio especialmente designados pelo **Ministro** ou por quem o represente; | os **delegados** do Ministério do Trabalho, Indústria e … / … do Ministério do Trabalho, Indústria e **Comércio,** especialmente designados pelo ministro ou por … / … Indústria e Comércio, especialmente designados pelo **ministro** ou por quem o represente; |
| `art527_cpt` | Art. 527, caput | Na sede de cada **Sindicato** haverá um livro de registro, autenticado … / … do Ministério do Trabalho, Indústria e **Comércio** e do qual deverão constar: | Na sede de cada **sindicato** haverá um livro de registro, autenticado … / … do Ministério do Trabalho, Indústria e **Comércio,** e do qual deverão constar: |
| `art527_cpt_ali1` | Art. 527, caput, a) | tratando-se de sindicato de **empregadores,** a firma, individual ou coletiva, ou … / … civil, nacionalidade e residência dos respectivos **sócios,** ou, em se tratando de sociedade … | tratando-se de sindicato de **empregadores;** a firma, individual ou coletiva, ou … / … civil, nacionalidade e residência dos respectivos **sócios** ou, em se tratando de sociedade … |
| `art530_cpt` | Art. 530, caput | … ou profissional, nem permanecer no exercício **desses** cargos: | … ou profissional, nem permanecer no exercício **dêsses** cargos: |
| `art530_cpt_inc5` | Art. 530, caput, V | os que não estiverem no **gozo** de seus direitos políticos; | os que não estiverem no **gôzo** de seus direitos políticos; |
| `art531_cpt` | Art. 531, caput | Nas eleições para cargos de **Diretoria** e do Conselho Fiscal serão considerados … / … para cargos de Diretoria e do **Conselho Fiscal** serão considerados eleitos os candidatos que … | Nas eleições para cargos de **diretoria** e do conselho fiscal serão considerados … / … para cargos de diretoria e do **conselho fiscal** serão considerados eleitos os candidatos que … |
| `art531_par1` | Art. 531, § 1º | … nenhum dos candidatos essa maioria, proceder-se-á **a** nova convocação para dia posterior, sendo … | … nenhum dos candidatos essa maioria, proceder-se-á **à** nova convocação para dia posterior, sendo … |
| `art531_par4` | Art. 531, § 4º | O **Ministro** do Trabalho, Indústria e Comércio expedirá … | O **ministro** do Trabalho, Indústria e Comércio expedirá … |
| `art532_par3` | Art. 532, § 3º | Havendo protesto na ata da **Assembléia Eleitoral** ou recurso interposto dentro de 15 … / … até despacho final do processo a **Diretoria** e o Conselho Fiscal que se … / … do processo a Diretoria e o **Conselho Fiscal** que se encontrarem em exercício. | Havendo protesto na ata da **assembléia eleitoral** ou recurso interposto dentro de 15 … / … até despacho final do processo a **diretoria** e o conselho fiscal que se … / … do processo a diretoria e o **conselho fiscal** que se encontrarem em exercício. |
| `art534_par2` | Art. 534, § 2º | … Estados, podendo o Ministro do Trabalho, **Indústria** e Comércio autorizar a constituição de … / … o Ministro do Trabalho, Indústria e **Comércio** autorizar a constituição de federações interestaduais … / … e Comércio autorizar a constituição de **federações** interestaduais ou nacionais. | … Estados, podendo o Ministro do Trabalho, **Industria** e Comercio autorizar a constituição de … / … o Ministro do Trabalho, Industria e **Comercio** autorizar a constituição de Federações interestaduais … / … e Comercio autorizar a constituição de **Federações** interestaduais ou nacionais. |
| `art537_cpt` | Art. 537, caput | … de uma federação será dirigido ao **Ministro** do Trabalho, Indústria e Comércio acompanhado … / … ao Ministro do Trabalho, Indústria e **Comércio** acompanhado de um exemplar dos respectivos … / … das cópias autenticadas das atas da **Assembléia** de cada Sindicato ou federação que … | … de uma federação será dirigido ao **ministro** do Trabalho, Indústria e Comércio, acompanhado … / … ao ministro do Trabalho, Indústria e **Comércio,** acompanhado de um exemplar dos respectivos … / … das cópias autenticadas das atas da **assembléia** de cada sindicato ou federação que … |
| `art537_par1` | Art. 537, § 1º | … obedecerá às exigências contidas nas alíneas **"b"** e "c" do art. 515. / … exigências contidas nas alíneas "b" e **"c"** do art. 515. | … obedecerá às exigências contidas nas alíneas **b** e c do art. 515. / … exigências contidas nas alíneas b e **c** do art. 515. |
| `art537_par2` | Art. 537, § 2º | … reconhecimento das federações será expedida pelo **Ministro** do Trabalho, Indústria e Comércio, na … | … reconhecimento das federações será expedida pelo **ministro** do Trabalho, Indústria e Comércio, na … |
| `art538_cpt` | Art. 538, caput | … e confederações será exercida pelos seguintes **orgãos:** | … e confederações será exercida pelos seguintes **órgãos:** |
| `art538_cpt_ali2` | Art. 538, caput, b) | Conselho de **Representantes.** | Conselho de **Representantes;** |
| `art538_par3` | Art. 538, § 3º | O **presidente** da federação ou confederação será escolhido, … / … presidente da federação ou confederação será **escolhido,** dentre os seus membros, pela Diretoria. | O **Presidente** da federação ou confederação será escolhido … / … Presidente da federação ou confederação será **escolhido** dentre os seus membros, pela Diretoria. |
| `art543_par1` | Art. 543, § 1º | … perderá o mandato se a transferência **for** por ele solicitada, ou voluntariamente aceita. / … mandato se a transferência for por **ele solicitada,** ou voluntariamente aceita. / … transferência for por ele solicitada, ou **voluntariamente** aceita. | … perderá o mandato se a transferência **fôr** por êle solicitada ou voluntàriamente aceita. / … mandato se a transferência fôr por **êle solicitada** ou voluntàriamente aceita. / … transferência fôr por êle solicitada ou **voluntàriamente** aceita. |
| `art543_par2` | Art. 543, § 2º | … licença não remunerada, salvo assentimento da **empresa** ou cláusula contratual, o tempo em … / … das funções a que se refere **este** artigo. | … licença não remunerada, salvo assentimento da **emprêsa** ou cláusula contratual, o tempo em … / … das funções a que se refere **êste** artigo. |
| `art543_par3` | Art. 543, § 3º | … final do seu mandato, caso seja **eleito,** inclusive como suplente, salvo se cometer … | … final do seu mandato, caso seja **eleito** inclusive como suplente, salvo se cometer … |
| `art543_par5` | Art. 543, § 5º | Para os fins **deste** artigo, a entidade sindical comunicará por … / … entidade sindical comunicará por escrito à **empresa,** dentro de 24 (vinte e quatro) … / … eleição e posse, fornecendo, outrossim, a **este,** comprovante no mesmo sentido. O Ministério … | Para os fins **dêste** artigo, a entidade sindical comunicará por … / … entidade sindical comunicará por escrito à **emprêsa,** dentro de 24 (vinte e quatro) … / … eleição e posse, fornecendo, outrossim, a **êste,** comprovante no mesmo sentido. O Ministério … |
| `art544_cpt_inc1` | Art. 544, caput, I | para a admissão nos trabalhos de **empresa** que explore serviços públicos ou mantenha … / … públicos ou mantenha contrato com os **poderes** públicos; | para a admissão nos trabalhos de **emprêsa** que explore serviços públicos ou mantenha … / … públicos ou mantenha contrato com os **podêres** públicos; |
| `art544_cpt_inc5` | Art. 544, caput, V | … economia mista, quando sob ação de **despejo** em tramitação judicial; | … economia mista, quando sob ação de **despêjo** em tramitação judicial; |
| `art544_cpt_inc6` | Art. 544, caput, VI | … simples concedidos pelas agências financeiras do **Governo** ou a ele vinculadas; / … agências financeiras do Governo ou a **ele** vinculadas; | … simples concedidos pelas agências financeiras do **Govêrno** ou a êle vinculadas; / … agências financeiras do Govêrno ou a **êle** vinculadas; |
| `art544_cpt_inc7` | Art. 544, caput, VII | … exercício da profissão, quando financiados pelas **autarquias,** sociedades de economia mista ou agências … / … economia mista ou agências financeiras do **Governo;** | … exercício da profissão, quando financiados pelas **autarquias** sociedades de economia mista ou agências … / … economia mista ou agências financeiras do **Govêrno;** |
| `art547_par1u` | Art. 547, Parágrafo único | … ou de concessão dos favores será **indispensável** comprovar a sindicalização, ou oferecer prova, … | … ou de concessão dos favores será **indispensavel** comprovar a sindicalização, ou oferecer prova, … |
| `art549_par3` | Art. 549, § 3º | … número de associados com direito a **voto** após o transcurso de 10 (dez) … | … número de associados com direito a **voto,** após o transcurso de 10 (dez) … |
| `art549_par6` | Art. 549, § 6º | … pública, com edital publicado no Diário **Oficial** da União e na imprensa diária, … | … pública, com edital publicado no Diário **oficial** da União e na imprensa diária, … |
| `art550_cpt` | Art. 550, caput | … até 30 (trinta) dias antes do **inicio** do exercício financeiro a que se … | … até 30 (trinta) dias antes do **início** do exercício financeiro a que se … |
| `art550_par1_ali1` | Art. 550, § 1º, a) | no Diário **Oficial** da União-Seção I-Parte II, os orçamentos … | no Diário **oficial** da União-Seção I-Parte II, os orçamentos … |
| `art550_par1_ali2` | Art. 550, § 1º, b) | … orçamentos das federações estaduais e sindicatos **distritais,** municipais, intermunicipais e estaduais. | … orçamentos das federações estaduais e sindicatos **distritais** municipais, intermunicipais e estaduais. |
| `art550_par4_ali1` | Art. 550, § 4º, a) | o **superávit** financeiro apurado em balanço do exercício … | o **superavit** financeiro apurado em balanço do exercício … |
| `art551_par5` | Art. 551, § 5º | … e da demonstração do resultado do **exercício** o qual conterá os mesmos requisitos … | … e da demonstração do resultado do **exercício,** o qual conterá os mesmos requisitos … |
| `art553_cpt_ali5` | Art. 553, caput, e) | cassação da carta de **reconhecimento;** | cassação da carta de **reconhecimento.** |
| `art553_cpt_ali6` | Art. 553, caput, f) | … de 1/30 (um trinta avos) do **salário-mínimo** regional, aplicável ao associado que deixar … / … aplicável ao associado que deixar de **cumprir,** sem causa justificada, o disposto no … | … de 1/30 (um trinta avos) do **salário mínimo** regional, aplicável ao associado que deixar … / … aplicável ao associado que deixar de **cumprir** sem causa justificada, o disposto no … |
| `art575_cpt` | Art. 575, caput | O **Quadro** de Atividades e Profissões será revisto … / O Quadro de **Atividades** e Profissões será revisto de dois … / O Quadro de Atividades e **Profissões** será revisto de dois em dois … | O **quadro** de atividades e profissões será revisto … / O quadro de **atividades** e profissões será revisto de dois … / O quadro de atividades e **profissões** será revisto de dois em dois … |
| `art576_cpt_inc3` | Art. 576, caput, III | … (um) representante do Instituto Nacional de **Tecnologia** do Ministério da Indústria e do … | … (um) representante do Instituto Nacional de **Tecnologia,** do Ministério da Indústria e do … |
| `art576_par1` | Art. 576, § 1º | … Ministro do Trabalho e Previdência Social, **mediante:** | … Ministro do Trabalho e Previdência Social, **mediante.** |
| `art576_par1_ali2` | Art. 576, § 1º, b) | indicação do respectivo **Diretor-Geral,** quanto ao do DNMO; | indicação do respectivo **Diretor Geral,** quanto ao do DNMO; |
| `art576_par1_ali3` | Art. 576, § 1º, c) | … em conjunto, quanto aos representantes das **Categorias** econômicas e profissionais, de acordo com … / … das Categorias econômicas e profissionais, de **acordo** com as instruções que forem expedidas … | … em conjunto, quanto aos representantes das **categorias** econômicas e profissionais, de acôrdo com … / … das categorias econômicas e profissionais, de **acôrdo** com as instruções que forem expedidas … |
| `art576_par6` | Art. 576, § 6º | … Ministro do Trabalho e Previdência Social, **todas** as dúvidas e controvérsias concernentes à … | … Ministro do Trabalho e Previdência Social, **tôdas** as dúvidas e controvérsias concernentes à … |
| `art580_cpt` | Art. 580, caput | … será recolhida, de uma só vez, **anualmente** e consistirá: | … será recolhida, de uma só vez, **anualmente,** e consistirá: |
| `art580_cpt_inc3` | Art. 580, caput, III | … alíquotas, conforme a seguinte tabela progressiva: **CLASSE DE CAPITAL** \| ALÍQUOTA 1-até 150 vezes o … / … tabela progressiva: CLASSE DE CAPITAL \| **ALÍQUOTA 1-até** 150 vezes o maior valor-de-referência \| … / … ALÍQUOTA 1-até 150 vezes o maior **valor-de-referência** \| 0,8% 2-acima de 150 a… | … alíquotas, conforme a seguinte tabela progressiva: **Classe de Capital** \| Alíquota 1. \| até 150 … / … tabela progressiva: Classe de Capital \| **Alíquota 1. \| até** 150 vezes o maior valor-de-referência... \| … / … \| até 150 vezes o maior **valor-de-referência...** \| 0,8% 2. \| acima de … |
| `art580_par2` | Art. 580, § 2º | … de competência da contribuição, arredondando-se para **Cr$ 1,00** (um cruzeiro) a fração porventura existente. | … de competência da contribuição, arredondando-se para **Cr$1,00** (um cruzeiro) a fração porventura existente. |
| `art581_par2` | Art. 581, § 2º | … obtenção todas as demais atividades convirjam, **exclusivamente,** em regime de conexão funcional. | … obtenção todas as demais atividades convirjam, **exclusivamente** em regime de conexão funcional. |
| `art582_par1` | Art. 582, § 1º | … que alude o item I do **art.** 580, o equivalente: | … que alude o item I do **Art.** 580, o equivalente: |
| `art586_cpt` | Art. 586, caput | … no presente Capítulo, à Caixa Econômica **Federal,** ao Banco do Brasil S.A. ou … / … Econômica Federal, ao Banco do Brasil **S.A.** ou aos estabelecimentos bancários nacionais integrantes … / … aos estabelecimentos bancários nacionais integrantes do **Sistema** de Arrecadação dos Tributos Federa… | … no presente Capítulo, à Caixa Econômica **Federal** ao Banco do Brasil S. A. … / … Econômica Federal ao Banco do Brasil **S. A.** ou aos estabelecimentos bancários nacionais integrantes … / … aos estabelecimentos bancários nacionais integrantes do **sistema** de arrecadação dos tributos federais,… |
| `art590_par4` | Art. 590, § 4º | … destinados à 'Conta Especial Emprego e **Salário'.** | … destinados à 'Conta Especial Emprego e **Salário'** |
| `art592_cpt_inc1_ali9` | Art. 592, caput, I, i) | … a incentivar e aperfeiçoar a produção **nacional;** | … a incentivar e aperfeiçoar a produção **nacional.** |
| `art592_cpt_inc2_ali9` | Art. 592, caput, II, i) | **auxílio-funeral;** | **auxilio-funeral;** |
| `art592_cpt_inc4_ali13` | Art. 592, caput, IV, m) | finalidades desportivas e **sociais.** | finalidades desportivas e **sociais;** |
| `art592_par1` | Art. 592, § 1º | A **aplicação,** prevista neste artigo ficará a critério … | A **aplicação** prevista neste artigo ficará a critério … |
| `art600_par1_ali1` | Art. 600, § 1º, a) | ao **sindicato** respectivo; | ao **Sindicato** respectivo; |
| `art600_par1_ali2` | Art. 600, § 1º, b) | à **federação** respectiva, na ausência de sindicato; / à federação respectiva, na ausência de **sindicato;** | à **Federação** respectiva, na ausência de Sindicato; / à Federação respectiva, na ausência de **Sindicato;** |
| `art600_par1_ali3` | Art. 600, § 1º, c) | à **confederação** respectiva, inexistindo federação. / à confederação respectiva, inexistindo **federação.** | à **Confederação** respectiva, inexistindo Federação. / à Confederação respectiva, inexistindo **Federação.** |
| `art600_par2` | Art. 600, § 2º | Na falta de **sindicato** ou entidade de grau superior, o … / … precedente reverterá à conta "Emprego e **Salário."** | Na falta de **Sindicato** ou entidade de grau superior, o … / … precedente reverterá à conta "Emprego e **Salário.** |
| `art612_par1u` | Art. 612, Parágrafo único | O **quorum** de comparecimento e votação será de … | O **"quorum"** de comparecimento e votação será de … |
| `art613_cpt` | Art. 613, caput | … Convenções e os Acordos deverão conter **obrigatoriamente:** | … Convenções e os Acordos deverão conter **obrigatòriamente:** |
| `art613_cpt_inc1` | Art. 613, caput, I | **designação** dos Sindicatos convenentes ou dos Sindicatos … / … Sindicatos convenentes ou dos Sindicatos e **empresas** acordantes; | **Designação** dos Sindicatos convenentes ou dos Sindicatos … / … Sindicatos convenentes ou dos Sindicatos e **emprêsas** acordantes; |
| `art613_cpt_inc2` | Art. 613, caput, II | **prazo** de vigência; | **Prazo** de vigência; |
| `art613_cpt_inc3` | Art. 613, caput, III | **categorias** ou classes de trabalhadores abrangidas pelos … | **Categorias** ou classes de trabalhadores abrangidas pelos … |
| `art613_cpt_inc4` | Art. 613, caput, IV | **condições** ajustadas para reger as relações individuais … | **Condições** ajustadas para reger as relações individuais … |
| `art613_cpt_inc6` | Art. 613, caput, VI | **disposições sobre** o processo de sua prorrogação e … | **Disposições sôbre** o processo de sua prorrogação e … |
| `art613_cpt_inc7` | Art. 613, caput, VII | **direitos** e deveres dos empregados e empresas; / direitos e deveres dos empregados e **empresas;** | **Direitos** e deveres dos empregados e emprêsas; / Direitos e deveres dos empregados e **emprêsas;** |
| `art613_cpt_inc8` | Art. 613, caput, VIII | **penalidades** para os Sindicatos convenentes, os empregados … / … Sindicatos convenentes, os empregados e as **empresas** em caso de violação de seus … | **Penalidades** para os Sindicatos convenentes, os empregados … / … Sindicatos convenentes, os empregados e as **emprêsas** em caso de violação de seus … |
| `art613_par1u` | Art. 613, Parágrafo único | As **Convenções** e os Acordos serão celebrados por … / … forem os Sindicatos convenentes ou as **empresas** acordantes, além de uma destinada a … | As **convenções** e os Acordos serão celebrados por … / … forem os Sindicatos convenentes ou as **emprêsas** acordantes, além de uma destinada a … |
| `art614_cpt` | Art. 614, caput | Os Sindicatos convenentes ou as **empresas** acordantes promoverão, conjunta ou separadamente, dentro … / … dias da assinatura da Convenção ou **Acordo,** o depósito de uma via do … | Os Sindicatos convenentes ou as **emprêsas** acordantes promoverão, conjunta ou separadamente, dentro … / … dias da assinatura da Convenção ou **Acôrdo,** o depósito de uma via do … |
| `art614_par1` | Art. 614, § 1º | As Convenções e os **Acordos** entrarão em vigor 3 (três) dias … | As Convenções e os **Acôrdos** entrarão em vigor 3 (três) dias … |
| `art615_cpt` | Art. 615, caput | … total ou parcial de Convenção ou **Acordo** ficará subordinado, em qualquer caso, à … / … aprovação de Assembléia Geral dos Sindicatos **Convenentes** ou partes acordantes com observância do … / … Geral dos Sindicatos Convenentes ou partes **acordantes** com observância do disposto no art. … | … total ou parcial de Convenção ou **Acôrdo** ficará subordinado, em qualquer caso, à … / … aprovação de Assembléia Geral dos Sindicatos **convenentes** ou partes acordantes, com observância do … / … Geral dos Sindicatos convenentes ou partes **acordantes,** com observância do disposto no art. … |
| `art615_par1` | Art. 615, § 1º | … denúncia ou revogação de Convenção ou **Acordo** será depositado, para fins de registro … / … revogação de Convenção ou Acordo será **depositado,** para fins de registro e arquivamento, … / … em que o mesmo originariamente foi **depositado,** observado o disposto no art. 614. | … denúncia ou revogação de Convenção ou **Acôrdo** será depositado para fins de registro … / … revogação de Convenção ou Acôrdo será **depositado** para fins de registro e arquivamento, … / … em que o mesmo originariamente foi **depositado** observado o disposto no art. 614. |
| `art616_cpt` | Art. 616, caput | … categorias econômicas ou profissionais e as **empresas,** inclusive as que não tenham representação … | … categorias econômicas ou profissionais e as **emprêsas,** inclusive as que não tenham representação … |
| `art616_par1` | Art. 616, § 1º | … negociação coletiva, cabe aos Sindicatos ou **empresas** interessadas dar ciência do fato, conforme … / … do Ministério do Trabalho e Previdência **Social** para convocação compulsória dos Sindicatos ou … / … para convocação compulsória dos Sindicatos ou **empresas** recalcitrantes. | … negociação coletiva, cabe aos Sindicatos ou **emprêsas** interessadas dar ciência do fato, conforme … / … do Ministério do Trabalho e Previdência **Social,** para convocação compulsória dos Sindicatos ou … / … para convocação compulsória dos Sindicatos ou **emprêsas** recalcitrantes. |
| `art617_cpt` | Art. 617, caput | Os empregados de uma ou mais **empresas** que decidirem celebrar Acordo Coletivo de … / … ou mais empresas que decidirem celebrar **Acordo** Coletivo de Trabalho com as respectivas … / … Coletivo de Trabalho com as respectivas **empresas** darão ciência de sua resolução, por … | Os empregados de uma ou mais **emprêsas** que decidirem celebrar Acôrdo Coletivo de … / … ou mais emprêsas que decidirem celebrar **Acôrdo** Coletivo de Trabalho com as respectivas … / … Coletivo de Trabalho com as respectivas **emprêsas** darão ciência de sua resolução, por … |
| `art617_par1` | Art. 617, § 1º | … assuma a direção dos entendimentos. Esgotado **esse** prazo, poderão os interessados prosseguir diretamente … | … assuma a direção dos entendimentos. Esgotado **êsse** prazo, poderão os interessados prosseguir diretamente … |
| `art617_par2` | Art. 617, § 2º | Para o fim de deliberar **sobre** o Acordo, a entidade sindical convocará … / … o fim de deliberar sobre o **Acordo,** a entidade sindical convocará Assembléia Geral … / … o Acordo, a entidade sindical convocará **Assembléia Geral** dos diretamente interessados, sindicalizados ou não, … | Para o fim de deliberar **sôbre** o Acôrdo, a entidade sindical convocará … / … o fim de deliberar sôbre o **Acôrdo,** a entidade sindical convocará assembléia geral … / … o Acôrdo, a entidade sindical convocará **assembléia geral** dos diretamente interessados, sindicalizados ou não, … |
| `art619_cpt` | Art. 619, caput | … que contrarie normas de Convenção ou **Acordo** Coletivo de Trabalho poderá prevalecer na … | … que contrarie normas de Convenção ou **Acôrdo** Coletivo de Trabalho poderá prevalecer na … |
| `art622_cpt` | Art. 622, caput | Os empregados e as **empresas** que celebrarem contratos individuais de trabalho, … / … tiver sido ajustado em Convenção ou **Acordo** que lhes for aplicável, serão passíveis … / … em Convenção ou Acordo que lhes **for** aplicável, serão passíveis da multa neles … | Os empregados e as **emprêsas** que celebrarem contratos individuais de trabalho, … / … tiver sido ajustado em Convenção ou **Acôrdo** que lhes fôr aplicável, serão passíveis … / … em Convenção ou Acôrdo que lhes **fôr** aplicável, serão passíveis da multa nêles … |
| `art622_par1u` | Art. 622, Parágrafo único | … da metade daquela que, nas mesmas **condições,** seja estipulada para a empresa. / … mesmas condições, seja estipulada para a **empresa.** | … da metade daquela que, nas mesmas **condições** seja estipulada para a emprêsa. / … mesmas condições seja estipulada para a **emprêsa.** |
| `art623_cpt` | Art. 623, caput | … pleno direito disposição de Convenção ou **Acordo** que, direta ou indiretamente, contrarie proibição … / … norma disciplinadora da política econômico-financeira do **Governo** ou concernente à política salarial vigente, … | … pleno direito disposição de Convenção ou **Acôrdo** que, direta ou indiretamente, contrarie proibição … / … norma disciplinadora da política econômico-financeira do **Govêrno** ou concernente à política salarial vigente, … |
| `art623_par1u` | Art. 623, Parágrafo único | Na hipótese **deste** artigo, a nulidade será declarada, de … / … pelo Ministro do Trabalho e Previdência **Social** ou pela Justiça do Trabalho, em … / … Previdência Social ou pela Justiça do **Trabalho,** em processo submetido ao seu julgamento. | Na hipótese **dêste** artigo, a nulidade será declarada, de … / … pelo Ministro do Trabalho e Previdência **Social,** ou pela Justiça do Trabalho em … / … Previdência Social, ou pela Justiça do **Trabalho** em processo submetido ao seu julgamento. |
| `art625_cpt` | Art. 625, caput | … da aplicação de Convenção ou de **Acordo** celebrado nos termos deste Título serão … / … Convenção ou de Acordo celebrado nos **termos deste** Título serão dirimidas pela Justiça do … | … da aplicação de Convenção ou de **Acôrdo** celebrado nos têrmos dêste Título serão … / … Convenção ou de Acôrdo celebrado nos **têrmos dêste** Título serão dirimidas pela Justiça do … |
| `art625-2_cpt_inc2` | Art. 625-B, caput, II | … tantos suplentes quantos forem os representantes **titulares;** | … tantos suplentes quantos forem os representantes **títulares;** |
| `art625-2_par2` | Art. 625-B, § 2º | … empregados desenvolverá seu trabalho normal na **empresa,** afastando-se de suas atividades apenas quando … | … empregados desenvolverá seu trabalho normal na **empresa** afastando-se de suas atividades apenas quando … |
| `art625-4_par2` | Art. 625-D, § 2º | … firmada pelos membros da Comissão, que **deverá** ser juntada à eventual reclamação trabalhista. | … firmada pelos membros da Comissão, que **devera** ser juntada à eventual reclamação trabalhista. |
| `art626_cpt` | Art. 626, caput | … autoridades competentes do Ministério do Trabalho, **Indústria** e Comércio, ou àquelas que exerçam … / … do Ministério do Trabalho, Indústria e **Comércio,** ou àquelas que exerçam funções delegadas, … | … autoridades competentes do Ministério do Trabalho, **Industria** e Comercio, ou àquelas que exerçam … / … do Ministério do Trabalho, Industria e **Comercio,** ou àquelas que exerçam funções delegadas, … |
| `art626_par1u` | Art. 626, Parágrafo único | … Social e das entidades paraestatais em **geral,** dependentes do Ministério do Trabalho, Indústria … / … geral, dependentes do Ministério do Trabalho, **Indústria** e Comércio, serão competentes para a … / … do Ministério do Trabalho, Indústria e **Comércio,** serão competentes para a fiscalizaçã… | … Social e das entidades paraestatais em **geral** dependentes do Ministério do Trabalho, Industria … / … geral dependentes do Ministério do Trabalho, **Industria** e Comercio serão competentes para a … / … do Ministério do Trabalho, Industria e **Comercio** serão competentes para a fiscalização a … |
| `art628_par1` | Art. 628, § 1º | Ficam as **empresas** obrigadas a possuir o livro intitulado … / … livro intitulado "Inspeção do Trabalho," cujo **modelo** será aprovado por portaria ministerial. / … cujo modelo será aprovado por portaria **ministerial.** | Ficam as **emprêsas** obrigadas a possuir o livro intitulado … / … livro intitulado "Inspeção do Trabalho," cujo **modêlo** será aprovado por portaria Ministerial. / … cujo modêlo será aprovado por portaria **Ministerial.** |
| `art628_par4` | Art. 628, § 4º | A lavratura de autos contra **empresas** fictícias e de endereços inexistentes, assim … / … grave, punível na forma do § **3º.** | A lavratura de autos contra **emprêsas** fictícias e de endereços inexistentes, assim … / … grave, punível na forma do § **3º.)** |
| `art629_cpt` | Art. 629, caput | … infração será lavrado em duplicata, nos **termos** dos modelos e instruções expedidos, sendo … | … infração será lavrado em duplicata, nos **têrmos** dos modelos e instruções expedidos, sendo … |
| `art629_par2` | Art. 629, § 2º | … o auto de infração, não poderá **ele** ser inutilizado, nem sustado o curso … / … autoridade competente, mesmo se incidir em **erro.** | … o auto de infração, não poderá **êle** ser inutilizado, nem sustado o curso … / … autoridade competente, mesmo se incidir em **êrro.** |
| `art629_par4` | Art. 629, § 4º | … fiscalizador, de modo a assegurar o **controle** do seu processamento. | … fiscalizador, de modo a assegurar o **contrôle** do seu processamento. |
| `art630_cpt` | Art. 630, caput | … a carteira de identidade fiscal, devidamente **autenticada** fornecida pela autoridade competente. | … a carteira de identidade fiscal, devidamente **autenticada,** fornecida pela autoridade competente. |
| `art630_par5` | Art. 630, § 5º | … inspeção gozará de passe livre nas **empresas** de transportes, públicas ou privadas, mediante … | … inspeção gozará de passe livre nas **emprêsas** de transportes, públicas ou privadas, mediante … |
| `art631_cpt` | Art. 631, caput | … autoridade competente do Ministério do Trabalho, **Indústria** e Comércio as infrações que verificar. / … do Ministério do Trabalho, Indústria e **Comércio** as infrações que verificar. | … autoridade competente do Ministério do Trabalho, **Industria** e Comercio as infrações que verificar. / … do Ministério do Trabalho, Industria e **Comercio** as infrações que verificar. |
| `art636_cpt` | Art. 636, caput | … multa, a qual, depois de os **informar,** encaminhá-los-á à autoridade de instância superior. | … multa, a qual, depois de os **informar** encaminhá-los-á à autoridade de instância superior. |
| `art636_par3` | Art. 636, § 3º | A notificação de que trata **este** artigo fixará igualmente o prazo de … | A notificação de que trata **êste** artigo fixará igualmente o prazo de … |
| `art636_par6` | Art. 636, § 6º | … dentro do prazo de 10 (dez) **dias,** contados do recebimento da notificação ou … | … dentro do prazo de 10 (dez) **dias** contados do recebimento da notificação ou … |
| `art636_par7` | Art. 636, § 7º | … data do seu recebimento, ou a **folha** do órgão oficial que publicou o … | … data do seu recebimento, ou a **fôlha** do órgão oficial que publicou o … |
| `art637_cpt` | Art. 637, caput | De **todas** as decisões que proferirem em processos … / … ao trabalho e que impliquem arquivamento **destes,** observado o disposto no parágrafo único … | De **tôdas** as decisões que proferirem em processos … / … ao trabalho e que impliquem arquivamento **dêstes,** observado o disposto no parágrafo único … |
| `art638_cpt` | Art. 638, caput | Ao Ministro do Trabalho, **Indústria** e Comércio é facultado avocar ao … / Ao Ministro do Trabalho, Indústria e **Comércio** é facultado avocar ao seu exame … | Ao Ministro do Trabalho, **Industria** e Comercio é facultado avocar ao … / Ao Ministro do Trabalho, Industria e **Comercio** é facultado avocar ao seu exame … |
| `art641_cpt` | Art. 641, caput | … que a determinou, sendo extraída cópia **autêntica** dessa inscrição e enviada às autoridades … | … que a determinou, sendo extraída cópia **autentica** dessa inscrição e enviada às autoridades … |
| `art642_cpt` | Art. 642, caput | … pela Procuradoria da Justiça do Trabalho, **e,** nas demais localidades, pelo Ministério Público … | … pela Procuradoria da Justiça do Trabalho, **e** nas demais localidades, pelo Ministério Público … |
| `art643_cpt` | Art. 643, caput | … oriundos das relações entre empregados e **empregadores,** bem como de trabalhadores avulsos e … | … oriundos das relações entre empregados e **empregadores** bem como de trabalhadores avulsos e … |
| `art643_par1` | Art. 643, § 1º | As questões concernentes à **previdência social** serão decididas pelos órgãos e autoridades … | As questões concernentes à **Previdência Social** serão decididas pelos órgãos e autoridades … |
| `art646_cpt` | Art. 646, caput | Os **órgãos** da Justiça do Trabalho funcionarão perfeitamente … / … mútua colaboração, sob a orientação do **Presidente** do Tribunal Superior do Trabalho. | Os **orgãos** da Justiça do Trabalho funcionarão perfeitamente … / … mútua colaboração, sob a orientação do **presidente** do Tribunal Superior do Trabalho. |
| `art647_cpt_ali1` | Art. 647, caput, a) | … juiz do trabalho, que será seu **presidente;** | … juiz do trabalho, que será seu **Presidente;** |
| `art647_cpt_ali2` | Art. 647, caput, b) | dois vogais, sendo **um,** representante dos empregadores, e outro, dos … / dois vogais, sendo um, representante dos **empregadores,** e outro, dos empregados. / … sendo um, representante dos empregadores, e **outro,** dos empregados. | dois vogais, sendo **um** representante dos empregadores e outro dos … / dois vogais, sendo um representante dos **empregadores** e outro dos empregados. / … sendo um representante dos empregadores e **outro** dos empregados. |
| `art649_cpt` | Art. 649, caput | … sendo, porém, indispensável a presença do **Presidente,** cujo voto prevalecerá em caso de … | … sendo, porém, indispensável a presença do **presidente,** cujo voto prevalecerá em caso de … |
| `art649_par2` | Art. 649, § 2º | … liquidação das decisões funciona apenas o **Presidente.** | … liquidação das decisões funciona apenas o **presidente.** |
| `art650_par1u` | Art. 650, Parágrafo único | … locais de Organização Judiciária não influirão **sobre** a competência de Juntas de Conciliação … / … Juntas de Conciliação e Julgamento já **criadas,** até que lei federal assim determine. | … locais de Organização Judiciária não influirão **sôbre** a competência de Juntas de Conciliação … / … Juntas de Conciliação e Julgamento já **criadas** até que lei federal assim determine. |
| `art654_cpt` | Art. 654, caput | … trabalho far-se-á para o cargo de **Juiz** do Trabalho Substituto. As nomeações subsequentes … / … para o cargo de Juiz do **Trabalho Substituto.** As nomeações subsequentes por promoção, alternadamente, … / … Trabalho Substituto. As nomeações subsequentes por **promoção,** alternadamente, por an… | … trabalho far-se-á para o cargo de **juiz** do trabalho substituto. As nomeações subsequentes … / … para o cargo de juiz do **trabalho substituto.** As nomeações subsequentes por promoção alternadamente, … / … trabalho substituto. As nomeações subsequentes por **promoção** alternadamente, por anti… |
| `art654_par1` | Art. 654, § 1º | … de juiz do trabalho presidente de **Junta** sem direito a acesso, nomeados pelo … / … presidente de Junta sem direito a **acesso,** nomeados pelo Presidente da República, dentre … | … de juiz do trabalho presidente de **Junta,** sem direito a acesso nomeados pelo … / … presidente de Junta, sem direito a **acesso** nomeados pelo Presidente da República, dentre … |
| `art654_par5_ali1` | Art. 654, § 5º, a) | … a quem caberá expedir o respectivo **ato;** | … a quem caberá expedir o respectivo **ato.** |
| `art654_par6` | Art. 654, § 6º | … juízes do trabalho, presidentes de Junta, **juízes** substitutos e suplentes de juiz tomarão … / … de juiz tomarão posse perante o **Presidente** do Tribunal da respectiva Região. Nos … / … Tribunal da respectiva Região. Nos Estados **que** não forem sede de Tribunal Regional … | … juízes do trabalho, presidentes de Junta, **juizes** substitutos e suplentes de juiz tomarão … / … de juiz tomarão posse perante o **presidente** do Tribunal da respectiva Região. Nos … / … Tribunal da respectiva Região. Nos Estados **que,** não forem sede de Tribunal Regional … |
| `art655_par1` | Art. 655, § 1º | … de Apelação, que remeterá o respectivo **termo** ao presidente do Tribunal Regional da … / … ao presidente do Tribunal Regional da **jurisdição** do empossado. | … de Apelação, que remeterá o respectivo **têrmo** ao presidente do Tribunal Regional da … / … ao presidente do Tribunal Regional da **Jurisdição** do empossado. |
| `art656_par3` | Art. 656, § 3º | … quando designados ou estiverem substituindo os **Juízes-Presidentes** de Juntas, perceberão os vencimentos destes. | … quando designados ou estiverem substituindo os **Juízes Presidentes** de Juntas, perceberão os vencimentos destes. |
| `art658_cpt_ali3` | Art. 658, caput, c) | … não podendo ausentar-se sem licença do **Presidente** do Tribunal Regional. / … sem licença do Presidente do Tribunal **Regional.** | … não podendo ausentar-se sem licença do **presidente** do Tribunal Regional; / … sem licença do presidente do Tribunal **Regional;** |
| `art659_cpt_inc3` | Art. 659, caput, III | … vogais nomeados para a Junta, ao **secretário** e aos demais funcionários da Secretaria; | … vogais nomeados para a Junta, ao **Secretário** e aos demais funcionários da Secretaria; |
| `art661_par1u` | Art. 661, Parágrafo único | … se refere a alínea "f" deste **artigo,** é feita mediante declaração do respectivo … / … é feita mediante declaração do respectivo **sindicato.** | … se refere a alínea "f" deste **artigo** é feita mediante declaração do respectivo … / … é feita mediante declaração do respectivo **Sindicato.** |
| `art662_par5` | Art. 662, § 5º | … Tribunal julgar procedente a contestação, o **presidente** providenciará a designação de novo vogal … | … Tribunal julgar procedente a contestação, o **Presidente** providenciará a designação de novo vogal … |
| `art662_par6` | Art. 662, § 6º | Em falta de **indicação,** pelos sindicatos, de nomes para representantes … / Em falta de indicação, pelos **sindicatos,** de nomes para representantes das respectivas … / … ou nas localidades onde não existirem **sindicatos,** serão esses representantes livremente designados pelo … | Em falta de **indicação** pelos Sindicatos, de nomes para representantes … / Em falta de indicação pelos **Sindicatos,** de nomes para representantes das respectivas … / … ou nas localidades onde não existirem **Sindicatos,** serão esses representantes livremente designados pelo … |
| `art670_par4` | Art. 670, § 4º | … juízes classistas referidos neste artigo representarão, **paritariamente,** empregadores e empregados. | … juízes classistas referidos neste artigo representarão, **paritàriamente,** empregadores e empregados. |
| `art670_par6` | Art. 670, § 6º | … Regionais, no respectivo regimento interno, disporão **sobre** a substituição de seus juízes, observados, … | … Regionais, no respectivo regimento interno, disporão **sôbre** a substituição de seus juízes, observados, … |
| `art672_par3` | Art. 672, § 3º | … lei ou ato do poder público, **somente** terá voto de desempate. Nas sessões … | … lei ou ato do poder público, **sòmente** terá voto de desempate. Nas sessões … |
| `art676_cpt` | Art. 676, caput | … jurisdição e a categoria dos Tribunais **Regionais** estabelecidos nos artigos anteriores, somente podem … | … jurisdição e a categoria dos Tribunais **Regionais,** estabelecidos nos artigos anteriores, somente podem … |
| `art678_cpt_inc1_ali1` | Art. 678, caput, I, a) | processar, conciliar e julgar **originariamente** os dissídios coletivos; | processar, conciliar e julgar **originàriamente** os dissídios coletivos; |
| `art678_cpt_inc1_ali2` | Art. 678, caput, I, b) | processar e julgar **originariamente:** | processar e julgar **originàriamente:** |
| `art678_cpt_inc1_ali3_ite3` | Art. 678, caput, I, c), 3) | … de Conciliação e Julgamento, ou entre **aqueles** e estas; | … de Conciliação e Julgamento, ou entre **aquêles** e estas; |
| `art678_cpt_inc2_ali1` | Art. 678, caput, II, a) | … ordinários previstos no art. 895, alínea **"a;"** | … ordinários previstos no art. 895, alínea **a;** |
| `art678_cpt_inc2_ali2` | Art. 678, caput, II, b) | … agravos de petição e de instrumento, **estes** de decisões denegatórias de recursos de … | … agravos de petição e de instrumento, **êstes** de decisões denegatórias de recursos de … |
| `art678_par1u` | Art. 678, Parágrafo único | … no caso do item I, alínea **"c,"** inciso 1, deste artigo. / … item I, alínea "c," inciso 1, **deste** artigo. | … no caso do item I, alínea **"c",** inciso 1, dêste artigo. / … item I, alínea "c", inciso 1, **dêste** artigo. |
| `art679_cpt` | Art. 679, caput | … trata o inciso I da alínea **"c"** do Item I, como os conflitos … | … trata o inciso I da alínea **c** do Item I, como os conflitos … |
| `art680_cpt_ali7` | Art. 680, caput, g) | exercer, em geral, no **interesse** da Justiça do Trabalho, as demais … | exercer, em geral, no **interêsse** da Justiça do Trabalho, as demais … |
| `art682_cpt_inc14` | Art. 682, caput, XIV | assinar as **folhas** de pagamento dos vogais e servidores … | assinar as **fôlhas** de pagamento dos vogais e servidores … |
| `art683_cpt` | Art. 683, caput | … dos Tribunais Regionais, e como auxiliares **destes,** sempre que necessário, funcionarão seus substitutos. | … dos Tribunais Regionais, e como auxiliares **dêstes,** sempre que necessário, funcionarão seus substitutos. |
| `art683_par1` | Art. 683, § 1º | … ao presidente do Tribunal Superior do **Trabalho.** | … ao presidente do Tribunal Superior do **Trabalho** |
| `art683_par2` | Art. 683, § 2º | … presidente do Tribunal ou comunicação do **Secretário deste,** o presidente substituto assumirá imediatamente o … | … presidente do Tribunal ou comunicação do **secretário dêste,** o presidente substituto assumirá imediatamente o … |
| `art684_cpt` | Art. 684, caput | Os **juízes** representantes classistas dos Tribunais Regionais são … | Os **Juízes** representantes classistas dos Tribunais Regionais são … |
| `art684_par1u` | Art. 684, Parágrafo único | Aos **juízes** representantes classistas dos empregados e dos … | Aos **Juízes** representantes classistas dos empregados e dos … |
| `art685_par2` | Art. 685, § 2º | … constantes das listas ao Presidente da **República** por intermédio do Ministro da Justiça … | … constantes das listas ao Presidente da **República,** por intermédio do Ministro da Justiça … |
| `art690_par1u` | Art. 690, Parágrafo único | … de sua composição ou dividido em **turmas,** com observância da paridade de representação … | … de sua composição ou dividido em **Turmas,** com observância da paridade de representação … |
| `art693_cpt_ali2` | Art. 693, caput, b) | seis classistas, com mandato de três **anos** em representação paritária dos empregadores e … / … representação paritária dos empregadores e dos **empregados** nomeados pelo Presidente da República de … / … disposto nos §§ 2º e 3º **deste** artigo. | seis classistas, com mandato de três **anos,** em representação paritária dos empregadores e … / … representação paritária dos empregadores e dos **empregados,** nomeados pelo Presidente da República de … / … disposto nos §§ 2º e 3º **dêste** artigo. |
| `art693_par1` | Art. 693, § 1º | Dentre os **juízes togados** do Tribunal Superior do Trabalho, alheios … / … aos interesses profissionais, serão eleitos o **presidente** o vice-presidente e o corregedor, além … / … profissionais, serão eleitos o presidente o **vice-presidente** e o corregedor, além dos presidentes … | Dentre os **Juízes Togados** do Tribunal Superior do Trabalho, alheios … / … aos interesses profissionais, serão eleitos o **Presidente,** o Vice-Presidente e o corregedor, além … / … profissionais, serão eleitos o Presidente, o **Vice-Presidente** e o corregedor, além dos presidentes … |
| `art693_par2` | Art. 693, § 2º | … Negócios Interiores dentro do prazo que **for** fixado no edital. | … Negócios Interiores dentro do prazo que **fôr** fixado no edital. |
| `art696_par1` | Art. 696, § 1º | Ocorrendo a hipótese prevista neste **artigo,** o Presidente do Tribunal comunicará imediatamente … / … a hipótese prevista neste artigo, o **Presidente** do Tribunal comunicará imediatamente o fato … | Ocorrendo a hipótese prevista neste **artigo** o presidente do Tribunal comunicará imediatamente … / … a hipótese prevista neste artigo o **presidente** do Tribunal comunicará imediatamente o fato … |
| `art696_par2` | Art. 696, § 2º | … das listas de que trata o **§** 2º do art. 693. | … das listas de que trata o ‸ 2º do art. 693. |
| `art699_cpt` | Art. 699, caput | … poderá deliberar, na plenitude de sua **composição,** senão com a presença de pelo … / … senão com a presença de pelo **menos,** nove de seus juízes, além do … | … poderá deliberar, na plenitude de sua **composição** senão com a presença de pelo … / … senão com a presença de pelo **menos** nove de seus juízes, além do … |
| `art700_cpt` | Art. 700, caput | O Tribunal **reunir-se-á,** em dias previamente fixados pelo presidente, … / O Tribunal reunir-se-á, em dias **previamente** fixados pelo presidente, o qual poderá, … / … presidente, o qual poderá, sempre que **for** necessário, convocar sessões extraordinárias. | O Tribunal **reunir-se-á** em dias prèviamente fixados pelo presidente, … / O Tribunal reunir-se-á em dias **prèviamente** fixados pelo presidente, o qual poderá, … / … presidente, o qual poderá, sempre que **fôr** necessário, convocar sessões extraordinárias. |
| `art701_par2` | Art. 701, § 2º | … secretos, desde que, por motivo de **interesse** público, assim resolva a maioria de … | … secretos, desde que, por motivo de **interêsse** público, assim resolva a maioria de … |
| `art702_cpt_inc2_ali4` | Art. 702, caput, II, d) | … presidentes de turmas, em matéria de **embargos,** na forma estabelecida no regimento interno; | … presidentes de turmas, em matéria de **embargos** na forma estabelecida no regimento interno; |
| `art702_cpt_inc2_ali5` | Art. 702, caput, II, e) | … embargos de declaração opostos aos seus **acórdãos.** | … embargos de declaração opostos aos seus **acordãos.** |
| `art702_par1` | Art. 702, § 1º | … que trata o inciso II, alínea **"c"** deste artigo, terá força de prejulgado, … | … que trata o inciso II, alínea **"c,"** deste artigo, terá força de prejulgado, … |
| `art702_par2_ali1` | Art. 702, § 2º, a) | … suscitarem entre juízes de direito ou **Juntas** de Conciliação e Julgamento de regiões … / … juízes de direito ou Juntas de **Conciliação** e Julgamento de regiões diferentes; / … direito ou Juntas de Conciliação e **Julgamento** de regiões diferentes; | … suscitarem entre juízes de direito ou **juntas** de conciliação e julgamento de regiões … / … juízes de direito ou juntas de **conciliação** e julgamento de regiões diferentes; / … direito ou juntas de conciliação e **julgamento** de regiões diferentes; |
| `art702_par2_ali3` | Art. 702, § 2º, c) | … interposição de recursos ordinários ou de **revista.** | … interposição de recursos ordinários ou de **revista;** |
| `art702_par2_ali4` | Art. 702, § 2º, d) | … embargos de declaração opostos aos seus **acórdãos;** | … embargos de declaração opostos aos seus **acordaos;** |
| `art702_par2_ali5` | Art. 702, § 2º, e) | … e arguições de falsidade, suspeição e **outras,** nos casos pendentes de sua decisão. | … e arguições de falsidade, suspeição e **outras** nos casos pendentes de sua decisão. |
| `art707_cpt_ali7` | Art. 707, caput, g) | … da Justiça do Trabalho, fazendo remoções **ex offício** de servidores entre os Tribunais Regionais, … | … da Justiça do Trabalho, fazendo remoções **ex-officio** de servidores entre os Tribunais Regionais, … |
| `art707_cpt_ali10` | Art. 707, caput, j) | … ano, o relatório das atividades do **Tribunal** e dos demais órgãos da Justiça … | … ano, o relatório das atividades do **tribunal** e dos demais órgãos da Justiça … |
| `art707_par1u` | Art. 707, Parágrafo único | O Presidente terá um **Secretário,** por ele designado dentre os funcionários … / O Presidente terá um Secretário, por **ele** designado dentre os funcionários lotados no … | O Presidente terá um **secretário,** por êle designado dentre os funcionários … / O Presidente terá um secretário, por **êle** designado dentre os funcionários lotados no … |
| `art708_par1u` | Art. 708, Parágrafo único | … Vice-Presidente, será o Tribunal presidido pelo **juiz** togado mais antigo, ou pelo mais … | … Vice-Presidente, será o Tribunal presidido pelo **Juiz** togado mais antigo, ou pelo mais … |
| `art712_cpt_ali3` | Art. 712, caput, c) | … os papéis que devam ser por **ele** despachados e assinados; | … os papéis que devam ser por **êle** despachados e assinados; |
| `art712_cpt_ali5` | Art. 712, caput, e) | tomar por **termo** as reclamações verbais nos casos de … / tomar por termo as reclamações **verbais** nos casos de dissídios individuais; | tomar por **têrmo** as reclamações verbais, nos casos de … / tomar por têrmo as reclamações **verbais,** nos casos de dissídios individuais; |
| `art712_cpt_ali8` | Art. 712, caput, h) | subscrever as certidões e os **termos** processuais; | subscrever as certidões e os **têrmos** processuais; |
| `art715_cpt` | Art. 715, caput | … são designados pelo Presidente do Tribunal **Regional,** dentre os funcionários das Juntas e … | … são designados pelo Presidente do Tribunal **Regional** dentre os funcionários das Juntas e … |
| `art718_cpt` | Art. 718, caput | … designado para exercer a função de **Secretário,** com a gratificação de função fixada … | … designado para exercer a função de **secretário,** com a gratificação de função fixada … |
| `art721_par4` | Art. 721, § 4º | … dos atos de execução das decisões **desses** Tribunais. | … dos atos de execução das decisões **dêsses** Tribunais. |
| `art722_cpt_ali3` | Art. 722, caput, c) | suspensão, pelo prazo de **(2) dois** a (5) cinco anos, do direito … / … pelo prazo de (2) dois a **(5) cinco** anos, do direito de serem eleitos … | suspensão, pelo prazo de **2 (dois)** a 5 (cinco) anos, do direito … / … pelo prazo de 2 (dois) a **5 (cinco)** anos, do direito de serem eleitos … |
| `art722_par1` | Art. 722, § 1º | … penas previstas nas alíneas "b" e **"c,"** incidirão sobre os administradores responsáveis. | … penas previstas nas alíneas "b" e **"c"** incidirão sobre os administradores responsáveis. |
| `art722_par2` | Art. 722, § 2º | … caso, se o concessionário for pessoa **jurídica,** o Presidente do Tribunal que houver … / … desta e da aplicação das penalidades **cabíveis** ordenar o afastamento dos administradores responsáveis, … | … caso, se o concessionário for pessoa **jurídica** o Presidente do Tribunal que houver … / … desta e da aplicação das penalidades **cabíveis,** ordenar o afastamento dos administradores responsáveis, … |
| `art722_par3` | Art. 722, § 3º | … das sanções cominadas neste artigo, os **empregadores,** ficarão obrigados a pagar os salários … | … das sanções cominadas neste artigo, os **empregadores** ficarão obrigados a pagar os salários … |
| `art728_cpt` | Art. 728, caput | Aos presidentes, membros, juízes, **vogais** e funcionários auxiliares da Justiça do … | Aos presidentes, membros, juízes, **vogais,** e funcionários auxiliares da Justiça do … |
| `art729_par1` | Art. 729, § 1º | … cruzeiros) a Cr$ 5.000,00 (cinco mil **cruzeiros).** | … cruzeiros) a Cr$ 5.000,00 (cinco mil **cruzeiros)** |
| `art734_par1u` | Art. 734, Parágrafo único | O **Ministro** do Trabalho, Indústria e Comércio, poderá … / O Ministro do Trabalho, **Indústria** e Comércio, poderá avocar ao seu … / O Ministro do Trabalho, Indústria e **Comércio,** poderá avocar ao seu conhecimento os … | O **ministro** do Trabalho, Industria e Comercio, poderá … / O ministro do Trabalho, **Industria** e Comercio, poderá avocar ao seu … / O ministro do Trabalho, Industria e **Comercio,** poderá avocar ao seu conhecimento os … |
| `art737_cpt` | Art. 737, caput | … o Ministério do Trabalho, Indústria e **Comércio** ambas diretamente subordinadas ao Ministro de … | … o Ministério do Trabalho, Indústria e **Comércio,** ambas diretamente subordinadas ao Ministro de … |
| `art738_cpt` | Art. 738, caput | Os procuradores, **além** dos vencimentos fixados na tabela constante … / … vencimentos fixados na tabela constante do **Decreto-Lei** nº 2.874, de 16 de dezembro … | Os procuradores, **alem** dos vencimentos fixados na tabela constante … / … vencimentos fixados na tabela constante do **decreto-lei** nº 2.874, de 16 de dezembro … |
| `art743_par2` | Art. 743, § 2º | … impedimentos pelo procurador adjunto, quando houver, **e** havendo mais de um, pelo que … | … impedimentos pelo procurador adjunto, quando houver, **e,** havendo mais de um, pelo que … |
| `art746_cpt_ali2` | Art. 746, caput, b) | … sessões do mesmo Tribunal, opinando verbalmente **sobre** a matéria em debate e solicitando … / … do processo em julgamento sempre que **for** suscitada questão nova, não examinada no … | … sessões do mesmo Tribunal, opinando verbalmente **sôbre** a matéria em debate e solicitando … / … do processo em julgamento sempre que **fôr** suscitada questão nova, não examinada no … |
| `art746_cpt_ali3` | Art. 746, caput, c) | … sessões do Tribunal, quando essa medida **for** necessária para que se ultime o … | … sessões do Tribunal, quando essa medida **fôr** necessária para que se ultime o … |
| `art746_cpt_ali4` | Art. 746, caput, d) | exarar, por intermédio do **Procurador Geral,** o seu "ciente" nos acórdãos do … | exarar, por intermédio do **procurador-geral,** o seu "ciente" nos acórdãos do … |
| `art746_cpt_ali9` | Art. 746, caput, i) | … as informações que lhe forem solicitadas **sobre** os dissídios submetidos à apreciação do … / … cópia autenticada das decisões que por **eles** devam ser atendidas ou cumpridas; | … as informações que lhe forem solicitadas **sôbre** os dissídios submetidos à apreciação do … / … cópia autenticada das decisões que por **êles** devam ser atendidas ou cumpridas; |
| `art746_cpt_ali10` | Art. 746, caput, j) | requisitar de quaisquer **autoridades,** inquéritos, exames periciais, diligências, certidões e … | requisitar de quaisquer **autoridades** inquéritos, exames periciais, diligências, certidões e … |
| `art748_cpt` | Art. 748, caput | … da Justiça do Trabalho, incumbe ao **Procurador-Geral:** | … da Justiça do Trabalho, incumbe ao **Procurador Geral:** |
| `art748_cpt_ali3` | Art. 748, caput, c) | exarar o seu **"ciente"** nos acórdãos do Tribunal; | exarar o seu **ciente** nos acórdãos do Tribunal; |
| `art748_cpt_ali5` | Art. 748, caput, e) | … e Comércio, relatório dos trabalhos da **Procuradoria-Geral** no ano anterior, com as observações … | … e Comércio, relatório dos trabalhos da **Procuradoria Geral** no ano anterior, com as observações … |
| `art749_cpt` | Art. 749, caput | Incumbe aos procuradores com exercício na **Procuradoria-Geral:** | Incumbe aos procuradores com exercício na **Procuradoria Geral:** |
| `art749_cpt_ali1` | Art. 749, caput, a) | funcionar, por designação do **procurador-geral,** nas sessões do Tribunal Superior do … | funcionar, por designação do **procurador geral,** nas sessões do Tribunal Superior do … |
| `art749_cpt_ali2` | Art. 749, caput, b) | … encargos que lhes forem atribuídos pelo **Procurador-Geral.** | … encargos que lhes forem atribuídos pelo **Procurador Geral.** |
| `art749_par1u` | Art. 749, Parágrafo único | … processos em que oficiarem, requerer ao **procurador-geral** as diligências e investigações necessárias. | … processos em que oficiarem, requerer ao **procurador geral** as diligências e investigações necessárias. |
| `art750_cpt_ali3` | Art. 750, caput, c) | apresentar, semestralmente, ao procurador **geral** um relatório das atividades da respectiva … / … Procuradoria, bem como dados e informações **sobre** a administração da Justiça do Trabalho … | apresentar, semestralmente, ao procurador **geral,** um relatório das atividades da respectiva … / … Procuradoria, bem como dados e informações **sôbre** a administração da Justiça do Trabalho … |
| `art750_cpt_ali4` | Art. 750, caput, d) | … das medidas e providências ordenadas pelo **procurador-geral;** | … das medidas e providências ordenadas pelo **procurador geral;** |
| `art750_cpt_ali5` | Art. 750, caput, e) | prestar ao **procurador-geral** as informações necessárias sobre os feitos … / prestar ao procurador-geral as informações necessárias **sobre** os feitos em andamento e consultá-lo … | prestar ao **procurador geral** as informações necessárias sôbre os feitos … / … ao procurador geral as informações necessárias **sôbre** os feitos em andamento e consultá-lo … |
| `art750_cpt_ali7` | Art. 750, caput, g) | exarar o seu **"ciente"** nos acórdãos do Tribunal; | exarar o seu **ciente** nos acórdãos do Tribunal; |
| `art750_cpt_ali8` | Art. 750, caput, h) | … nas faltas e impedimentos e o **Secretário** da Procuradoria. | … nas faltas e impedimentos e o **secretário** da Procuradoria. |
| `art752_cpt` | Art. 752, caput | A Secretaria da **Procuradoria-Geral** funcionará sob a direção de um … / … direção de um chefe designado pelo **procurador-geral** e terá o pessoal designado pelo … / … pelo Ministro do Trabalho, Indústria e **Comércio.** | A Secretaria da **Procuradoria Geral** funcionará sob a direção de um … / … direção de um chefe designado pelo **Procurador Geral** e terá o pessoal designado pelo … / … pelo Ministro do Trabalho, Indústria e **Comércio..** |
| `art753_cpt` | Art. 753, caput | Compete à **Secretaria:** | Compete à **secretaria:** |
| `art755_cpt` | Art. 755, caput | … de Previdência Social compõe-se de um **procurador-geral** e de procuradores. | … de Previdência Social compõe-se de um **procurador geral** e de procuradores. |
| `art757_cpt_ali3` | Art. 757, caput, c) | … sessões do mesmo Conselho, opinando verbalmente **sobre** a matéria em debate e solicitando … / … do processo em julgamento, sempre que **for** suscitada questão nova, não examinada no … | … sessões do mesmo Conselho, opinando verbalmente **sôbre** a matéria em debate e solicitando … / … do processo em julgamento, sempre que **fôr** suscitada questão nova, não examinada no … |
| `art757_cpt_ali6` | Art. 757, caput, f) | … ao Ministério Público as informações por **este** solicitadas em virtude de ações propostas … | … ao Ministério Público as informações por **êste** solicitadas em virtude de ações propostas … |
| `art767_cpt` | Art. 767, caput | … poderá ser arguida como matéria de **defesa.** | … poderá ser arguida como matéria de **defesa** |
| `art774_cpt` | Art. 774, caput | … daquela em que for afixado o **edital,** na sede da Junta, Juízo ou … | … daquela em que for afixado o **edital** na sede da Junta, Juízo ou … |
| `art774_par1u` | Art. 774, Parágrafo único | … no prazo de 48 horas, ao **tribunal** de origem. | … no prazo de 48 horas, ao **Tribunal** de origem. |
| `art778_cpt` | Art. 778, caput | … autos dos processos da Justiça do **Trabalho** não poderão sair dos cartórios ou … | … autos dos processos da Justiça do **Trabalho,** não poderão sair dos cartórios ou … |
| `art782_cpt` | Art. 782, caput | … isentos de selo as reclamações, representações, **requerimentos,** atos e processos relativos à Justiça … | … isentos de selo as reclamações, representações, **requerimentos.** atos e processos relativos à Justiça … |
| `art799_cpt` | Art. 799, caput | … de jurisdição da Justiça do Trabalho, **somente** podem ser opostas, com suspensão do … | … de jurisdição da Justiça do Trabalho, **sòmente** podem ser opostas, com suspensão do … |
| `art799_par1` | Art. 799, § 1º | … exceções serão alegadas como matéria de **defesa.** | … exceções serão alegadas como matéria de **defêsa.** |
| `art799_par2` | Art. 799, § 2º | Das decisões **sobre** exceções de suspeição e incompetência, salvo, … | Das decisões **sôbre** exceções de suspeição e incompetência, salvo, … |
| `art805_cpt_ali1` | Art. 805, caput, a) | pelos **juízes** e Tribunais do Trabalho; | pelos **Juízes** e Tribunais do Trabalho; |
| `art814_cpt` | Art. 814, caput | … estar presentes, comparecendo com a necessária **antecedência,** os escrivães ou secretários. | … estar presentes, comparecendo com a necessária **antecedência.** os escrivães ou secretários. |
| `art821_cpt` | Art. 821, caput | … tratar de inquérito, caso em que **esse** número poderá ser elevado a seis. | … tratar de inquérito, caso em que **êsse** número poderá ser elevado a seis. |
| `art825_cpt` | Art. 825, caput | As testemunhas comparecerão **à** audiência independentemente de notificação ou intimação. | As testemunhas comparecerão **a** audiência independentemente de notificação ou intimação. |
| `art826_cpt` | Art. 826, caput | … das partes apresentar um perito ou **técnico.** | … das partes apresentar um perito ou **tecnico.** |
| `art841_par1` | Art. 841, § 1º | … o reclamado criar embaraços ao seu **recebimento,** ou não for encontrado, far-se-á a … | … o reclamado criar embaraços ao seu **recebimento** ou não for encontrado, far-se-á a … |
| `art843_cpt` | Art. 843, caput | … reclamado, independentemente do comparecimento de seus **representantes, salvo** nos casos de Reclamatórias Plúrimas ou … | … reclamado, independentemente do comparecimento de seus **representantes salvo,** nos casos de Reclamatórias Plúrimas ou … |
| `art850_par1u` | Art. 850, Parágrafo único | … do dissídio, tomará os votos dos **vogais, e** havendo divergência entre estes, poderá desempatar … | … do dissídio, tomará os votos dos **vogais e,** havendo divergência entre estes, poderá desempatar … |
| `art851_par1` | Art. 851, § 1º | … constar da ata a conclusão do **Tribunal** quanto à matéria de fato. | … constar da ata a conclusão do **tribunal** quanto à matéria de fato. |
| `art851_par2` | Art. 851, § 2º | A ata **será,** pelo presidente ou juiz, junta ao … / A ata será, pelo presidente ou **juiz,** junta ao processo, devidamente assinada, no … | A ata **será** pelo presidente ou juiz junta ao … / A ata será pelo presidente ou **juiz** junta ao processo, devidamente assinada, no … |
| `art855-1_par2` | Art. 855-A, § 2º | … março de 2015 (Código de Processo **Civil).** | … março de 2015 (Código de Processo **Civil)** |
| `art856_cpt` | Art. 856, caput | … também instaurada por iniciativa do presidente, **ou** ainda, a requerimento da Procuradoria da … | … também instaurada por iniciativa do presidente, **ou,** ainda, a requerimento da Procuradoria da … |
| `art864_cpt` | Art. 864, caput | Não havendo **acordo,** ou não comparecendo ambas as partes … | Não havendo **acôrdo,** ou não comparecendo ambas as partes … |
| `art867_cpt` | Art. 867, caput | … representantes, em registrado postal, com franquia, **fazendo-se** outrossim, a sua publicação no jornal … | … representantes, em registrado postal, com franquia, **fazendo-se,** outrossim, a sua publicação no jornal … |
| `art867_par1u_ali1` | Art. 867, Parágrafo único, a) | … prazo do art. 616, § 3º, **ou** quando não existir acordo, convenção ou … | … prazo do art. 616, § 3º, **ou,** quando não existir acordo, convenção ou … |
| `art879_par1` | Art. 879, § 1º | Na liquidação, não se poderá **modificar** ou inovar a sentença liquidanda, nem … / … liquidação, não se poderá modificar ou **inovar** a sentença liquidanda, nem discutir matéria … / … poderá modificar ou inovar a sentença **liquidanda,** nem discutir matéria pertinente à causa … | Na liquidação, não se poderá **modificar,** ou inovar, a sentença liquidanda nem … / … liquidação, não se poderá modificar, ou **inovar,** a sentença liquidanda nem discutir matéria … / … poderá modificar, ou inovar, a sentença **liquidanda** nem discutir matéria pertinente à causa … |
| `art884_par1` | Art. 884, § 1º | … do acordo, quitação ou prescrição da **dívida.** | … do acordo, quitação ou prescrição da **divida.** |
| `art886_par2` | Art. 886, § 2º | Julgada subsistente a penhora, o **juiz** ou presidente mandará proceder logo à … / … subsistente a penhora, o juiz ou **presidente** mandará proceder logo à avaliação dos … | Julgada subsistente a penhora, o **juiz,** ou presidente, mandará proceder logo à … / … subsistente a penhora, o juiz, ou **presidente,** mandará proceder logo à avaliação dos … |
| `art888_par3` | Art. 888, § 3º | … ser vendidos por leiloeiro nomeado pelo **juiz** ou presidente. / … por leiloeiro nomeado pelo juiz ou **presidente.** | … ser vendidos por leiloeiro nomeado pelo **Juiz** ou Presidente. / … por leiloeiro nomeado pelo Juiz ou **Presidente.** |
| `art888_par4` | Art. 888, § 4º | … de que trata o § 2º **deste** artigo, voltando à praça os bens … | … de que trata o § 2º **dêste** artigo, voltando à praça os bens … |
| `art896_cpt_ali2` | Art. 896, caput, b) | … interpretação divergente, na forma da alínea **"a;"** | … interpretação divergente, na forma da alínea **a;** |
| `art896_par1-1_inc3` | Art. 896, § 1º-A, III | … súmula ou orientação jurisprudencial cuja contrariedade **aponte;** | … súmula ou orientação jurisprudencial cuja contrariedade **aponte.** |
| `art897_par3` | Art. 897, § 3º | Na hipótese da alínea **"a"** deste artigo, o agravo será julgado … | Na hipótese da alínea **a** deste artigo, o agravo será julgado … |
| `art897_par4` | Art. 897, § 4º | Na hipótese da alínea **"b"** deste artigo, o agravo será julgado … | Na hipótese da alínea **b** deste artigo, o agravo será julgado … |
| `art899_par1` | Art. 899, § 1º | … condenação de valor até 10 (dez) **vezes** o salário-mínimo regional, nos dissídios individuais, … / … dissídios individuais, só será admitido o **recurso,** inclusive o extraordinário, mediante prévio depósito … | … condenação de valor até 10 (dez) **vêzes** o salário-mínimo regional, nos dissídios individuais, … / … dissídios individuais, só será admitido o **recurso** inclusive o extraordinário, mediante prévio depósito … |
| `art899_par2` | Art. 899, § 2º | … até o limite de 10 (dez) **vezes** o salário-mínimo da região. | … até o limite de 10 (dez) **vêzes** o salário-mínimo da região. |
| `art899_par6` | Art. 899, § 6º | … exceder o limite de 10 (dez) **vezes** o salário-mínimo da região, o depósito … / … fins de recursos será limitado a **este** valor. | … exceder o limite de 10 (dez) **vêzes** o salário-mínimo da região, o depósito … / … fins de recursos será limitado a **êste** valor. |
| `art903_cpt` | Art. 903, caput | As penalidades estabelecidas no **Título** anterior serão aplicadas pelo Juiz, ou … / … no Título anterior serão aplicadas pelo **Juiz,** ou Tribunal, que tiver de conhecer … / … anterior serão aplicadas pelo Juiz, ou **Tribunal,** que tiver de conhecer da desobediência, … | As penalidades estabelecidas no **título** anterior serão aplicadas pelo juiz, ou … / … no título anterior serão aplicadas pelo **juiz,** ou tribunal, que tiver de conhecer … / … anterior serão aplicadas pelo juiz, ou **tribunal,** que tiver de conhecer da desobediência, … |
| `art908_cpt` | Art. 908, caput | … das multas estabelecidas neste Título será **feita,** mediante executivo fiscal, perante o juiz … / … feita, mediante executivo fiscal, perante o **juiz** competente para a cobrança de dívida … | … das multas estabelecidas neste Título será **feita** mediante executivo fiscal, perante o Juiz … / … feita mediante executivo fiscal, perante o **Juiz** competente para a cobrança de dívida … |
| `art908_par1u` | Art. 908, Parágrafo único | … Estados em que funcionarem os Tribunais **Regionais,** pela Procuradoria da Justiça do Trabalho, … | … Estados em que funcionarem os Tribunais **Regionais** pela Procuradoria da Justiça do Trabalho, … |
| `art913_cpt` | Art. 913, caput | O Ministro do Trabalho, **Indústria** e Comércio expedirá instruções, quadros, tabelas … / O Ministro do Trabalho, Indústria e **Comércio** expedirá instruções, quadros, tabelas e modelos … | O Ministro do Trabalho, **Industria** e Comercio expedirá instruções, quadros, tabelas … / O Ministro do Trabalho, Industria e **Comercio** expedirá instruções, quadros, tabelas e modelos … |
| `art917_par1u` | Art. 917, Parágrafo único | O Ministro do Trabalho, **Indústria** e Comércio fixará, para cada Estado … / O Ministro do Trabalho, Indústria e **Comércio** fixará, para cada Estado e quando … / … de todos os dispositivos contidos no **capítulo** "Da Segurança e da Medicina do … | O Ministro do Trabalho, **Industria** e Comercio fixará, para cada Estado … / O Ministro do Trabalho, Industria e **Comercio** fixará, para cada Estado e quando … / … de todos os dispositivos contidos no **Capítulo** "Da Segurança e da Medicina do … |
| `art918_cpt` | Art. 918, caput | … no art. 1º, alínea "c," do **Decreto-Lei** nº 3.710, de 14 de outubro … / … de 1941, cabendo recurso de suas **decisões,** nos termos do disposto no art. … / … nos termos do disposto no art. **734** alínea "b," desta Consolidação. | … no art. 1º, alínea "c," do **Decreto-lei** nº 3.710, de 14 de outubro … / … de 1941, cabendo recurso de suas **decisões** nos termos do disposto no art. … / … nos termos do disposto no art. **734,** alínea "b," desta Consolidação. |
| `art918_par1u` | Art. 918, Parágrafo único | … instância superior, os recursos sobre matéria **técnico-administrativa** dessas instituições. | … instância superior, os recursos sobre matéria **tecnico-administrativa** dessas instituições. |
| `art920_cpt` | Art. 920, caput | Enquanto não forem constituídas as confederações, **ou** na falta destas, a representação de … | Enquanto não forem constituídas as confederações, **ou,** na falta destas, a representação de … |

</details>

<details>
<summary>Avisos ao ler a página do Planalto (114)</summary>

- articulado da própria Norma (2 artigos) ignorado: lido o anexo
- parágrafo sem rótulo anexado ao anterior: )
- parágrafo sem rótulo anexado ao anterior: A
- parágrafo sem rótulo anexado ao anterior: )
- título sem rótulo virou contexto: Falsificação de carteira de trabalho
- título sem rótulo virou contexto: Trabalho aos domingos
- parágrafo sem rótulo anexado ao anterior: A
- parágrafo sem rótulo anexado ao anterior: A
- parágrafo sem rótulo anexado ao anterior: Il - durante o licenciamento compulsório da empregada por motivo de maternidade
- id repetido: art153_par1u
- parágrafo sem rótulo anexado ao anterior: Art. . 154 - A observância, em todos os locais de trabalho, do disposto neste Ca
- parágrafo sem rótulo anexado ao anterior: Il - colaborar com a empresa na aplicação dos dispositivos deste Capítulo.
- parágrafo sem rótulo anexado ao anterior: I
- parágrafo sem rótulo anexado ao anterior: I
- título sem rótulo virou contexto: Embargo ou interdição
- título sem rótulo virou contexto: Redistribuição de aprovações burocráticas emitidas pelo extinto Ministério do Tr
- parágrafo sem rótulo anexado ao anterior: Art. . 177 - Se as condições de ambiente se tornarem desconfortáveis, em virtude
- parágrafo sem rótulo anexado ao anterior: Art. . 178 - As condições de conforto térmico dos locais de trabalho devem ser m
- parágrafo sem rótulo anexado ao anterior: Art. . 180 - Somente profissional qualificado poderá instalar, operar, inspecion
- parágrafo sem rótulo anexado ao anterior: Art. . 181 - Os que trabalharem em serviços de eletricidade ou instalações elétr
- parágrafo sem rótulo anexado ao anterior: l
- parágrafo sem rótulo anexado ao anterior: Art. . 183 - As pessoas que trabalharem na movimentação de materiais deverão est
- parágrafo sem rótulo anexado ao anterior: Art. . 188 - As caldeiras serão periodicamente submetidas a inspeções de seguran
- parágrafo sem rótulo anexado ao anterior: Art. . 189 - Serão consideradas atividades ou operações insalubres aquelas que,
- parágrafo sem rótulo anexado ao anterior: Art. . 190 - O Ministério do Trabalho aprovará o quadro das atividades e operaçõ
- id repetido: art187_par1u
- parágrafo sem rótulo anexado ao anterior: Art. . 197 - Os materiais e substâncias empregados, manipulados ou transportados
- título sem rótulo virou contexto: Simplificação da legislação trabalhista em setores específicos
- parágrafo sem rótulo anexado ao anterior: I
- parágrafo sem rótulo anexado ao anterior: 019)
- parágrafo sem rótulo anexado ao anterior: 019)
- parágrafo sem rótulo anexado ao anterior: )
- parágrafo sem rótulo anexado ao anterior: art. 422
- título sem rótulo virou contexto: Gorjetas
- parágrafo sem rótulo anexado ao anterior: ,
- parágrafo sem rótulo anexado ao anterior: Parágrafo Único. Os sindicatos de empregados terão, outrossim, a prerrogativa de
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946,
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: )
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: om vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: , com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: Il - para os agentes ou trabalhadores autônomos e para os profissionais liberais
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: , com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946))
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946))
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946))
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946))
- parágrafo sem rótulo anexado ao anterior: , com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946))
- parágrafo sem rótulo anexado ao anterior: , com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946))
- parágrafo sem rótulo anexado ao anterior: , com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946))
- parágrafo sem rótulo anexado ao anterior: , com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: A
- parágrafo sem rótulo anexado ao anterior: , com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- parágrafo sem rótulo anexado ao anterior: com vigência suspensa pelo Decreto-lei nº 8.987-A, de 1946)
- título sem rótulo virou contexto: TíTULO VI
- parágrafo sem rótulo anexado ao anterior: )
- parágrafo sem rótulo anexado ao anterior: VlIl - apresentar ao Presidente do Tribunal Regional, até 15 de fevereiro de cad
- parágrafo sem rótulo anexado ao anterior: 1ª Região - Estados da Guanabara, Rio de Janeiro e Espírito Santo;
- parágrafo sem rótulo anexado ao anterior: 2ª Região - Estados de São Paulo, Paraná e Mato Grosso;
- parágrafo sem rótulo anexado ao anterior: 3ª Região - Estados de Minas Gerais e Goiás e Distrito Federal;
- parágrafo sem rótulo anexado ao anterior: 4ª Região - Estados do Rio Grande do Sul e Santa Catarina;
- parágrafo sem rótulo anexado ao anterior: 5ª Região - Estados da Bahia e Sergipe;
- parágrafo sem rótulo anexado ao anterior: 6ª Região - Estados de Alagoas, Pernambuco, Paraíba e Rio Grande do Norte;
- parágrafo sem rótulo anexado ao anterior: 7ª Região - Estados do Ceará, Piauí e Maranhão;
- parágrafo sem rótulo anexado ao anterior: 8ª Região - Estados do Amazonas, Pará, Acre e Territórios Federais do Amapá, Ron
- parágrafo sem rótulo anexado ao anterior: Xl - exercer correição, pelo menos uma vez por ano, sôbre as Juntas, ou parcialm
- parágrafo sem rótulo anexado ao anterior: Xll - Distribuir os feitos, designando os vogais que os devem relatar;
- parágrafo sem rótulo anexado ao anterior: (Fica sem efeito pelo Decreto-Lei nº 8.024, de 1945)
- parágrafo sem rótulo anexado ao anterior: a. em zona urbana: R$ 11,06 (onze reais e seis centavos);
- parágrafo sem rótulo anexado ao anterior: b. em zona rural: R$ 22,13 (vinte e dois reais e treze centavos);
- parágrafo sem rótulo anexado ao anterior: ()
- título sem rótulo virou contexto: ANEXO

</details>

## Código de Trânsito

Página: <https://www.planalto.gov.br/ccivil_03/leis/l9503.htm>

### Texto (51)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art1_par5` | Art. 1º, § 5º | … órgãos e entidades de trânsito pertencentes **no** Sistema Nacional de Trânsito darão prioridade … | … órgãos e entidades de trânsito pertencentes **ao** Sistema Nacional de Trânsito darão prioridade … |
| `art8_cpt` | Art. 8º, caput | … o Distrito Federal e os Municípios **organização** os respectivos órgãos e entidades executivos … | … o Distrito Federal e os Municípios **organizarão** os respectivos órgãos e entidades executivos … |
| `art9_cpt` | Art. 9º, caput | … ao qual estará vinculado o CONTRAN **o** subordinado o órgão máximo executivo de … | … ao qual estará vinculado o CONTRAN **e** subordinado o órgão máximo executivo de … |
| `art19_cpt_inc26` | Art. 19, caput, XXVI | … para efeito de registro, emplacamento e **financiamento;** | … para efeito de registro, emplacamento e **licenciamento;** |
| `art19_cpt_inc29` | Art. 19, caput, XXIX | prestar suporte técnico, jurídico, administrativo e **financeira** ao CONTRAN. | prestar suporte técnico, jurídico, administrativo e **financeiro** ao CONTRAN. |
| `art19_par3` | Art. 19, § 3º | … União, dos Estados, do Distrito Federal ‸ dos Municípios fornecerão, obrigatoriamente, mês a … / … obrigatoriamente, mês a mês, os dados ‸ para os fins previstos no X. / … dados para os fins previstos no ‸ X. | … União, dos Estados, do Distrito Federal **e** dos Municípios fornecerão, obrigatoriamente, mês a … / … obrigatoriamente, mês a mês, os dados **estatísticos** para os fins previstos no inciso … / … estatísticos para os fins previstos no **inciso** X. |
| `art20_cpt` | Art. 20, caput | Compete à **Policia Rodovia Federal** no âmbito das rodovias e estradas … | Compete à **Polícia Rodoviária Federal,** no âmbito das rodovias e estradas … |
| `art20_cpt_inc1` | Art. 20, caput, I | cumprir e fazer cumprir a **televisão** e as normas de trânsito, no … | cumprir e fazer cumprir a **legislação** e as normas de trânsito, no … |
| `art22_cpt_inc12` | Art. 22, caput, XII | … e segurança de trânsito de acordo **corri** as diretrizes estabelecidas pelo CONTRAN; | … e segurança de trânsito de acordo **com** as diretrizes estabelecidas pelo CONTRAN; |
| `art24_cpt_inc1` | Art. 24, caput, I | … cumprir a legislação e as normas ‸ trânsito, no âmbito de suas atribuições; | … cumprir a legislação e as normas **de** trânsito, no âmbito de suas atribuições; |
| `art24_cpt_inc5` | Art. 24, caput, V | estabelecer, em conjunto com os **órgão** de polícia ostensiva de trânsito, as … | estabelecer, em conjunto com os **órgãos** de polícia ostensiva de trânsito, as … |
| `art24_cpt_inc9` | Art. 24, caput, IX | … no art. 95, aplicando as penalidades ‸ arrecadando as multas nele previstas; | … no art. 95, aplicando as penalidades **e** arrecadando as multas nele previstas; |
| `art24_par1` | Art. 24, § 1º | … a órgão ou entidade municipal serão **exercidos** no Distrito Federal por seu órgão … | … a órgão ou entidade municipal serão **exercidas** no Distrito Federal por seu órgão … |
| `art27_cpt` | Art. 27, caput | … existência de combustível suficiente para chegar **no** local de destino. | … existência de combustível suficiente para chegar **ao** local de destino. |
| `art28_cpt` | Art. 28, caput | … a todo momento, ter domínio de **ser** veículo, dirigindo com atenção e cuidados … / … momento, ter domínio de ser veículo, **dirigindo** com atenção e cuidados indispensáveis à … | … a todo momento, ter domínio de **seu** veículo, dirigindo-o com atenção e cuidados … / … momento, ter domínio de seu veículo, **dirigindo-o** com atenção e cuidados indispensáveis à … |
| `art29_cpt_inc7_ali4` | Art. 29, caput, VII, d) | … via e no cruzamento deverá se **dá** com velocidade reduzida e com os … | … via e no cruzamento deverá se **dar** com velocidade reduzida e com os … |
| `art29_cpt_inc11` | Art. 29, caput, XI | todo condutor **no** efetuar a ultrapassagem deverá: | todo condutor **ao** efetuar a ultrapassagem deverá: |
| `art37_cpt` | Art. 37, caput | … à esquerda e a operação de **retomo** deverão ser feitas nos locais apropriados … | … à esquerda e a operação de **retorno** deverão ser feitas nos locais apropriados … |
| `art38_cpt_inc1` | Art. 38, caput, I | ao sair da via **pela** lado direito, aproximar-se o máximo possível … | ao sair da via **pelo** lado direito, aproximar-se o máximo possível … |
| `art40_cpt` | Art. 40, caput | … uso de luzes em veículo obedecerá **ás** seguintes determinação: / … luzes em veículo obedecerá ás seguintes **determinação:** | … uso de luzes em veículo obedecerá **às** seguintes determinações: / … luzes em veículo obedecerá às seguintes **determinações:** |
| `art40_par1` | Art. 40, § 1º | Os veículos de transporte coletivo **regular** de passageiros, quando circularem em faixas … / … de passageiros, quando circularem em faixas **próprias** a eles destinadas, e os ciclos … / … faixas próprias a eles destinadas, e **os ciclos motorizados** deverão utilizar-se de farol de luz … | Os veículos de transporte coletivo ‸ de passageiros, quando circularem em faixas … / … de passageiros, quando circularem em faixas **ou pistas** a eles destinadas, e as motocicletas, … / … ou pistas a eles destinadas, e **as motocicletas, motonetas e ciclomotores** deverão utilizar-se de farol de l… |
| `art65_cpt` | Art. 65, caput | … vias do território nacional, salvo em **situação** regulamentadas pelo CONTRAN. | … vias do território nacional, salvo em **situações** regulamentadas pelo CONTRAN. |
| `art67_cpt` | Art. 67, caput | … circulação, só poderão ser realizadas mediante **a** permissão da autoridade de trânsito com … | … circulação, só poderão ser realizadas mediante **prévia** permissão da autoridade de trânsito com … |
| `art99_par2` | Art. 99, § 2º | … equipamento, na forma estabelecida pelo CONTRAN. ‸ | … equipamento, na forma estabelecida pelo CONTRAN. **3º Os equipamentos fixos ou móveis utilizados na pesagem de veículos serão aferidos de acordo com a metodologia e na periodicidade estabelecidas pelo CONTRAN, ouvido o órgão ou entidade de metrologia legal.** |
| `art114_par3` | Art. 114, § 3º | … de trânsito, fazer, ou ordenar que ‸ faça, modificações da identificação de seu … | … de trânsito, fazer, ou ordenar que **se** faça, modificações da identificação de seu … |
| `art115_par3` | Art. 115, § 3º | Os veículos de **representações** dos Presidentes dos Tribunais Federais, dos … | Os veículos de **representação** dos Presidentes dos Tribunais Federais, dos … |
| `art117_cpt` | Art. 117, caput | … em local facilmente visível, a inscrição **indicativo** de sua tara, do peso bruto … | … em local facilmente visível, a inscrição **indicativa** de sua tara, do peso bruto … |
| `art124_cpt_inc3` | Art. 124, caput, III | … o caso, conforme modelo e normas **estabelecidos** pelo CONTRAN; | … o caso, conforme modelo e normas **estabelecidas** pelo CONTRAN; |
| `art125_cpt_inc1` | Art. 125, caput, I | … ou montadora, antes da comercialização, no **e** de veículo nacional; | … ou montadora, antes da comercialização, no **caso** de veículo nacional; |
| `art125_par1u` | Art. 125, Parágrafo único | … responsável pelo registro, devendo este comunicar **no** RENAVAM, tão logo seja o veículo … | … responsável pelo registro, devendo este comunicar **ao** RENAVAM, tão logo seja o veículo … |
| `art130_par2` | Art. 130, § 2º | … caso de transferência de residência ou **a** domicílio, é válido, durante o exercício, … | … caso de transferência de residência ou ‸ domicílio, é válido, durante o exercício, … |
| `art147_cpt` | Art. 147, caput | … conselho profissional, conforme regulamentação do Contran: ‸ | … conselho profissional, conforme regulamentação do Contran: **(Redação dada pela Lei nº 14.071, de 2020) (Vigência) (Parte promulgada pelo Congresso Nacional)** |
| `art181_cpt_inc10` | Art. 181, caput, X | impedindo a movimentação de **outros** veículo: Infração-média; Penalidade-multas; Medida administrativa-remoção do … / … a movimentação de outros veículo: Infração-média; **Penalidade-multas;** Medida administrativa-remoção do veículo; | impedindo a movimentação de **outro** veículo: Infração-média; Penalidade-multa; Medida administrativa-remoção do … / … a movimentação de outro veículo: Infração-média; **Penalidade-multa;** Medida administrativa-remoção do veículo; |
| `art181_cpt_inc17` | Art. 181, caput, XVII | … especificamente pela sinalização (placa-Estacionamento Regulamentado): Infração-grave; **Penalidade-multas;** Medida administrativa-remoção do veículo. / … Regulamentado): Infração-grave; Penalidade-multas; Medida administrativa-remoção do **veículo.** | … especificamente pela sinalização (placa-Estacionamento Regulamentado): Infração-grave; **Penalidade-multa;** Medida administrativa-remoção do veículo; / … Regulamentado): Infração-grave; Penalidade-multa; Medida administrativa-remoção do **veículo;** |
| `art194_cpt` | Art. 194, caput | Transitar em marcha à ré, salvo **da** distância necessária a pequenas manobras e … / … a não causar riscos à segurança: **Infração-grave:** Penalidade-multa. | Transitar em marcha à ré, salvo **na** distância necessária a pequenas manobras e … / … a não causar riscos à segurança: **Infração-grave;** Penalidade-multa. |
| `art205_cpt` | Art. 205, caput | Ultrapassar veículo em movimento que **interesse** cortejo, préstito, desfile e formações militares, … | Ultrapassar veículo em movimento que **integre** cortejo, préstito, desfile e formações militares, … |
| `art206_cpt_inc3` | Art. 206, caput, III | … por cima de calçada, passeio, ilhas, **ajardinamentos** ou canteiros de divisões de pista … | … por cima de calçada, passeio, ilhas, **ajardinamento** ou canteiros de divisões de pista … |
| `art211_cpt` | Art. 211, caput | … obstáculo, com exceção dos veículos não **motorizado:** Infração-grave; Penalidade-multa. | … obstáculo, com exceção dos veículos não **motorizados:** Infração-grave; Penalidade-multa. |
| `art214_cpt` | Art. 214, caput | Deixar de dar preferência de **passarem** a pedestre e a veículo não … | Deixar de dar preferência de **passagem** a pedestre e a veículo não … |
| `art225_cpt` | Art. 225, caput | … omitir-se quanto a providências necessárias para **tomar** visível o local, quando: | … omitir-se quanto a providências necessárias para **tornar** visível o local, quando: |
| `art231_cpt_inc5` | Art. 231, caput, V | … por equipamento, na forma a ser **estabeleci a** pelo CONTRAN: Infração-média; Penalidade-multa acrescida a … | … por equipamento, na forma a ser **estabelecida** pelo CONTRAN: Infração-média; Penalidade-multa acrescida a … |
| `art231_cpt_inc5_ali6` | Art. 231, caput, V, f) | … do veículo e transbordo da carga **excedentes;** | … do veículo e transbordo da carga **excedente; 'VI-em desacordo com a autorização especial, expedida pela autoridade competente para transitar com dimensões excedentes, ou quando a mesma estiver vencida: Infração-grave; Penalidade-multa e apreensão do veículo; Medida administrativa-remoção do veíc… |
| `art253-1_par1` | Art. 253-A, § 1º | … aos organizadores da conduta prevista no ‸ | … aos organizadores da conduta prevista no **caput.** |
| `art268_par1u` | Art. 268, Parágrafo único | … e V do caput deste artigo. ‸ | … e V do caput deste artigo. **(Incluído pela Lei nº 14.071, de 2020) (Vigência) (Parte promulgada pelo Congresso Nacional)** |
| `art269_par1` | Art. 269, § 1º | … adotadas pelas autoridades de trânsito e **sem** agentes terão por objetivo prioritário a … | … adotadas pelas autoridades de trânsito e **seus** agentes terão por objetivo prioritário a … |
| `art272_cpt` | Art. 272, caput | … Código, quando houver suspeita de sua **inautencidade** ou adulteração. | … Código, quando houver suspeita de sua **inautenticidade** ou adulteração. |
| `art275_par1u` | Art. 275, Parágrafo único | … disposto neste artigo, o veículo será **recolhida** ao depósito, sendo liberado após sanada … | … disposto neste artigo, o veículo será **recolhido** ao depósito, sendo liberado após sanada … |
| `art288_par1` | Art. 288, § 1º | … pela autoridade que impôs a penalidade. ‸ | … pela autoridade que impôs a penalidade. **Rejeitada** |
| `art306_par4` | Art. 306, § 4º | … Tecnologia-INMETRO-para se determinar o previsto no ‸ | … Tecnologia-INMETRO-para se determinar o previsto no **caput.** |
| `art312-1_cpt_inc4` | Art. 312-A, caput, IV | outras atividades relacionadas **a** resgate, atendimento e recuperação de vítimas … / … atendimento e recuperação de vítimas de **sinistros** de trânsito. | outras atividades relacionadas **ao** resgate, atendimento e recuperação de vítimas … / … atendimento e recuperação de vítimas de **acidentes** de trânsito. |
| `art341_cpt` | Art. 341, caput | … de 25 de outubro de 1974, **6.308,de** 15 de dezembro de 1975, 6.369, … / … de fevereiro de 1967, e os **Decretos-lei** nºs 584, de 16 de maio … | … de 25 de outubro de 1974, **6.308, de** 15 de dezembro de 1975, 6.369, … / … de fevereiro de 1967, e os **Decretos-leis** nºs 584, de 16 de maio … |

### Situação (5)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art13_par4_inc1` | Art. 13, § 4º, I | Educação; | (vetado) |
| `art13_par4_inc2` | Art. 13, § 4º, II | Operação, Fiscalização, e Policiamento Ostensivo de Trânsito; | (vetado) |
| `art13_par4_inc3` | Art. 13, § 4º, III | Engenharia de Tráfego, de Vias e de Veículos; | (vetado) |
| `art13_par4_inc4` | Art. 13, § 4º, IV | Medicina de Tráfego. | (vetado) |
| `art144_par1u` | Art. 144, Parágrafo único | (revogado) | O trator de roda e os equipamentos automotores destinados a executar trabalhos agrícolas poderão ser conduzidos em via pública também por condutor habilitado na categoria B. |

### Numeração (1)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art145_par1` | Art. 145, § 1º | § 1º (art145_par1) | Parágrafo único. (art145_par1u) |

### Só no Acervo (2)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art99_par3` | Art. 99, § 3º | Os equipamentos fixos ou móveis utilizados na pesagem de veículos serão aferidos de acordo com a metodologia e na periodicidade estabelecidas pelo CONTRAN, ouvido o órgão ou entidade de metrologia legal. | — |
| `art231_cpt_inc6` | Art. 231, caput, VI | em desacordo com a autorização especial, expedida pela autoridade competente para transitar com dimensões excedentes, ou quando a mesma estiver vencida: Infração - grave; Penalidade - multa e apreensão do veículo; Medida administrativa - remoção do veículo; | — |

### Só no Planalto (1)

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art312-1_cpt_inc4_dup2` | Art. 312-A, caput, IV | — | outras atividades relacionadas a resgate, atendimento e recuperação de vítimas de sinistros de trânsito. |

<details>
<summary>Só forma (100)</summary>

| Dispositivo | Rótulo | Acervo | Planalto |
| --- | --- | --- | --- |
| `art7_cpt_inc5` | Art. 7º, caput, V | a **Policia** Rodoviária Federal; | a **Polícia** Rodoviária Federal; |
| `art12_cpt_inc9` | Art. 12, caput, IX | responder **ás** consultas que lhe forem formuladas, relativas … | responder **às** consultas que lhe forem formuladas, relativas … |
| `art12_cpt_inc10` | Art. 12, caput, X | normatizar os procedimentos sobre a aprendizagem, **habilitação** expedição de documentos de condutores, e … | normatizar os procedimentos sobre a aprendizagem, **habilitação,** expedição de documentos de condutores, e … |
| `art20_cpt_inc2` | Art. 20, caput, II | … com o objetivo de preservar a **ordem** incolumidade das pessoas, o patrimônio da … | … com o objetivo de preservar a **ordem,** incolumidade das pessoas, o patrimônio da … |
| `art20_cpt_inc11` | Art. 20, caput, XI | … dar apoio, quando solicitado, às ações **especificas** dos órgãos ambientais. | … dar apoio, quando solicitado, às ações **específicas** dos órgãos ambientais. |
| `art21_cpt_inc3` | Art. 21, caput, III | **Implantar,** manter e operar o sistema de … | **implantar,** manter e operar o sistema de … |
| `art22_cpt_inc4` | Art. 22, caput, IV | estabelecer, em conjunto com as **Policias** Militares, as diretrizes para o policiamento … | estabelecer, em conjunto com as **Polícias** Militares, as diretrizes para o policiamento … |
| `art23_cpt` | Art. 23, caput | Compete às **Policias** Militares dos Estados e do Distrito … | Compete às **Polícias** Militares dos Estados e do Distrito … |
| `art24_cpt_inc21` | Art. 24, caput, XXI | … serem observados para a circulação desses **veículos;** | … serem observados para a circulação desses **veículos.** |
| `art25_cpt` | Art. 25, caput | … atividades previstas neste Código, com vistas **a** maior eficiência e à segurança para … | … atividades previstas neste Código, com vistas **à** maior eficiência e à segurança para … |
| `art29_cpt` | Art. 29, caput | … de veículos nas vias terrestres abertas **a** circulação obedecerá às seguintes normas: | … de veículos nas vias terrestres abertas **à** circulação obedecerá às seguintes normas: |
| `art29_cpt_inc10_ali3` | Art. 29, caput, X, c) | … o trânsito que venha em sentido **contrário.** | … o trânsito que venha em sentido **contrário;** |
| `art38_cpt_inc2` | Art. 38, caput, II | … eixo ou da linha divisória da **pista** quando houver, caso se trate de … | … eixo ou da linha divisória da **pista,** quando houver, caso se trate de … |
| `art61_par1_inc1_ali1` | Art. 61, § 1º, I, a) | … por hora, nas vias de trânsito **rápido;** | … por hora, nas vias de trânsito **rápido:** |
| `art61_par1_inc1_ali3` | Art. 61, § 1º, I, c) | quarenta quilômetros por **hora** nas vias coletoras; | quarenta quilômetros por **hora,** nas vias coletoras; |
| `art61_par1_inc2_ali1` | Art. 61, § 1º, II, a) | nas rodovias de pista **dupla;** | nas rodovias de pista **dupla:** |
| `art71_cpt` | Art. 71, caput | … entidade com circunscrição sobre a via **manterá** obrigatoriamente, as faixas e passagens de … | … entidade com circunscrição sobre a via **manterá,** obrigatoriamente, as faixas e passagens de … |
| `art83_cpt` | Art. 83, caput | … ao longo das vias condiciona-se à **previa** aprovação do órgão ou entidade com … | … ao longo das vias condiciona-se à **prévia** aprovação do órgão ou entidade com … |
| `art88_par1u` | Art. 88, Parágrafo único | … em obras deverá ser afixada sinalização **especifica** e adequada. | … em obras deverá ser afixada sinalização **específica** e adequada. |
| `art96_cpt_inc1` | Art. 96, caput, I | quanto **a** tração: | quanto **à** tração: |
| `art96_cpt_inc2_ali1_ite1` | Art. 96, caput, II, a), 1 | **bicicleta:** | **bicicleta;** |
| `art100_cpt` | Art. 100, caput | … bruto total combinado com peso por **eixo** superior ao fixado pelo fabricante, nem … | … bruto total combinado com peso por **eixo,** superior ao fixado pelo fabricante, nem … |
| `art103_cpt` | Art. 103, caput | O **veiculo** só poderá transitar pela via quando … | O **veículo** só poderá transitar pela via quando … |
| `art110_cpt` | Art. 110, caput | … de suas características para competição ou **Finalidade** análoga só poderá circular nas vias … | … de suas características para competição ou **finalidade** análoga só poderá circular nas vias … |
| `art111_par1u` | Art. 111, Parágrafo único | … colocar em risco a segurança do **transito.** | … colocar em risco a segurança do **trânsito..** |
| `art115_par2` | Art. 115, § 2º | … Senado Federal e da Câmara dos **deputados,** do Presidente e dos Ministros do … | … Senado Federal e da Câmara dos **Deputados,** do Presidente e dos Ministros do … |
| `art115_par8` | Art. 115, § 8º | … do registro de que trata o **§4º-A,** ficam dispensados da exigência prevista no … | … do registro de que trata o **§ 4º-A,** ficam dispensados da exigência prevista no … |
| `art120_par1` | Art. 120, § 1º | … Estados e do Distrito Federal somente **registrarão,** veículos oficiais de propriedade da administração … / … ou entidade em cujo nome o **veiculo** será registrado, excetuando-se os veículos de … | … Estados e do Distrito Federal somente **registrarão** veículos oficiais de propriedade da administração … / … ou entidade em cujo nome o **veículo** será registrado, excetuando-se os veículos de … |
| `art120_par2` | Art. 120, § 2º | … neste artigo não se aplica ao **veiculo** de uso bélico. | … neste artigo não se aplica ao **veículo** de uso bélico. |
| `art124_cpt` | Art. 124, caput | Para a expedição do novo **certificado** de Registro de Veículo serão exigidos … | Para a expedição do novo **Certificado** de Registro de Veículo serão exigidos … |
| `art126_par1` | Art. 126, § 1º | … obrigação de que trata este artigo **e** da companhia seguradora ou do adquirente … | … obrigação de que trata este artigo **é** da companhia seguradora ou do adquirente … |
| `art127_par1u` | Art. 127, Parágrafo único | Efetuada a baixa do **registro** deverá ser esta comunicada, de, imediato, … / … do registro deverá ser esta comunicada, **de,** imediato, ao RENAVAM. | Efetuada a baixa do **registro,** deverá ser esta comunicada, de imediato, … / … do registro, deverá ser esta comunicada, **de** imediato, ao RENAVAM. |
| `art128_cpt` | Art. 128, caput | … expedido novo Certificado de Registro de **Veiculo** enquanto houver débitos fiscais e de … / … de trânsito e ambientais, vinculadas ao **veiculo,** independentemente da responsabilidade pelas infrações cometidas. | … expedido novo Certificado de Registro de **Veículo** enquanto houver débitos fiscais e de … / … de trânsito e ambientais, vinculadas ao **veículo,** independentemente da responsabilidade pelas infrações cometidas. |
| `art147_cpt_inc4` | Art. 147, caput, IV | … de primeiros socorros, conforme regulamentação do **CONTRAN:** | … de primeiros socorros, conforme regulamentação do **CONTRAN;** |
| `art147_cpt_inc5` | Art. 147, caput, V | de direção veicular, realizado na via **publica,** em veículo da categoria para a … | de direção veicular, realizado na via **pública,** em veículo da categoria para a … |
| `art148_par3` | Art. 148, § 3º | … ao condutor no término de um **ano** desde que o mesmo não tenha … | … ao condutor no término de um **ano,** desde que o mesmo não tenha … |
| `art150_par1u` | Art. 150, Parágrafo único | … socorros e outros conforme normatização do **CONTRAN.** | … socorros e outros conforme normatização do **CONTRAN..** |
| `art174_cpt` | Art. 174, caput | … trânsito com circunscrição sobre a via: **Infração-gravíssima.** Penalidade-multa (dez vezes), suspensão do direito … | … trânsito com circunscrição sobre a via: **Infração-gravíssima;** Penalidade-multa (dez vezes), suspensão do direito … |
| `art176_cpt_inc1` | Art. 176, caput, I | de prestar ou providenciar socorro à **vitima,** podendo fazê-lo; | de prestar ou providenciar socorro à **vítima,** podendo fazê-lo; |
| `art176_cpt_inc5` | Art. 176, caput, V | … identificar-se ao policial e de lhe **Prestar** informações necessárias à confecção do boletim … / … suspensão do direito de dirigir; Medida **administrativa recolhimento** do documento de habilitação. | … identificar-se ao policial e de lhe **prestar** informações necessárias à confecção do boletim … / … suspensão do direito de dirigir; Medida **administrativa-recolhimento** do documento de habilitação. |
| `art179_cpt_inc1` | Art. 179, caput, I | … e vias de trânsito rápido: Infração-grave; **Penalidade-multa.** Medida administrativa-remoção do veículo: / … rápido: Infração-grave; Penalidade-multa. Medida administrativa-remoção do **veículo:** | … e vias de trânsito rápido: Infração-grave; **Penalidade-multa;** Medida administrativa-remoção do veículo; / … rápido: Infração-grave; Penalidade-multa; Medida administrativa-remoção do **veículo;** |
| `art179_cpt_inc2` | Art. 179, caput, II | nas demais **vias;** Infração-leve; Penalidade-multa. | nas demais **vias:** Infração-leve; Penalidade-multa. |
| `art181_cpt_inc1` | Art. 181, caput, I | … do alinhamento da via transversal: Infração-média; **Penalidade-multa:** Medida administrativa-remoção do veículo. / … transversal: Infração-média; Penalidade-multa: Medida administrativa-remoção do **veículo.** | … do alinhamento da via transversal: Infração-média; **Penalidade-multa;** Medida administrativa-remoção do veículo; / … transversal: Infração-média; Penalidade-multa; Medida administrativa-remoção do **veículo;** |
| `art181_cpt_inc2` | Art. 181, caput, II | … metro: Infração-leve; Penalidade-multa; Medida administrativa-remoção do **veículo.** | … metro: Infração-leve; Penalidade-multa; Medida administrativa-remoção do **veículo;** |
| `art181_cpt_inc3` | Art. 181, caput, III | … metro: Infração-grave; Penalidade-multa; Medida administrativa-remoção do **veículo.** | … metro: Infração-grave; Penalidade-multa; Medida administrativa-remoção do **veículo;** |
| `art181_cpt_inc4` | Art. 181, caput, IV | … Código: Infração-média; Penalidade-multa; Medida administrativa-remoção do **veículo.** | … Código: Infração-média; Penalidade-multa; Medida administrativa-remoção do **veículo;** |
| `art181_cpt_inc5` | Art. 181, caput, V | … acostamento: Infração-gravíssima; Penalidade-multa; Medida administrativa-remoção do **veículo.** | … acostamento: Infração-gravíssima; Penalidade-multa; Medida administrativa-remoção do **veículo;** |
| `art181_cpt_inc6` | Art. 181, caput, VI | … CONTRAN: Infração-média; Penalidade-multa; Medida administrativa-remoção do **veículo.** | … CONTRAN: Infração-média; Penalidade-multa; Medida administrativa-remoção do **veículo;** |
| `art181_cpt_inc7` | Art. 181, caput, VII | … maior: Infração-leve; Penalidade-multa; Medida administrativa-remoção do **veículo.** | … maior: Infração-leve; Penalidade-multa; Medida administrativa-remoção do **veículo;** |
| `art181_cpt_inc8` | Art. 181, caput, VIII | … ciclovia ou ciclofaixa, bem como nas **ilhas.** refúgios, ao lado ou sobre canteiros … / … público: Infração-grave; Penalidade-multa; Medida administrativa-remoção do **veículo.** | … ciclovia ou ciclofaixa, bem como nas **ilhas,** refúgios, ao lado ou sobre canteiros … / … público: Infração-grave; Penalidade-multa; Medida administrativa-remoção do **veículo;** |
| `art181_cpt_inc9` | Art. 181, caput, IX | … veículos: Infração-média; Penalidade-multa; Medida administrativa-remoção do **veículo.** | … veículos: Infração-média; Penalidade-multa; Medida administrativa-remoção do **veículo;** |
| `art181_cpt_inc11` | Art. 181, caput, XI | … dupla: Infração-grave; Penalidade-multa; Medida administrativa-remoção do **veículo.** | … dupla: Infração-grave; Penalidade-multa; Medida administrativa-remoção do **veículo;** |
| `art181_cpt_inc12` | Art. 181, caput, XII | … pedestres: Infração-grave; Penalidade-multa; Medida administrativa-remoção do **veículo.** | … pedestres: Infração-grave; Penalidade-multa; Medida administrativa-remoção do **veículo;** |
| `art181_cpt_inc13` | Art. 181, caput, XIII | … ponto: Infração-média; Penalidade-multa; Medida administrativa-remoção do **veículo.** | … ponto: Infração-média; Penalidade-multa; Medida administrativa-remoção do **veículo;** |
| `art181_cpt_inc14` | Art. 181, caput, XIV | nos viadutos, pontes e túneis: **Infração-grave:** Penalidade-multa; Medida administrativa-remoção do veículo. / … túneis: Infração-grave: Penalidade-multa; Medida administrativa-remoção do **veículo.** | nos viadutos, pontes e túneis: **Infração-grave;** Penalidade-multa; Medida administrativa-remoção do veículo; / … túneis: Infração-grave; Penalidade-multa; Medida administrativa-remoção do **veículo;** |
| `art181_cpt_inc15` | Art. 181, caput, XV | na contramão de direção: Infração-média; **Penalidade-multa.** | na contramão de direção: Infração-média; **Penalidade-multa;** |
| `art181_cpt_inc16` | Art. 181, caput, XVI | … quilogramas: Infração-grave; Penalidade-multa; Medida administrativa-remoção do **veículo.** | … quilogramas: Infração-grave; Penalidade-multa; Medida administrativa-remoção do **veículo;** |
| `art181_cpt_inc18` | Art. 181, caput, XVIII | … Estacionar): Infração-média; Penalidade-multa; Medida administrativa-remoção do **veículo.** | … Estacionar): Infração-média; Penalidade-multa; Medida administrativa-remoção do **veículo;** |
| `art181_cpt_inc20` | Art. 181, caput, XX | … condição: Infração-gravíssima; Penalidade-multa; Medida administrativa-remoção do **veículo** | … condição: Infração-gravíssima; Penalidade-multa; Medida administrativa-remoção do **veículo.** |
| `art182_cpt_inc1` | Art. 182, caput, I | … do alinhamento da via transversal: Infração-média; **Penalidade-multa.** | … do alinhamento da via transversal: Infração-média; **Penalidade-multa;** |
| `art182_cpt_inc3` | Art. 182, caput, III | … a mais de um metro: Infração-média; **Penalidade-multa.** | … a mais de um metro: Infração-média; **Penalidade-multa;** |
| `art182_cpt_inc4` | Art. 182, caput, IV | … as posições estabelecidas neste Código: Infração-leve; **Penalidade-multa.** | … as posições estabelecidas neste Código: Infração-leve; **Penalidade-multa;** |
| `art182_cpt_inc5` | Art. 182, caput, V | … demais vias dotadas de acostamento: Infração-grave; **Penalidade-multa.** | … demais vias dotadas de acostamento: Infração-grave; **Penalidade-multa;** |
| `art182_cpt_inc6` | Art. 182, caput, VI | … rolamento e marcas de canalização: Infração-leve; **Penalidade-multa.** | … rolamento e marcas de canalização: Infração-leve; **Penalidade-multa;** |
| `art182_cpt_inc7` | Art. 182, caput, VII | … circulação de veículos e pedestres: Infração-média; **Penalidade-multa.** | … circulação de veículos e pedestres: Infração-média; **Penalidade-multa;** |
| `art182_cpt_inc8` | Art. 182, caput, VIII | nos viadutos, pontes e túneis: Infração-média; **Penalidade-multa.** | nos viadutos, pontes e túneis: Infração-média; **Penalidade-multa;** |
| `art182_cpt_inc9` | Art. 182, caput, IX | na contramão de direção: Infração-média; **Penalidade-multa.** | na contramão de direção: Infração-média; **Penalidade-multa;** |
| `art184_cpt_inc1` | Art. 184, caput, I | … lindeiros ou conversões à direita: Infração-leve; **Penalidade-multa.** | … lindeiros ou conversões à direita: Infração-leve; **Penalidade-multa;** |
| `art185_cpt_inc1` | Art. 185, caput, I | … de regulamentação, exceto em situações de **emergência:** | … de regulamentação, exceto em situações de **emergência;** |
| `art186_cpt_inc1` | Art. 186, caput, I | … que transitar em sentido contrário: Infração-grave; **Penalidade-multa.** | … que transitar em sentido contrário: Infração-grave; **Penalidade-multa;** |
| `art187_cpt_inc1` | Art. 187, caput, I | … todos os tipos de veículos: Infração-média; **Penalidade-multa.** | … todos os tipos de veículos: Infração-média; **Penalidade-multa;.** |
| `art195_cpt` | Art. 195, caput | Desobedecer **ás** ordens emanadas da autoridade competente de … | Desobedecer **às** ordens emanadas da autoridade competente de … |
| `art203_cpt_inc4` | Art. 203, caput, IV | … ou qualquer outro impedimento à livre **circulação,** | … ou qualquer outro impedimento à livre **circulação;** |
| `art203_cpt_inc5` | Art. 203, caput, V | … tipo linha dupla contínua ou simples **continua** amarela: Infração-gravíssima; Penalidade-multa (cinco vezes). | … tipo linha dupla contínua ou simples **contínua** amarela: Infração-gravíssima; Penalidade-multa (cinco vezes). |
| `art206_cpt_inc2` | Art. 206, caput, II | nas curvas, aclives, declives, **pontes** viadutos e túneis; | nas curvas, aclives, declives, **pontes,** viadutos e túneis; |
| `art214_cpt_inc3` | Art. 214, caput, III | … de deficiência física, crianças, idosos e **gestantes;** Infração-gravíssima; Penalidade-multa. | … de deficiência física, crianças, idosos e **gestantes:** Infração-gravíssima; Penalidade-multa. |
| `art215_cpt_inc1` | Art. 215, caput, I | em interseção não **sinalizada;** | em interseção não **sinalizada:** |
| `art220_cpt_inc1` | Art. 220, caput, I | quando se aproximar de passeatas, **Aglomerações,** cortejos, préstitos e desfiles: Infração-gravíssima; Penalidade-multa. / … Aglomerações, cortejos, préstitos e desfiles: Infração-gravíssima; **Penalidade-multa.** | quando se aproximar de passeatas, **aglomerações,** cortejos, préstitos e desfiles: Infração-gravíssima; Penalidade-multa; / … aglomerações, cortejos, préstitos e desfiles: Infração-gravíssima; **Penalidade-multa;** |
| `art220_cpt_inc7` | Art. 220, caput, VII | … advertência de obras ou trabalhadores na **pista:** | … advertência de obras ou trabalhadores na **pista;** |
| `art220_cpt_inc13` | Art. 220, caput, XIII | ao ultrapassar **ciclista;** Infração-gravíssima; Penalidade-multa. / ao ultrapassar ciclista; Infração-gravíssima; **Penalidade-multa.** | ao ultrapassar **ciclista:** Infração-gravíssima; Penalidade-multa; / ao ultrapassar ciclista: Infração-gravíssima; **Penalidade-multa;** |
| `art227_cpt_inc1` | Art. 227, caput, I | … pedestre ou a condutores de outros **veículos:** | … pedestre ou a condutores de outros **veículos;** |
| `art228_cpt` | Art. 228, caput | … não sejam autorizados pelo CONTRAN: Infração-grave; **Penalidade-multa.** Medida administrativa-retenção do veículo para regularização. | … não sejam autorizados pelo CONTRAN: Infração-grave; **Penalidade-multa;** Medida administrativa-retenção do veículo para regularização. |
| `art230_cpt_inc6` | Art. 230, caput, VI | … apreensão do veículo; Medida administrativa-remoção do **veículo:** | … apreensão do veículo; Medida administrativa-remoção do **veículo;** |
| `art230_cpt_inc19` | Art. 230, caput, XIX | … chuva: Infração-grave; Penalidade-multa; Medida administrativa-retenção do **veiculo** para regularização; | … chuva: Infração-grave; Penalidade-multa; Medida administrativa-retenção do **veículo** para regularização; |
| `art230_cpt_inc23` | Art. 230, caput, XXIII | … para cumprimento do tempo de descanso **aplicável;** | … para cumprimento do tempo de descanso **aplicável.** |
| `art231_cpt_inc9` | Art. 231, caput, IX | … declive: Infração-média; Penalidade-multa; Medida administrativa-retenção do **veiculo;** | … declive: Infração-média; Penalidade-multa; Medida administrativa-retenção do **veículo;** |
| `art232_cpt` | Art. 232, caput | Conduzir **veiculo** sem os documentos de porte obrigatório … / … Código: Infração-leve; Penalidade-multa; Medida administrativa-retenção do **veiculo** até a apresentação do documento. | Conduzir **veículo** sem os documentos de porte obrigatório … / … Código: Infração-leve; Penalidade-multa; Medida administrativa-retenção do **veículo** até a apresentação do documento. |
| `art233_cpt` | Art. 233, caput | Deixar de efetuar o registro de **veiculo** no prazo de trinta dias, junto … | Deixar de efetuar o registro de **veículo** no prazo de trinta dias, junto … |
| `art251_cpt_inc1` | Art. 251, caput, I | o **pisca-alerta** exceto em imobilizações ou situações de … | o **pisca-alerta,** exceto em imobilizações ou situações de … |
| `art254_cpt_inc6` | Art. 254, caput, VI | desobedecer à sinalização de trânsito **específica:** Infração-leve; Penalidade-multa, em 50% (cinquenta por … | desobedecer à sinalização de trânsito **específica;** Infração-leve; Penalidade-multa, em 50% (cinquenta por … |
| `art260_par4` | Art. 260, § 4º | Quando a infração for cometida com **veiculo** licenciado no exterior, em trânsito no … | Quando a infração for cometida com **veículo** licenciado no exterior, em trânsito no … |
| `art269_cpt` | Art. 269, caput | A autoridade de trânsito ou seus **agentes.** na esfera das competências estabelecidas neste … | A autoridade de trânsito ou seus **agentes,** na esfera das competências estabelecidas neste … |
| `art269_cpt_inc1` | Art. 269, caput, I | retenção do **veiculo;** | retenção do **veículo;** |
| `art270_cpt` | Art. 270, caput | O **veiculo** poderá ser retido nos casos expressos … | O **veículo** poderá ser retido nos casos expressos … |
| `art271_cpt` | Art. 271, caput | O **veiculo** será removido, nos casos previstos neste … | O **veículo** será removido, nos casos previstos neste … |
| `art278_cpt` | Art. 278, caput | … se evadir da fiscalização, não submetendo **veiculo** à pesagem obrigatória nos pontos de … | … se evadir da fiscalização, não submetendo **veículo** à pesagem obrigatória nos pontos de … |
| `art297_cpt` | Art. 297, caput | … mediante depósito judicial em favor da **vitima,** ou seus sucessores, de quantia calculada … | … mediante depósito judicial em favor da **vítima,** ou seus sucessores, de quantia calculada … |
| `art298_cpt_inc4` | Art. 298, caput, IV | … Habilitação de categoria diferente da do **veiculo;** | … Habilitação de categoria diferente da do **veículo;** |
| `art302_cpt` | Art. 302, caput | Praticar homicídio culposo na direção de **veiculo** automotor: Penas-detenção, de dois a quatro … | Praticar homicídio culposo na direção de **veículo** automotor: Penas-detenção, de dois a quatro … |
| `art330_cpt` | Art. 330, caput | … que comprem, vendam ou desmontem veículos, **usados,** ou não, são obrigados a possuir … | … que comprem, vendam ou desmontem veículos, **usados** ou não, são obrigados a possuir … |

</details>

<details>
<summary>Avisos ao ler a página do Planalto (9)</summary>

- parágrafo sem rótulo anexado ao anterior: 3º Os equipamentos fixos ou móveis utilizados na pesagem de veículos serão aferi
- parágrafo sem rótulo anexado ao anterior: .
- parágrafo sem rótulo anexado ao anterior: .
- parágrafo sem rótulo anexado ao anterior: .
- parágrafo sem rótulo anexado ao anterior: 'VI - em desacordo com a autorização especial, expedida pela autoridade competen
- parágrafo sem rótulo anexado ao anterior: Rejeitada
- parágrafo sem rótulo anexado ao anterior: Rejeitada
- id repetido: art312-1_cpt_inc4
- § 5º (art282-1_par5) vigente e sem texto na fonte

</details>
