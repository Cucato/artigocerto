# O corte de similaridade continua em 0,75, como economia e não como defesa

Na #71 calibramos o `CORTE_DISTANCIA` sobre a Indexação 10 (EmbeddingGemma int8, ADR 0006; chunking v1, ADR 0008; 19 Normas), a mesma configuração que a #74 vai ativar. Foram 53 Perguntas, as 43 do Conjunto da fase 2 e as 11 de fumaça (`furto-de-celular` está nos dois), 42 respondíveis e 11 não respondíveis. A medição teve duas etapas (`docs/conceitos/corte-de-similaridade.md`, seção 6): a simulação de 21 regras sobre as distâncias, sem o LLM, e o `avaliar` completo com o corte de 0,75 e sem corte. A regra de decisão foi escrita antes da simulação e do `avaliar` com o LLM, mas depois de as distâncias existirem (gravadas pela #70): o corte só muda se o candidato não barrar nenhuma respondível **e** garantir uma Recusa correta que o LLM sozinho não garante. Nenhum candidato passou: o corte fica em 0,75.

| Regra | Não respondíveis barradas | Respondíveis barradas |
| --- | ---: | ---: |
| distância do 1º > 0,55 | 6 de 11 | 5 de 42 |
| distância do 1º > 0,60 | 4 de 11 | 1 de 42 (`celular-parado-na-assistencia`) |
| distância do 1º > 0,65, 0,70 ou 0,75 | 3 de 11 (os `fora_do_assunto`) | 0 de 42 |
| diferença 1º–10º < 0,02 | 1 de 11 | 1 de 42 (`sair-do-aluguel-antes`) |
| diferença 1º–10º < 0,04 | 5 de 11 | 8 de 42 |
| distância > 0,55 e diferença < 0,04 | 3 de 11 | 2 de 42 |

| | corte 0,75 | sem corte |
| --- | ---: | ---: |
| Recusa correta, Conjunto (8) | 1,00 | 1,00 |
| Recusa correta, fumaça (4) | 1,00 | 1,00 |
| Recusa indevida, Conjunto (35) | 0,03 | 0,03 |
| Recusa indevida, fumaça (7) | 0,14 | 0,14 |
| Perguntas recusadas antes do LLM | 3 | 0 |
| Recusa e Citações iguais nas Perguntas com o mesmo prompt | 50 de 51 | |

O relatório completo da simulação, com a distribuição por Tipo de pergunta, está em [`dados/avaliacao/resultados/2026-12-17_calibracao-do-corte.md`](../../dados/avaliacao/resultados/2026-12-17_calibracao-do-corte.md); as tabelas do `comparar`, com a linha de base da fase 2 na última coluna, em [`2026-12-17_comparacao-corte-conjunto.md`](../../dados/avaliacao/resultados/2026-12-17_comparacao-corte-conjunto.md) e [`2026-12-17_comparacao-corte-fumaca.md`](../../dados/avaliacao/resultados/2026-12-17_comparacao-corte-fumaca.md). A linha de base é da Indexação 4 e de antes de a #91 mudar os artigos esperados do Conjunto, por isso o `comparar` não a confronta Pergunta por Pergunta; nas métricas de Recusa ela dá os mesmos números.

## Por que nenhum candidato serve

- **O LLM já recusa tudo o que o corte recusaria.** Sem corte, o `qwen3:8b` recusou as 11 não respondíveis, inclusive `bolo-de-cenoura`, `iphone-ou-samsung` e `pao-de-fermentacao-natural`. Com o corte de 0,75, essas três terminam em Recusa em milissegundos; sem ele, em 11 a 14 segundos. O resultado que a pessoa recebe é o mesmo.
- **Um corte mais apertado só acrescenta Recusa indevida.** As não respondíveis que ficam entre 0,455 e 0,610 (manipulação, Norma não ingerida, não federal) o LLM já recusa. Para barrar alguma delas no corte, é preciso barrar uma respondível junto: com 0,60, `celular-parado-na-assistencia`, a 0,620, uma Pergunta com história que o art. 18 do CDC responde.
- **A diferença 1º–10º confunde "o Acervo não tem" com "a busca se perdeu".** O platô mais raso das respondíveis é `sair-do-aluguel-antes` (0,013), em que o artigo esperado só vem em 16º. Qualquer limite que pegue os `fora_do_assunto` pela diferença pega essa Pergunta também. A combinação com a distância herda o defeito.
- **0,65, 0,70 e 0,75 empatam nas 53 Perguntas.** Pela regra escrita antes, fica o número de hoje. A margem também favorece ficar: 0,75 está a 0,13 da respondível mais distante e a 0,013 do `fora_do_assunto` mais próximo. Se um `fora_do_assunto` passar do corte, o LLM ainda recusa, e o custo é tempo. Se uma respondível for barrada, a pessoa perde a Resposta. A margem maior fica do lado do erro mais caro.

## Consequências

- `CORTE_DISTANCIA` continua 0,75, em `resposta/fluxo.py` e na configuração. Nada muda em produção.
- O papel do corte fica registrado: ele é uma **economia** (uma chamada de 10 a 15 segundos ao LLM a menos para o que claramente não é de direito) e uma segunda trava contra Perguntas fora do assunto, não o separador entre respondível e não respondível. A #45 fecha com essa decisão.
- A Recusa das não respondíveis "do assunto" (manipulação, Norma não ingerida, não federal) fica com o LLM e com a trava do servidor. O ponto fraco dela é a Resposta errada com Citação válida, que é a #44; a #73 mede esse caso.
- O `calibrar-corte` fica no código. Ele roda em segundos sobre os resultados do `avaliar` sem corte e deve ser refeito quando o modelo de embedding, o chunking ou o Acervo mudarem, porque as distâncias mudam junto.
- As duas Recusas indevidas (`carencia-do-auxilio-doenca` no Conjunto, `sair-do-aluguel-antes` na fumaça) vêm do LLM, nas duas execuções, e não do corte. Na segunda, a busca põe o artigo esperado em 16º: é a #46.

## Limites da medição

- **Poucas não respondíveis.** São 11, e só 3 `fora_do_assunto`. O vão entre 0,620 e 0,763 é o desta amostra: uma Pergunta respondível mais longa, ou uma fora do assunto que use palavras de direito, pode cair dentro dele.
- **Um só LLM.** A conclusão "o LLM já recusa" vale para o `qwen3:8b-q4_K_M` com o prompt de hoje. Trocar o modelo, ou mudar o prompt na #73, pede refazer a etapa 2.
- **Uma execução por corte.** O ruído do LLM, medido nas 51 Perguntas que têm o mesmo prompt nas duas execuções, mudou as Citações de uma (`geladeira-com-defeito-e-o-fabricante`), sem mudar a Recusa. Uma diferença de uma Pergunta entre dois cortes não seria distinguível desse ruído.
- **Latência.** As medidas de LLM das duas execuções diferem em até 7 segundos no p95 sem que o prompt mude: a máquina não estava dedicada.
