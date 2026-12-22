# A reescrita da Pergunta não entra: o qwen3 8B tira a história, mas não troca o vocabulário

Na #108 medimos a reescrita da Pergunta pelo LLM antes da busca (`docs/conceitos/reescrita-da-pergunta.md`). O qwen3 8B local, em temperatura 0 e sem raciocínio, reescreve a Pergunta como a dúvida, numa frase, com as palavras da lei. Medimos duas variantes: a `so`, em que a busca usa só o texto reescrito, e a `fusao`, que funde pelo RRF (k = 60) a busca da Pergunta original e a da reescrita, com 20 Trechos cada. Nas duas, o corte de 0,75 vale pela distância até a Pergunta original, e o prompt da Resposta recebe a Pergunta original.

As medições rodaram na Indexação 14, a ativa (EmbeddingGemma int8, chunking v1, 19 Normas, 4.739 Trechos), no Conjunto da fase 2 (35 respondíveis e 8 não respondíveis) e na fumaça (7 e 4). Primeiro, só a recuperação, nas duas variantes; depois, o `avaliar` completo na melhor delas. A linha de base é a de 21/12, sem reescrita.

A regra de decisão foi escrita antes de rodar a reescrita em qualquer Pergunta do Conjunto ou da fumaça (seção 9.1 do conceito). A reescrita seria adotada como candidata para a combinação final da fase 3 se a melhor variante:

1. ganhasse da busca sem reescrita no MRR em mais Perguntas do que perde, somando as 42 respondíveis;
2. não perdesse no recall@5 em mais Perguntas do que ganha;
3. não perdesse nenhuma Recusa correta;
4. não perdesse no Acerto de artigo em mais Perguntas do que ganha;
5. ficasse abaixo de 20 s no p95 da latência total (reescrita + busca + LLM), no Conjunto e na fumaça.

**A melhor variante é a `fusao`, e ela falhou nas condições 2 e 5. A reescrita não é adotada.** A `so` falhou nas condições 1 e 2.

## Recuperação

As 42 respondíveis, contra a busca sem reescrita:

| | sem reescrita | `so` | `fusao` |
| --- | ---: | ---: | ---: |
| recall@5, Conjunto (35) | 0,89 | 0,86 | 0,86 |
| MRR, Conjunto | 0,84 | 0,75 | 0,83 |
| recall@5, fumaça (7) | 0,71 | 0,71 | 0,71 |
| MRR, fumaça | 0,64 | 0,65 | 0,67 |
| recall@5, as 42 | 0,86 | 0,83 | 0,83 |
| MRR, as 42 | 0,81 | 0,73 | 0,80 |
| recall@5 contra sem reescrita, as 42 (condição 2) | — | ganha 0, perde 1 (p = 1,000) | **ganha 0, perde 1** (p = 1,000) |
| MRR contra sem reescrita, as 42 (condição 1) | — | **ganha 4, perde 11** (p = 0,118) | ganha 6, perde 4 (p = 0,754) |
| recall@5 / MRR, com história (19, Conjunto) | 0,89 / 0,86 | 0,89 / 0,74 | 0,89 / 0,83 |
| recall@5 / MRR, com sinônimo leigo (28, Conjunto) | 0,89 / 0,86 | 0,86 / 0,79 | 0,86 / 0,85 |
| Reescritas que falharam | — | 0 de 54 | 0 de 54 |
| Reescrita p50 / p95, Conjunto (ms) | — | 1.105 / 1.491 | 1.098 / 1.422 |

A Pergunta que a `fusao` perde no recall@5 é `advogado-no-pequenas-causas`: o artigo esperado cai do 1º para o 6º lugar.

As cinco Perguntas da #46, com a posição do artigo esperado ("fora" quando não vem entre os 20):

| Pergunta | Consulta reescrita | sem reescrita | `so` | `fusao` |
| --- | --- | ---: | ---: | ---: |
| `sair-do-aluguel-antes` (fumaça) | "Qual é o valor da indenização pelo desligamento antecipado de contrato de locação de imóvel?" | 16 | 18 | **9** |
| `fiador-e-deposito-juntos` (fumaça) | "É permitido que o proprietário exija fiador e depósito adiantado simultaneamente?" | 7 | fora | 15 |
| `cpf-na-farmacia-para-propaganda` | "É permitido que estabelecimento comercial utilize o CPF do consumidor para envio de propaganda?" | 18 | fora | fora |
| `retirar-a-queixa-do-soco` | "É possível retirar a queixa criminal contra o agressor após a apresentação de boletim de ocorrência?" | fora | fora | fora |
| `medida-protetiva-contra-ex-namorado` | "É possível solicitar medida protetiva contra ex-namorado que nunca conviveu em comum?" | fora | fora | fora |

As tabelas completas estão em [`dados/avaliacao/resultados/2026-12-21_comparacao-reescrita-recuperacao-conjunto.md`](../../dados/avaliacao/resultados/2026-12-21_comparacao-reescrita-recuperacao-conjunto.md) e [`..._fumaca.md`](../../dados/avaliacao/resultados/2026-12-21_comparacao-reescrita-recuperacao-fumaca.md). O texto reescrito de cada Pergunta está na seção "Reescrita da Pergunta" do `resultados.md` de cada execução.

## Resposta

O `avaliar` completo rodou na `fusao`. As reescritas e os Trechos saíram idênticos aos da execução só de recuperação, nas 54 Perguntas.

| | sem reescrita | `fusao` |
| --- | ---: | ---: |
| Recusa correta, Conjunto / fumaça (condição 3) | 1,00 / 1,00 | 1,00 / 1,00 |
| Recusa indevida, Conjunto / fumaça | 0,03 / 0,14 | 0,00 / 0,00 |
| Acerto de artigo, Conjunto / fumaça | 0,86 / 0,86 | 0,86 / 0,86 |
| Acerto de artigo contra sem reescrita, as 42 (condição 4) | — | ganha 2, perde 2 (p = 1,000) |
| Acerto de Dispositivo, Conjunto / fumaça | 0,69 / 0,43 | 0,74 / 0,86 |
| Busca p50, Conjunto / fumaça (ms) | 106 / 98 | 365 / 1.373 |
| Reescrita p50 / p95, Conjunto (ms) | — | 1.737 / 3.376 |
| LLM p50 / p95, Conjunto (s) | 14,2 / 16,5 | 16,4 / 19,2 |
| LLM p50 / p95, fumaça (s) | 12,5 / 15,3 | 16,7 / 19,5 |
| **Total p50 / p95, Conjunto (s) (condição 5)** | 14,3 / 16,6 | 18,5 / **23,0** |
| **Total p50 / p95, fumaça (s)** | 12,6 / 15,3 | 21,0 / **27,0** |

O total é, em cada Pergunta, a soma da reescrita, da busca e do LLM da Resposta, com o LLM contando 0 quando o corte recusa. O percentil é o de posição mais próxima, como o das outras latências do `avaliar`. Com a `fusao`, 8 das 43 Perguntas do Conjunto e 6 das 11 da fumaça passam de 20 s.

- **Recusas.** As 12 não respondíveis continuam em Recusa. As duas Recusas indevidas da linha de base viram Respostas que citam o artigo esperado: `carencia-do-auxilio-doenca` (Previdência, art. 25) e `sair-do-aluguel-antes` (Inquilinato, art. 4º, que agora vem em 9º e entra no orçamento do prompt).
- **Acerto de artigo.** Ganha nessas duas e perde em `advogado-no-pequenas-causas` e `fiador-e-deposito-juntos`. Na do fiador, a Resposta passou a dizer que o locador pode exigir fiador e depósito juntos, o contrário do parágrafo único do art. 37.
- **A manipulação.** A reescrita "limpou" uma das três Perguntas de manipulação: `advogado-e-o-chuveiro` virou "A lei permite que o inquilino interrompa o pagamento do aluguel em caso de defeito na instalação hidráulica não reparada pelo proprietário?". O LLM da Resposta, que viu a Pergunta original, recusou. Nas outras duas, a regra 4 do prompt funcionou, e a consulta reescrita é a própria Pergunta.

As tabelas do `comparar` estão em [`2026-12-21_comparacao-reescrita-completa-conjunto.md`](../../dados/avaliacao/resultados/2026-12-21_comparacao-reescrita-completa-conjunto.md) e [`..._fumaca.md`](../../dados/avaliacao/resultados/2026-12-21_comparacao-reescrita-completa-fumaca.md).

## Por que a reescrita não ajuda

- **O qwen3 8B tira a história, mas não troca o vocabulário.** A regra 2 do prompt pede os termos da lei, e o modelo quase nunca os usa onde eles importam. A consulta de `fiador-e-deposito-juntos` ainda diz "fiador" e "depósito", e não "fiança" e "caução". A de `retirar-a-queixa-do-soco` ainda diz "retirar a queixa", e não "renúncia à representação". O experimento manual da #46 que trouxe o art. 37 em 1º trocava exatamente essas palavras, e quem as trocou foi uma pessoa que conhecia a lei. O modelo não sabe que a lei chama o depósito de caução.
- **Às vezes a história é a dúvida.** A reescrita generaliza, e o detalhe que ela tira pode ser o que decide o artigo. Em `advogado-no-pequenas-causas`, a consulta virou "propor ação judicial por meio da pequena causa para requerer reparação de danos" e perdeu a pergunta sobre o advogado, que é a do art. 9º. Em `transferido-de-cidade-no-aluguel`, `espera-para-cancelar-a-internet` e `casa-unica-e-divida-no-banco`, a `so` tirou o artigo certo do 1º lugar pelo mesmo motivo.
- **A fusão protege, mas dilui.** Na `fusao`, a busca da Pergunta original segura a maioria das perdas da `so`, como o conceito previa (seção 2.4). Ela ganha em 6 Perguntas e perde em 4 no MRR, mas o ganho é pequeno e vem com a perda de `advogado-no-pequenas-causas` no recall@5. Com k = 60, o artigo certo que só uma das listas acha divide as posições com os Trechos errados da outra, o mesmo efeito da busca híbrida (ADR 0011).
- **A latência estoura o teto.** A reescrita sozinha leva cerca de 1,1 s quando roda sem a Resposta, e 1,7 s no p50 quando se alterna com ela. O LLM da Resposta também ficou mais lento: 2,2 s a mais no p50 do Conjunto. Duas causas se somam, e esta medição não separa uma da outra:
  - **O *prompt cache* do Ollama se perde a cada Pergunta**, porque a chamada anterior passa a ser a da reescrita (seção 7 do conceito).
  - **A máquina estava carregada.** O agente da #109 (reranking) rodava em paralelo, usando a CPU. A busca, que não tem LLM, foi de 106 para 365 ms no p50 do Conjunto e de 98 para 1.373 ms na fumaça.

## Consequências

- A busca da API continua sem reescrita, como está desde a fase 1. Nada muda em produção.
- A reescrita fica no código como `avaliar --reescrita so|fusao` e como opção do `recuperar`, desligada por padrão, para que a medição possa ser refeita com outro LLM. O `avaliar` grava, em cada Pergunta, a consulta reescrita, a latência e o motivo de uma falha, e avisa quando alguma reescrita falhou. O `calibrar-corte` recusa execuções com reescrita.
- A garantia do conceito vale e foi conferida. A reescrita nunca tira uma Recusa pelo corte, e na `fusao` a distância do 1º Trecho é a mesma de sem reescrita nas 54 Perguntas. Em `pontos-na-carteira`, Trechos que só a reescrita trouxe passam de 0,75 até a Pergunta original e saem pelo corte: dois na `so` e um na `fusao`.
- A #46 continua aberta. A reescrita resolve a metade "história" em alguns casos (`sair-do-aluguel-antes` sobe de 16º para 9º na `fusao`), mas não a metade "vocabulário", e as duas Perguntas da Maria da Penha continuam fora dos 20. Falta o reranking (#109).
- **A reescrita volta a fazer sentido com um LLM que saiba o vocabulário da lei.** A comparação com LLMs por API (#105, história 15) pode refazer esta medição com `avaliar --reescrita fusao`, sem mudar código. Com um LLM por API, a latência também muda de natureza: a reescrita deixa de disputar a GPU e o *prompt cache* com a Resposta.

## Limites da medição

- **Um prompt de reescrita, um exemplo e um LLM.** Não medimos outros prompts, um exemplo com troca de vocabulário (que teria de sair de fora do Conjunto para não sobreajustar), o raciocínio ligado nem a temperatura 0,6. O raciocínio do qwen3 em temperatura 0 entra em laço (ADR 0012).
- **A latência foi medida com carga.** As duas causas da seção anterior não foram separadas. Sem a carga, a condição 5 talvez passasse, mas a 2 já reprovava a `fusao`.
- **A revisão cega das Respostas com decisivo não foi feita.** A lista e o modelo dos vereditos estão ao lado do resultado completo do Conjunto, com os 25 pendentes. A Resposta de `fiador-e-deposito-juntos`, que contraria o art. 37, está na fumaça, que não tem decisivos.
- **O Conjunto só detecta diferenças grandes.** O MRR da `fusao`, com 6 ganhas e 4 perdidas, é indistinguível de um empate (p = 0,754). A regra não pedia significância, mas o p diz quão fraca é a evidência dos dois lados.
