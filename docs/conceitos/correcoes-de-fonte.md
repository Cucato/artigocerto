# Correções de fonte

Leitura para a issue #61. O código é `aplicar_correcoes` em `api/src/artigocerto/normas/correcoes.py`, chamado pelo `carregar`, e os dados ficam em `dados/correcoes.yaml`. Leia antes o ADR 0003.

## 1. O problema: a fonte oficial atrasa e erra

O texto das Normas vem do normas.leg.br, e o snapshot guarda exatamente o que a fonte entregou. Em dez/2026, comparando com o Planalto, apareceram três tipos de problema:

- **Atraso.** A Lei 15.040/2024, em vigor desde dezembro de 2025, revogou os arts. 757 a 802 do Código Civil, o contrato de seguro. A fonte ainda os traz como vigentes. Sem correção, uma Pergunta sobre seguro de carro receberia uma Resposta citando artigos revogados há um ano. No Estatuto da Pessoa Idosa, a Lei 15.163/2025 aumentou as penas do art. 99 e reescreveu o art. 94, e a fonte não tem nada disso.
- **Erro de texto.** No Código Civil, o art. 1.783-A, § 10, vem com "condicionado aÌ manifestação", com o acento corrompido. O art. 1.510-D diz "essa ordem", onde a Lei 13.465/2017 diz "nessa ordem".
- **Erro de estrutura.** O ECA, no art. 260-E, tem dois incisos "II", onde a lei diz II e III.

A fonte não muda na hora em que a gente quer, e o Planalto, que está mais atualizado, também tem erros (ADR 0003). Por isso a correção é **curada à mão**, uma a uma, com a referência consultada.

## 2. A ideia: uma camada por cima do snapshot

O snapshot continua sendo a fonte, sem nenhum ajuste. As Correções ficam num arquivo separado e versionado, `dados/correcoes.yaml`, e entram no banco no `carregar`:

```text
normas.leg.br ──ingerir──▶ snapshot (texto da fonte, intocado)
                                │
dados/correcoes.yaml ───────────┤
                                ▼
                     carregar: snapshot + Correções ──▶ banco
```

Separar as duas coisas tem três vantagens:

- **O diff do snapshot continua honesto.** Quando a fonte muda, o diff mostra o que a fonte mudou, e não o que a gente mudou.
- **Toda Correção tem dono e motivo.** O arquivo diz o que foi corrigido, por qual Norma, onde foi conferido e quando.
- **Dá para saber quando uma Correção deixa de ser necessária.** Se a fonte passar a trazer o texto corrigido, um teste falha e avisa que a Correção pode sair.

## 3. O que cada Correção tem

Uma Correção corrige um Dispositivo. O exemplo é o art. 99, § 1º, do Estatuto da Pessoa Idosa:

```yaml
- norma: estatuto-pessoa-idosa
  dispositivo: art99_par1
  texto: |-
    Se do fato resulta lesão corporal de natureza grave:
    Pena - reclusão, de 3 (três) a 7 (sete) anos.
  causa: Lei nº 15.163, de 3 de julho de 2025
  nota: Pena com redação dada pela Lei nº 15.163, de 3/7/2025
  referencia: https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2025/lei/l15163.htm
  conferida_em: 2026-12-11
```

- **`norma` e `dispositivo`:** o slug do manifesto e o id local do Dispositivo, como no snapshot. Juntos, formam o id da Correção, `estatuto-pessoa-idosa:art99_par1`, e é ele que a coluna `correcao_ref` de `dispositivo` guarda.
- **O que muda:** `texto`, `situacao` ou `rotulo`, sozinhos ou juntos (ver a seção 4).
- **`causa`:** a Norma que causou a mudança, ou que deu o texto certo, no caso de erro de texto. Quando quem mudou o texto foi o STF, numa ação de inconstitucionalidade, a causa é a decisão (ECA, art. 254: ADI nº 2.404).
- **`nota`:** a Nota de alteração que o cartão da Citação mostra.
- **`referencia`:** onde a Correção foi conferida. Prefira o texto da lei que causou a mudança, e não a página compilada.
- **`conferida_em`:** a data da conferência.
- **`observacao`:** opcional, para o que não cabe nos outros campos.

## 4. Os tipos de Correção

| Tipo | Campos | Exemplo no Acervo |
| --- | --- | --- |
| Texto | `texto` | Estatuto da Pessoa Idosa, art. 99, caput e §§ 1º e 2º (penas novas) |
| Situação | `situacao: revogado` | Código Civil, art. 206, § 1º, II (Lei 15.040/2024) |
| Faixa de artigos | `situacao: revogado` e `ate` | Código Civil, arts. 757 a 802 (Lei 15.040/2024) |
| Inclusão | `incluir_depois_de`, `tipo`, `rotulo` e `texto` | Estatuto da Pessoa Idosa, art. 94, parágrafo único (Lei 15.163/2025) |
| Renumeração | `id_novo` e `rotulo` | ECA, art. 260-E, segundo inciso II vira III |

As regras de cada tipo:

- **Texto.** O texto corrigido é sempre Texto vigente, então o Dispositivo fica vigente, mesmo que a fonte o dê como revogado. É o caso do art. 44, IV, do Código Civil: a fonte diz que a Lei 14.382/2022 revogou o inciso IV, mas ela revogou o VI, e as organizações religiosas continuam no inciso IV.
- **Situação revogada ou vetada.** Vale para o Dispositivo e tudo o que está dentro dele: revogar o art. 206, § 1º, II, revoga junto as alíneas a e b. O texto vigente fica vazio, como a fonte faz com os Dispositivos revogados. Revogados não entram na Indexação, então saem da busca no próximo `indexar`.
- **Faixa de artigos.** `dispositivo: art757` e `ate: art802` pegam todos os artigos entre os dois, na ordem do snapshot, inclusive artigos com letra, se houver. Só vale para revogação: escrever 46 Correções iguais esconderia o que importa.
- **Inclusão.** Para o Dispositivo que a fonte não tem. O pai e o artigo saem do próprio id (`art94_par1u` fica dentro de `art94`), e o contexto é o do Dispositivo de `incluir_depois_de`. Ele entra logo depois desse Dispositivo, e a `ordem` dos seguintes anda uma casa.
- **Renumeração.** Troca o id e o rótulo, e os Dispositivos de dentro trocam junto: `art260-5_cpt_inc2_dup2_ali1` vira `art260-5_cpt_inc3_ali1`.

Depois de aplicar as Correções, a Situação de cada artigo é recalculada, com a mesma regra dos parsers: o artigo é vigente se algum Dispositivo dele for.

## 5. Quando a Correção deixa de ser necessária

Cada Correção sabe dizer se a fonte já traz o que ela corrige:

| Tipo | A fonte já traz quando… |
| --- | --- |
| Texto, Situação ou rótulo | todos os campos corrigidos já são iguais na fonte |
| Faixa de artigos | todos os artigos da faixa já têm a Situação corrigida |
| Inclusão | a fonte já tem um Dispositivo com aquele id |
| Renumeração | a fonte já tem o id novo e não tem mais o antigo |

Isso aparece em dois lugares:

- **No teste.** `test_correcoes.py` roda um caso por Correção de `dados/correcoes.yaml` contra o snapshot versionado. Quando alguém reingere e a fonte passou a trazer o texto corrigido, o caso daquela Correção falha, com o id dela no nome do teste. A Correção sai do arquivo, e a Nota de alteração da própria fonte passa a aparecer no cartão.
- **No `carregar`.** A Correção que a fonte já traz é pulada, com aviso. Uma Correção que aponta para um Dispositivo ou uma Norma que não existe é erro, e nada é carregado: ela foi escrita errada, ou a fonte mudou a estrutura e a Correção precisa ser revista. O arquivo também é obrigatório: sem ele, o banco receberia os erros conhecidos da fonte sem aviso nenhum. Sem Correções, o arquivo diz `correcoes: []`.

Um caso de borda que nenhum dos dois pega: a fonte muda o Dispositivo **de outro jeito**, por exemplo com uma lei ainda mais nova. A Correção continuaria sobrescrevendo com o texto antigo. Quem pega isso é o verificador de Divergência (seção 9), que compara o Acervo, já com as Correções, com o Planalto. Por isso a data da conferência importa: ela diz quão velha é a Correção.

## 6. No banco e no cartão

- A tabela `correcao` guarda cada Correção aplicada: id, Norma, nota, causa, referência e data.
- `dispositivo.correcao_ref` aponta para ela. Na faixa e na revogação, todos os Dispositivos atingidos apontam para a mesma Correção. Na renumeração, só o Dispositivo renumerado.
- O cartão da Citação mostra a Correção como mais uma Nota de alteração do Dispositivo, depois das notas da fonte: "Pena com redação dada pela Lei nº 15.163, de 3/7/2025 (Correção de fonte do ArtigoCerto, conferida em 11/12/2026)". Assim a pessoa vê que o texto não é o da fonte, qual Norma causou a mudança e quando isso foi conferido.

O `carregar` compara o texto e a Situação já corrigidos com o que está no banco. Por isso, na primeira carga com uma Correção nova, ele avisa que a Indexação ficou desatualizada, e um `indexar` resolve. Nas cargas seguintes, nada muda.

## 7. O que ficou de fora, e por quê

Algumas candidatas da #60 não viraram Correção (a lista está na descrição do PR da #61). A mais importante é a dos arts. 1.768 a 1.772 do Código Civil. O CPC (Lei 13.105/2015) os revogou, mas a revogação só valeu em março de 2016. Antes disso, o Estatuto da Pessoa com Deficiência (Lei 13.146/2015), em vigor desde janeiro de 2016, deu nova redação a eles. O Planalto os dá como revogados. A fonte os dá como reincluídos. Isso não é atraso nem erro de digitação: é uma disputa de interpretação, e por isso fica para o Luan decidir.

## 8. O que observar

- Nunca edite o snapshot à mão: a próxima ingestão apagaria a edição, sem deixar rastro.
- Toda Correção nova precisa de `causa`, `referencia` e `conferida_em`, e o teste da seção 5 passa a cobri-la sozinho.
- A Correção some do arquivo quando a fonte se corrigir. O teste que falha é o aviso de que é hora de tirá-la.

## 9. O verificador de Divergência: de onde vêm as candidatas

Leitura para a issue #62. O código é `verificar_norma` e `comparar`, em `api/src/artigocerto/normas/verificador.py`, e a leitura do Planalto fica em `normas/planalto.py`. O comando é o `verificar`, e o relatório vai para `dados/divergencias.md`.

As Correções das seções anteriores foram achadas à mão, comparando artigo por artigo. O verificador faz essa comparação para as 18 Normas de uma vez e devolve uma lista de **Divergências**: Dispositivos em que o Acervo e a página compilada do Planalto não batem. Cada uma é só uma candidata. Ele não corrige nada, não toca no banco, e quem decide se vira Correção é uma pessoa.

### 9.1 Os dois lados da comparação

- **O Acervo:** o snapshot com as Correções de fonte aplicadas, exatamente o que o `carregar` põe no banco. Por isso uma Correção que o Planalto confirma não aparece como Divergência. No Código Civil, a fonte dá o art. 44, IV, como revogado; a Correção o deixa vigente, o Planalto também, e o art. 44 sai limpo. Ler do snapshot, e não do banco, deixa o comando rodar sem Postgres e sempre sobre a versão do git.
- **O Planalto:** a página do `planalto_url` de cada Norma, lida pelo mesmo parser de HTML do normas.leg.br depois de uma limpeza (9.2). A página fica guardada em `dados/brutos/<slug>/planalto.html`, e o `--sem-rede` compara de novo sem baixar.

### 9.2 A limpeza da página do Planalto

O HTML do Planalto é heterogêneo (ADR 0003). Cada problema abaixo apareceu nas 18 páginas, e cada regra tem um recorte real em `api/tests/fixtures/planalto/`:

| Problema | Exemplo | O que o verificador faz |
| --- | --- | --- |
| Sem charset declarado | Quase tudo em Windows-1252; a Lei Maria da Penha em UTF-16 | Lê o BOM do UTF-16; senão tenta UTF-8 e cai para Windows-1252 |
| Tags mal aninhadas | No CDC, o `<p>` do art. 57 começa com um `</font>` solto | Monta a árvore com o html5lib, como um navegador; o html.parser deixava o artigo fora de qualquer parágrafo |
| Redação revogada riscada | `<strike>`, `<span style="text-decoration: line-through">` | Tira o texto riscado; sobra só a redação vigente |
| `<s>` em volta do ordinal | CDC, art. 8º: `§ 1<s>º</s>` | É enfeite: o "º" fica. Depois de um rótulo riscado (`<strike>§ 3</strike><s>º</s>`), sai junto |
| Remissão em link | Código Civil, art. 968, II: "nos termos da `<a>`Lei Complementar nº 123`</a>`" | Só link entre parênteses é Nota de alteração; a remissão é texto |
| Link solto depois da nota | ECA, art. 100: "(Incluído pela Lei nº 12.010, de 2009) `<a>`Vigência`</a>`" | Sai, para o parser achar a nota no fim |
| Rubrica só em negrito | CLT: "Gorjetas", antes do art. 457 | Vira título; senão grudaria no § 4º |
| Aspas antes do ponto | CDC, art. 110: `coletivo".` | Troca para `coletivo."`; senão a citação engoliria os arts. 111 a 119 |
| Texto todo riscado | `III - <strike>...</strike>;` | O Dispositivo que sobra só com rótulo e pontuação não vige |

O Planalto também derruba a conexão de quem não se apresenta como navegador. O cliente usa `Mozilla/5.0 (compatible; ArtigoCerto/0.1; +URL)`, o costume dos robôs que se identificam, espera 6 s entre páginas e tenta de novo uma conexão derrubada, um 429 ou um 5xx, esperando o dobro a cada vez. Uma página que não vem, ou não pode ser lida, deixa só aquela Norma como "não verificada": as outras seguem, e o relatório sai mesmo assim.

### 9.3 Como dois Dispositivos são comparados

Pelo id do LexML, que o parser de HTML gera igual para as duas páginas (`art49_par1u`). Antes de comparar, o texto passa por uma normalização que tira o que não muda o sentido:

- espaços, quebras de linha e o espaço antes de vírgula e parêntese (`(Lei de Arbitragem) ;`);
- aspas curvas e retas, travessão e hífen (`sub - rogados` e `sub-rogados`);
- `nº`, `n°`, `n.º` e `no 123`; ordinais como `1o`, `1 o` e `1°`, mas nunca o "o" de "ou";
- trema (`cinqüenta`), reticências e as linhas só com notas entre parênteses ("(Rejeitada)").

Depois disso, cada Dispositivo cai num tipo:

| Tipo | Quando | Exemplo real |
| --- | --- | --- |
| Texto | Os dois vigentes, com palavras diferentes | Lei do Inquilinato, art. 5º, parágrafo único: "missão" na fonte, "imissão" no Planalto |
| Só forma | As mesmas palavras, sem acento, maiúscula e pontuação | Estatuto da Pessoa Idosa, art. 32: "database" e "data-base" |
| Situação | Vigente de um lado, revogado ou vetado do outro | Código de Trânsito, art. 13, § 4º, I: vigente na fonte, dentro de um § 4º vetado |
| Numeração | O mesmo texto, no mesmo artigo, com outro rótulo | Código Civil, art. 228: parágrafo único na fonte, § 1º no Planalto |
| Só no Acervo, só no Planalto | Vigente de um lado, sem o id do outro | Quase sempre um parágrafo que o parser leu errado numa das páginas |

Dois casos de borda:

- **O que não vige dos dois lados não é Divergência**, mesmo que um diga revogado e o outro vetado. E o que só existe de um lado, sem vigência, também não: o Planalto guarda muita coisa riscada que o Acervo nem tem.
- **O mesmo texto com outro id é o mesmo Dispositivo.** No Código Civil, a fonte manteve o id `art44_par1u` para o que hoje é o § 1º. Sem parear pelo texto, isso viraria duas Divergências falsas (só no Acervo e só no Planalto). Pareado, só é Divergência se o rótulo também mudou.

A Divergência num Dispositivo que já tem Correção traz o id da Correção: o Planalto discordar de uma Correção é sinal de que ela envelheceu.

### 9.4 Como ler o relatório

O relatório mostra, para texto e forma, só os pedaços que mudam, com seis palavras em volta e a diferença em negrito; `‸` marca o lugar de uma palavra que só o outro lado tem. As de forma ficam recolhidas, porque quase nunca mudam o sentido.

Falso positivo é esperado. Os mais comuns na primeira execução:

- **Erro do Planalto:** "O O art. 21" no Estatuto da Pessoa Idosa, "Art.. 177" na CLT (o parser não reconhece o artigo, e os seguintes viram "só no Acervo").
- **Inconstitucionalidade só como "Vide ADI":** na CLT, o art. 790-B e o art. 235-C, § 9º, foram declarados inconstitucionais pelo STF. A fonte os dá como revogados; o Planalto mantém o texto, com a ADI só numa nota.
- **Redações antigas não riscadas:** a Lei de Benefícios tem dois incisos VI no art. 11, § 8º, e só um é vigente.

Por isso a lista é de candidatas. Uma Divergência vira Correção de fonte só depois de conferida na lei que causou a mudança, como manda a seção 3.

## 10. Da candidata à Correção: a conferência

Leitura para a issue #89, que triou as candidatas da primeira execução do verificador. Nenhum código de produção mudou: só os dados (`dados/correcoes.yaml`, o relatório regenerado e as observações do manifesto) e um teste. O que vale registrar é **como** cada candidata foi decidida, porque a mesma pergunta volta a cada execução.

### 10.1 Onde conferir

A pergunta é sempre "qual é o texto oficial?", e a resposta vem de um destes, nesta ordem:

1. **A lei que causou a mudança**, no Planalto. Para "a fonte está atrás de uma lei nova", é ela que diz o texto: a Lei 15.171/2025 reescreveu o caput e o § 1º do art. 10-A da Lei dos Planos de Saúde.
2. **O Diário Oficial (DOU)**, quando houve retificação ou quando há motivo para desconfiar da página compilada, como no Código de Trânsito (10.3). As páginas de 1990 em diante estão em `pesquisa.in.gov.br`, e o link de cada página vai na `referencia`.
3. **A página compilada do Planalto**, para confirmar que nada mudou depois. Num erro de digitação no texto original, sem retificação, ela basta quando só uma das leituras faz sentido: "missão" por "imissão", no Inquilinato.

O Planalto compilado sozinho não basta quando as duas leituras fazem sentido: ele também erra (seção 9.4).

### 10.2 Casos em que o verificador apontou e a fonte estava certa

- **MP convertida só em parte.** A MP 1.113/2022 mudou o art. 126, I, da Lei de Benefícios e criou o art. 126-A. A Lei 14.441/2022, que converteu a MP, não repetiu nenhum dos dois. O Planalto riscou o art. 126-A, mas esqueceu a redação da MP no art. 126, I. A fonte, com o texto anterior, está certa.
- **Retificação no DOU.** No FGTS, art. 7º, IX, a fonte diz "cotas vinculadas" e o Planalto, "contas vinculadas". A retificação da Lei 11.491/2007 no DOU de 16/8/2007 diz "cotas vinculadas" nos dois lados ("onde se lê" e "leia-se"). O texto oficial é o da fonte, mesmo que "contas" pareça o que o legislador quis dizer. Correção de fonte segue o texto oficial, e não o que a gente acha que ele deveria dizer.
- **Redação nova que o Planalto não riscou.** No Código de Trânsito, art. 312-A, IV, a fonte já tem "sinistros de trânsito", da Lei 14.599/2023. O Planalto mostra as duas redações, e o verificador compara com a antiga.
- **Erro de digitação do Planalto** (#95). No CDC, art. 54, § 2º, o Planalto diz "desde que **a** alternativa"; no ECA, art. 196, "vista dos autos **do** Ministério Público". A publicação original no DOU (12/9/1990 e 16/7/1990) traz o texto da fonte, "desde que alternativa" e "ao Ministério Público", e as retificações das duas leis não mexem nesses trechos. No CDC, as duas leituras fazem sentido, e é por isso que a página compilada sozinha não bastava: só o DOU diz qual é a oficial.

### 10.3 Um padrão: a fonte do Código de Trânsito é um OCR

Os erros do Código de Trânsito não são aleatórios. "tornar" vira "tomar", "retorno" vira "retomo", "com" vira "corri": é o "rn" lido como "m", e o "m" lido como "rn", típicos de OCR. A camada de texto do próprio DOU de 24/9/1997, que é uma digitalização, tem os mesmos erros. Por isso cada um foi conferido na imagem da página do DOU, e não na camada de texto. O § 4º do art. 13 é o mesmo caso: a publicação de 24/9/1997 saiu com defeito e trazia os incisos I a IV dentro de um parágrafo vetado; a retificação do dia seguinte os vetou.

### 10.4 Um texto por Dispositivo, mesmo com dezenas de erros

O mecanismo continua o da seção 3: cada Correção traz o texto inteiro do Dispositivo, e não só a palavra trocada. Para 43 erros de digitação no Código de Trânsito, isso deixa o arquivo longo. A alternativa, uma Correção do tipo "troque X por Y", seria mais curta, mas teria dois problemas: ela não sabe dizer quando a fonte "já traz" o texto certo se a fonte mudar o Dispositivo de outro jeito, e o texto que vai para o banco deixa de estar escrito em algum lugar. Com o texto inteiro, o que a pessoa lê no cartão é exatamente o que está no arquivo.

### 10.5 O que ficou de fora de propósito

- **Erros só de acento** ("veiculo", "Policia", "ás"): o verificador os dá como "só forma". Não mudam o sentido nem a busca, e corrigir cada um seria mais uma Correção com o texto inteiro. Ficaram, com uma exceção: o art. 126, § 1º, do Código de Trânsito, em que "e" por "é" tira o verbo da frase.
- **Pontuação, só quando muda a leitura** (#95). Entre os "só forma" do Código de Trânsito, cinco mexem no sentido e viraram Correção: a vírgula que falta em "a ordem, incolumidade das pessoas" (art. 20, II), que separa duas coisas a preservar; a vírgula que parte a locução "de, imediato" (art. 127, parágrafo único); o traço que falta em "Medida administrativa - recolhimento" (art. 176, V); e o ponto no meio da frase em "nas ilhas. refúgios" (art. 181, VIII) e em "seus agentes. na esfera" (art. 269). Nos dois últimos, o OCR leu vírgula como ponto, e é fácil entender por quê: na imagem do DOU, os dois sinais quase não se distinguem. Vale a leitura em que a frase continua, porque a palavra seguinte vem em minúscula. Os outros "só forma" continuam de fora.
- **Disputa de interpretação** (arts. 1.768 a 1.772 do Código Civil): continua com o Luan (seção 7).
