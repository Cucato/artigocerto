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
- **`causa`:** a Norma que causou a mudança, ou que deu o texto certo, no caso de erro de texto.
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

Um caso de borda que nenhum dos dois pega: a fonte muda o Dispositivo **de outro jeito**, por exemplo com uma lei ainda mais nova. A Correção continuaria sobrescrevendo com o texto antigo. Quem pega isso é o verificador de Divergência da #62, que compara o banco com o Planalto. Por isso a data da conferência importa: ela diz quão velha é a Correção.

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
