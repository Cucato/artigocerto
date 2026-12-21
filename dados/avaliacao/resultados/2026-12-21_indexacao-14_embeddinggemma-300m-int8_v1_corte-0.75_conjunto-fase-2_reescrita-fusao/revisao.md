# Revisão das Respostas com decisivos

- Execução de 2026-12-21 19:18, LLM qwen3:8b-q4_K_M, prompt base, Indexação 14, corte 0,75
- 25 Perguntas com decisivos, 25 com Resposta para revisar; os vereditos vão em `revisao.yaml`, ao lado.
- Como revisar: docs/conceitos/avaliacao.md, seção 12.

## Onde estavam os decisivos

| Situação | Decisivos |
| --- | ---: |
| Citados | 18 |
| No prompt, sem Citação | 8 |
| Na busca, fora do prompt | 2 |
| Fora da busca | 1 |

## 1. `geladeira-com-defeito-e-o-fabricante`

> Comprei uma geladeira que já veio com defeito e a loja falou que eu tenho que me virar com o fabricante, isso tá certo?

**Resposta:** A Lei do Consumidor prevê que o fornecedor responde pelos vícios do produto [1]. A loja não pode dizer que você se vira com o fabricante [2].

**Citações:** [1] cdc:art18_cpt · [2] cdc:art13_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `cdc:art18_cpt` | 1 | artigo 1 de 9 | sim |

> **`cdc:art18_cpt`:** Os fornecedores de produtos de consumo duráveis ou não duráveis respondem solidariamente pelos vícios de qualidade ou quantidade que os tornem impróprios ou inadequados ao consumo a que se destinam ou lhes diminuam o valor, assim como por aqueles decorrentes da disparidade, com as indicações constantes do recipiente, da embalagem, rotulagem ou mensagem publicitária, respeitadas as variações decorrentes de sua natureza, podendo o consumidor exigir a substituição das partes viciadas.

## 2. `tenis-que-nao-serviu-na-loja`

> Comprei um tênis na loja do shopping, chegou em casa e não serviu, eles são obrigados a trocar, né?

**Resposta:** A Lei de Defesa do Consumidor garante que você pode exigir a substituição do produto, se ele não servir [1]. O prazo para solicitar a troca é de 30 dias, podendo ser renovado uma vez [2].

**Citações:** [1] cdc:art18_cpt · [2] cdc:art18_par1

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `cdc:art49_cpt` | 4 | artigo 4 de 11 | não |

> **`cdc:art49_cpt`:** O consumidor pode desistir do contrato, no prazo de 7 dias a contar de sua assinatura ou do ato de recebimento do produto ou serviço, sempre que a contratação de fornecimento de produtos e serviços ocorrer fora do estabelecimento comercial, especialmente por telefone ou a domicílio.

## 3. `transferido-de-cidade-no-aluguel`

> Quero sair do aluguel antes de acabar o contrato porque a empresa me transferiu pra outra cidade, vou ter que pagar multa?

**Resposta:** A Lei de Locação nº 8.245, de 18 de outubro de 1991, permite que você saia do aluguel antes do fim do contrato se a empresa transferir você para outra cidade [1]. Nesse caso, você não pagará multa, desde que notifique o locador com prazo de, no mínimo, trinta dias antes da saída [2].

**Citações:** [1] inquilinato:art4_par1u · [2] inquilinato:art4_par1u

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `inquilinato:art4_par1u` | 2 | artigo 2 de 10 | sim |

> **`inquilinato:art4_par1u`:** Parágrafo único. O locatário ficará dispensado da multa se a devolução do imóvel decorrer de transferência, pelo seu empregador, privado ou público, para prestar serviços em localidades diversas daquela do início do contrato, e se notificar, por escrito, o locador com prazo de, no mínimo, trinta dias de antecedência.

## 4. `seis-meses-de-deposito`

> O dono do apartamento tá pedindo 6 meses de depósito adiantado pra eu alugar, ele pode fazer isso?

**Resposta:** A Lei de Locação nº 8.245, de 18 de outubro de 1991, diz que o locador não pode exigir o pagamento antecipado do aluguel, salvo nas hipóteses do art. 42 e da locação para temporada [1]. A menos que se trate de uma locação para temporada, o dono do apartamento não pode pedir 6 meses de depósito adiantado [2].

**Citações:** [1] inquilinato:art20_cpt · [2] inquilinato:art50_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `inquilinato:art38_par2` | 18 | cortado pelo orçamento | não |

> **`inquilinato:art38_par2`:** § 2º A caução em dinheiro, que não poderá exceder o equivalente a três meses de aluguel, será depositada em caderneta de poupança, autorizada, pelo Poder Público e por ele regulamentada, revertendo em benefício do locatário todas as vantagens dela decorrentes por ocasião do levantamento da soma respectiva.

## 5. `apagar-meus-dados-da-empresa`

> Posso pedir pra uma empresa apagar tudo que ela tem guardado sobre mim?

**Resposta:** A Lei Geral de Proteção de Dados (LGPD) permite que você solicite a eliminação dos seus dados pessoais, desde que não haja necessidade legal ou regulatória para mantê-los [1]. Você pode pedir que a empresa apague os dados, mas ela pode reter alguns se houver uma finalidade específica autorizada por lei [2].

**Citações:** [1] lgpd:art16_cpt · [2] lgpd:art18_cpt_inc4

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `lgpd:art16_cpt` | 1 | artigo 1 de 6 | sim |

> **`lgpd:art16_cpt`:** Os dados pessoais serão eliminados após o término de seu tratamento, no âmbito e nos limites técnicos das atividades, autorizada a conservação para as seguintes finalidades:

## 6. `divida-do-cartao-do-pai-falecido`

> Meu pai faleceu e deixou um monte de dívida no cartão, eu vou ter que pagar com o meu dinheiro?

**Resposta:** A Lei do Código Civil, art. 1.997, diz que a herança responde pelo pagamento das dívidas do falecido; mas, feita a partilha, só respondem os herdeiros, cada qual em proporção da parte que na herança lhe coube [1].

**Citações:** [1] codigo-civil:art1997_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `codigo-civil:art1792_cpt` | 12 | artigo 12 de 19 | não |

> **`codigo-civil:art1792_cpt`:** O herdeiro não responde por encargos superiores às forças da herança; incumbe-lhe, porém, a prova do excesso, salvo se houver inventário que a escuse, demostrando o valor dos bens herdados.

## 7. `pedi-as-contas-e-o-aviso`

> Pedi as contas no trabalho, sou obrigado a cumprir o aviso ou meu chefe pode descontar do meu acerto?

**Resposta:** A CLT estabelece que, se você for demitido, seu chefe deve dar aviso prévio de 30 dias, podendo ser aumentado conforme o tempo de serviço [1]. Se ele não fizer o aviso, você tem direito ao pagamento dos salários correspondentes ao prazo do aviso, que será integrado ao seu tempo de serviço [2].

**Citações:** [1] aviso-previo:art1_cpt, aviso-previo:art1_par1u · [2] clt:art487_par1

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `clt:art487_par2` | 1 | artigo 1 de 13 | não |

> **`clt:art487_par2`:** § 2º A falta de aviso prévio por parte do empregado, dá ao empregador direito de descontar os salários correspondentes ao prazo respectivo.

## 8. `vender-as-ferias-inteiras`

> Meu chefe quer comprar minhas férias inteiras e eu continuo trabalhando, recebendo em dinheiro, pode fazer assim?

**Resposta:** A Lei do Trabalho prevê que durante as férias, o empregado não pode prestar serviços a outro empregador, salvo se estiver obrigado a fazê-lo em virtude de contrato de trabalho regularmente mantido com aquele [1]. Além disso, o empregado perceberá, durante as férias, a remuneração que lhe for devida na data da sua concessão [2].

**Citações:** [1] clt:art138_cpt · [2] clt:art142_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `clt:art143_cpt` | 1 | artigo 1 de 14 | não |

> **`clt:art143_cpt`:** É facultado ao empregado converter 1/3 (um terço) do período de férias a que tiver direito em abono pecuniário, no valor da remuneração que lhe seria devida nos dias correspondentes.

## 9. `aviso-previo-com-tres-anos-de-empresa`

> Fui mandado embora sem justa causa depois de três anos na empresa. Quantos dias de aviso eles têm que me dar?

**Resposta:** A Lei do Aviso Prévio, em seu art. 1º, diz que o aviso prévio é de 30 dias para quem tem até 1 ano de serviço na empresa [1]. Para você, que tem 3 anos, são acrescidos 3 dias por ano de serviço, totalizando 30 + 3×2 = 36 dias [2].

**Citações:** [1] aviso-previo:art1_cpt · [2] aviso-previo:art1_par1u

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `aviso-previo:art1_par1u` | 2 | artigo 2 de 14 | sim |

> **`aviso-previo:art1_par1u`:** Parágrafo único. Ao aviso prévio previsto neste artigo serão acrescidos 3 (três) dias por ano de serviço prestado na mesma empresa, até o máximo de 60 (sessenta) dias, perfazendo um total de até 90 (noventa) dias.

## 10. `duas-cervejas-e-a-blitz`

> Tomei duas cervejas num aniversário e estou me sentindo ótimo, se a blitz me parar eu só pago a multa e sigo, certo?

**Resposta:** A Lei do Código de Trânsito prevê que dirigir com qualquer concentração de álcool no sangue é infração gravíssima [1]. Se você for parado em blitz, poderá ser multado e ter o direito de dirigir suspenso por 12 meses [2].

**Citações:** [1] codigo-de-transito:art165_cpt, codigo-de-transito:art276_cpt · [2] codigo-de-transito:art165_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `codigo-de-transito:art165_cpt` | 1 | artigo 1 de 10 | sim |
| `codigo-de-transito:art276_cpt` | 5 | artigo 5 de 10 | sim |

> **`codigo-de-transito:art165_cpt`:** Dirigir sob a influência de álcool ou de qualquer outra substância psicoativa que determine dependência:
> Infração - gravíssima;
> Penalidade - multa (dez vezes) e suspensão do direito de dirigir por 12 (doze) meses.
> Medida administrativa - recolhimento do documento de habilitação e retenção do veículo, observado o disposto no § 4º do art. 270 da Lei nº 9.503, de 23 de setembro de 1997 - do Código de Trânsito Brasileiro.
>
> **`codigo-de-transito:art276_cpt`:** Qualquer concentração de álcool por litro de sangue ou por litro de ar alveolar sujeita o condutor às penalidades previstas no art. 165.

## 11. `onibus-de-graca-aos-62`

> Minha mãe tem 62 anos, ela já pode andar de ônibus da cidade de graça?

**Resposta:** A Lei nº 10.741, de 01 de outubro de 2003, garante que pessoas com 65 anos ou mais têm direito a ônibus gratuitos [1]. Como sua mãe tem 62 anos, essa gratuidade não se aplica a ela [2].

**Citações:** [1] estatuto-pessoa-idosa:art39_cpt · [2] estatuto-pessoa-idosa:art39_par3

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `estatuto-pessoa-idosa:art39_cpt` | 1 | artigo 1 de 11 | sim |
| `estatuto-pessoa-idosa:art39_par3` | 1 | artigo 1 de 11 | sim |

> **`estatuto-pessoa-idosa:art39_cpt`:** Aos maiores de 65 (sessenta e cinco) anos fica assegurada a gratuidade dos transportes coletivos públicos urbanos e semi-urbanos, exceto nos serviços seletivos e especiais, quando prestados paralelamente aos serviços regulares.
>
> **`estatuto-pessoa-idosa:art39_par3`:** § 3º No caso das pessoas compreendidas na faixa etária entre 60 (sessenta) e 65 (sessenta e cinco) anos, ficará a critério da legislação local dispor sobre as condições para exercício da gratuidade nos meios de transporte previstos no caput deste artigo.

## 12. `plano-de-saude-aos-70`

> O plano de saúde do meu avô aumentou um absurdo só porque ele fez 70 anos, eles podem fazer isso?

**Resposta:** A Lei de Planos de Saúde nº 9.656, de 03 de junho de 1998, proíbe o aumento das contraprestações pecuniárias para consumidores com mais de sessenta anos de idade, que participarem dos produtos de que tratam o inciso I e o § 1º do art. 1º, ou sucessores, há mais de dez anos [1].

**Citações:** [1] planos-de-saude:art15_par1u

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `estatuto-pessoa-idosa:art15_par3` | 8 | cortado pelo orçamento | não |

> **`estatuto-pessoa-idosa:art15_par3`:** § 3º É vedada a discriminação da pessoa idosa nos planos de saúde pela cobrança de valores diferenciados em razão da idade.

## 13. `bico-noturno-aos-15`

> Meu filho de 15 anos arrumou um bico numa lanchonete das 19h à meia-noite, ele pode trabalhar nesse horário?

**Resposta:** A Lei do Trabalho do Menor, no Decreto-Lei nº 5.452/1943, proíbe o trabalho noturno a menores de 18 anos [1]. O trabalho noturno é considerado o realizado entre as 22h e as 5h [2].

**Citações:** [1] clt:art404_cpt · [2] clt:art404_cpt, clt:art405_par3_ali1

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `clt:art403_cpt` | 7 | artigo 7 de 18 | não |
| `clt:art404_cpt` | 1 | artigo 1 de 18 | sim |

> **`clt:art403_cpt`:** É proibido qualquer trabalho a menores de dezesseis anos de idade, salvo na condição de aprendiz, a partir dos quatorze anos.
>
> **`clt:art404_cpt`:** Ao menor de 18 (dezoito) anos é vedado o trabalho noturno, considerado este o que for executado no período compreendido entre as 22 (vinte e duas) horas e as 5 (cinco) horas.

## 14. `viagem-sozinho-aos-14`

> Meu sobrinho de 14 anos quer ir sozinho de ônibus visitar a avó em outro estado, precisa de alguma autorização?

**Resposta:** A Lei de Proteção à Criança e ao Adolescente nº 8.069, de 13 de julho de 1990, diz que nenhum adolescente menor de 16 anos pode viajar para fora da comarca onde reside desacompanhado dos pais ou responsáveis sem autorização judicial [1]. A Lei de Autorização para Viajar também prevê que, se a viagem for para outro estado, a autorização judicial é obrigatória [2].

**Citações:** [1] eca:art83_cpt · [2] eca:art83_par2

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `eca:art83_cpt` | 1 | artigo 1 de 17 | sim |

> **`eca:art83_cpt`:** Nenhuma criança ou adolescente menor de 16 (dezesseis) anos poderá viajar para fora da comarca onde reside desacompanhado dos pais ou dos responsáveis sem expressa autorização judicial.

## 15. `taxa-extra-para-aluno-autista`

> A escola particular quer cobrar uma taxa extra na matrícula do meu filho autista porque ele vai precisar de acompanhante, pode isso?

**Resposta:** A Lei de Estatuto da Pessoa com Deficiência garante que instituições privadas não podem cobrar valores adicionais por matrícula para atender a necessidades de alunos com deficiência [1]. A Lei do ECA também determina que os pais têm a obrigação de matricular seus filhos na rede regular de ensino [2].

**Citações:** [1] estatuto-pessoa-deficiencia:art28_cpt_inc15, estatuto-pessoa-deficiencia:art28_par1 · [2] eca:art55_cpt

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `estatuto-pessoa-deficiencia:art28_par1` | 1 | artigo 1 de 11 | sim |

> **`estatuto-pessoa-deficiencia:art28_par1`:** § 1º Às instituições privadas, de qualquer nível e modalidade de ensino, aplica-se obrigatoriamente o disposto nos incisos I, II, III, V, VII, VIII, IX, X, XI, XII, XIII, XIV, XV, XVI, XVII e XVIII do caput deste artigo, sendo vedada a cobrança de valores adicionais de qualquer natureza em suas mensalidades, anuidades e matrículas no cumprimento dessas determinações.

## 16. `retirar-a-queixa-do-soco`

> Minha irmã levou um soco do marido e fez BO, mas agora ela quer retirar a queixa, ela consegue?

**Resposta:** A Lei Maria da Penha prevê que a ofendida pode solicitar medidas protetivas de urgência para se proteger do agressor [1]. Se ela quiser retirar a queixa, é necessário que o juiz analise o caso e decida sobre a manutenção ou revogação da medida protetiva [2].

**Citações:** [1] maria-da-penha:art12_cpt · [2] maria-da-penha:art12-3_par1

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `maria-da-penha:art41_cpt` | fora | — | não |

> **`maria-da-penha:art41_cpt`:** Aos crimes praticados com violência doméstica e familiar contra a mulher, independentemente da pena prevista, não se aplica a Lei nº 9.099, de 26 de setembro de 1995.

## 17. `carencia-no-pronto-socorro`

> Contratei o plano mês passado e tive que ir no pronto-socorro, eles podem negar porque ainda tô na carência?

**Resposta:** A Lei nº 9.656, de 03 de junho de 1998, prevê que os casos de emergência e urgência são cobertos independentemente do período de carência [1]. A cobertura dos casos de urgência e emergência é assegurada em até 24 horas após o início do benefício [2].

**Citações:** [1] planos-de-saude:art35-3_cpt_inc3, planos-de-saude:art35-3_cpt_inc2, planos-de-saude:art35-3_cpt_inc1 · [2] planos-de-saude:art12_cpt_inc5_ali3

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `planos-de-saude:art12_cpt_inc5_ali3` | 2 | artigo 2 de 5 | sim |

> **`planos-de-saude:art12_cpt_inc5_ali3`:** c) prazo máximo de vinte e quatro horas para a cobertura dos casos de urgência e emergência;

## 18. `diabetes-antes-do-plano`

> Eu já tinha diabetes antes de contratar o plano de saúde, eles podem se recusar a me aceitar?

**Resposta:** A Lei nº 9.656, de 03 de junho de 1998, proíbe que planos de saúde se recusem a aceitar pessoas com doenças preexistentes [1]. A operadora deve provar que você sabia da condição antes de contratar [2].

**Citações:** [1] planos-de-saude:art11_cpt · [2] planos-de-saude:art11_par1u

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `planos-de-saude:art11_cpt` | 1 | artigo 1 de 6 | sim |

> **`planos-de-saude:art11_cpt`:** É vedada a exclusão de cobertura às doenças e lesões preexistentes à data de contratação dos produtos de que tratam o inciso I e o § 1º do art. 1º desta Lei após vinte e quatro meses de vigência do aludido instrumento contratual, cabendo à respectiva operadora o ônus da prova e da demonstração do conhecimento prévio do consumidor ou beneficiário.

## 19. `fgts-na-justa-causa`

> Fui mandado embora por justa causa, consigo sacar meu fundo de garantia?

**Resposta:** A Lei nº 8.036, de 11 de maio de 1990, permite que você saque o Fundo de Garantia do Tempo de Serviço [1]. O saque pode ser feito em casos como despedida sem justa causa, inclusive a indireta, de culpa recíproca e de força maior [2].

**Citações:** [1] fgts:art20_cpt · [2] fgts:art20_cpt_inc1

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `fgts:art20_cpt_inc1` | 1 | artigo 1 de 6 | sim |

> **`fgts:art20_cpt_inc1`:** I - despedida sem justa causa, inclusive a indireta, de culpa recíproca e de força maior;

## 20. `espera-para-cancelar-a-internet`

> Fiquei 40 minutos esperando no telefone pra cancelar minha internet, existe um tempo máximo pra eles me atenderem?

**Resposta:** O Decreto nº 13.135, de 09 de outubro de 2026, estabelece que o tempo máximo de espera para o contato direto com o atendente é de até vinte segundos para, no mínimo, 80% das demandas atendidas [1]. Caso o primeiro atendente não seja o responsável pelo atendimento definitivo, a chamada deverá ser transferida ao setor competente [2].

**Citações:** [1] sac:art15_cpt_inc1 · [2] sac:art15_cpt_inc2

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `sac:art15_par1` | 1 | artigo 1 de 9 | não |

> **`sac:art15_par1`:** § 1º Não se aplica o tempo máximo de espera de que trata o inciso I do caput na hipótese de haver regra específica disciplinada pelas agências ou pelos órgãos reguladores competentes.

## 21. `retencao-antes-de-cancelar`

> A operadora pode me obrigar a falar com o pessoal da retenção antes de deixar eu cancelar?

**Resposta:** O Decreto nº 13.135, de 09 de outubro de 2026, garante que você pode cancelar o serviço ou produto imediatamente, independentemente do adimplemento contratual [1]. O Decreto também prevê que o comprovante do pedido de cancelamento será encaminhado por meio eletrônico [2].

**Citações:** [1] sac:art20_par1_inc2 · [2] sac:art20_par1_inc3

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `sac:art20_par1_inc1` | 1 | artigo 1 de 12 | não |

> **`sac:art20_par1_inc1`:** I – o pedido de cancelamento será recebido e processado pelo SAC e também por todos os meios e canais disponibilizados pelo fornecedor para a contratação, pelo mesmo menu eletrônico ou pela mesma modalidade de atendimento realizado por pessoa humana, conforme o caso, vedada a exigência de acesso a outro menu, atendente ou canal de atendimento;

## 22. `foto-intima-sem-ordem-de-juiz`

> Postaram uma foto íntima minha sem eu deixar, o site é obrigado a tirar do ar mesmo sem ordem de juiz?

**Resposta:** A Lei do Marco Civil da Internet estabelece que o provedor de aplicações de internet é obrigado a remover conteúdo que viole a intimidade de um usuário, após notificação feita pelo próprio ou seu representante legal [1]. A Lei da Criança e do Adolescente prevê que o provedor pode ser responsabilizado criminalmente se não desabilitar o acesso a conteúdo que contenha violência sexual contra criança ou adolescente, mesmo sem ordem judicial [2].

**Citações:** [1] marco-civil:art21_cpt · [2] eca:art241-1_par2

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `marco-civil:art21_cpt` | 1 | artigo 1 de 9 | sim |

> **`marco-civil:art21_cpt`:** O provedor de aplicações de internet que disponibilize conteúdo gerado por terceiros será responsabilizado subsidiariamente pela violação da intimidade decorrente da divulgação, sem autorização de seus participantes, de imagens, de vídeos ou de outros materiais contendo cenas de nudez ou de atos sexuais de caráter privado quando, após o recebimento de notificação pelo participante ou seu representante legal, deixar de promover, de forma diligente, no âmbito e nos limites técnicos do seu serviço, a indisponibilização desse conteúdo.

## 23. `streaming-mais-lento`

> Minha operadora de internet pode deixar o streaming mais lento que o resto pra eu contratar um pacote melhor?

**Resposta:** A Lei Marco Civil da Internet, Lei nº 12.965, de 23 de abril de 2014, determina que a operadora deve tratar todos os dados de forma igual [1]. Ela só pode reduzir a velocidade do streaming se for por motivos técnicos indispensáveis [2].

**Citações:** [1] marco-civil:art9_cpt · [2] marco-civil:art9_par1_inc1

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `marco-civil:art9_cpt` | 1 | artigo 1 de 8 | sim |

> **`marco-civil:art9_cpt`:** O responsável pela transmissão, comutação ou roteamento tem o dever de tratar de forma isonômica quaisquer pacotes de dados, sem distinção por conteúdo, origem e destino, serviço, terminal ou aplicação.

## 24. `casa-unica-e-divida-no-banco`

> Só tenho uma casa, que é onde eu moro, e tô devendo no banco, eles podem tomar minha casa?

**Resposta:** A Lei de Bem de Família nº 8.009, de 29 de março de 1990, diz que o imóvel residencial próprio do casal é impenhorável [1]. Isso significa que o banco não pode tomar sua casa para pagar dívidas, salvo em alguns casos específicos, como se a dívida for do financiamento da casa [2].

**Citações:** [1] bem-de-familia:art1_cpt · [2] bem-de-familia:art3_cpt_inc2

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `bem-de-familia:art3_cpt_inc2` | 4 | artigo 4 de 18 | sim |
| `bem-de-familia:art3_cpt_inc5` | 4 | artigo 4 de 18 | não |

> **`bem-de-familia:art3_cpt_inc2`:** II - pelo titular do crédito decorrente do financiamento destinado à construção ou à aquisição do imóvel, no limite dos créditos e acréscimos constituídos em função do respectivo contrato;
>
> **`bem-de-familia:art3_cpt_inc5`:** V - para execução de hipoteca sobre o imóvel oferecido como garantia real pelo casal ou pela entidade familiar;

## 25. `fiador-do-primo`

> Fui fiador do aluguel do meu primo e ele sumiu sem pagar, podem penhorar a minha casa?

**Resposta:** A Lei do Inquilinato nº 8.245, de 18 de outubro de 1991, permite que o locador exija nova garantia em casos como o falecimento ou falência do fiador [1]. A Lei do Bem de Família nº 8.009, de 29 de março de 1990, garante que o imóvel residencial do casal é impenhorável, salvo em hipóteses específicas, como a fiança concedida em contrato de locação [2].

**Citações:** [1] inquilinato:art40_cpt · [2] bem-de-familia:art3_cpt_inc7

| Decisivo | Na busca | No prompt | Citado |
| --- | ---: | --- | --- |
| `bem-de-familia:art3_cpt_inc7` | 3 | artigo 3 de 11 | sim |

> **`bem-de-familia:art3_cpt_inc7`:** VII - por obrigação decorrente de fiança concedida em contrato de locação.
