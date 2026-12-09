# Chunking

Leitura para a issue #5. O código que você vai escrever é `dividir_em_trechos` em `api/src/artigocerto/busca/chunking.py`: recebe um artigo (com seus Dispositivos vigentes) e devolve os Trechos que vão para a busca.

## 1. Por que dividir

A busca compara a Pergunta com cada **Trecho** (glossário). O tamanho do Trecho muda o que o vetor representa:

- **Grande demais dilui.** O vetor de um texto é uma espécie de média do sentido. Um artigo com 20 assuntos vira um vetor "perto de tudo e longe de cada um". A Pergunta sobre um dos 20 assuntos não o encontra.
- **Pequeno demais perde o sentido.** O inciso "IV - prevalecer-se da fraqueza ou ignorância do consumidor…" (art. 39 do CDC) sozinho não diz que isso é uma **prática abusiva vedada**. Quem diz é o caput: "É vedado ao fornecedor… dentre outras práticas abusivas:".

O chunking v1 (decidido na entrevista de design, Q12) equilibra os dois.

## 2. O chunking v1

1. **Um Trecho por artigo** (caput, parágrafos, incisos e alíneas vigentes). O artigo é a unidade da Citação, então é a unidade natural da busca.
2. **Artigos longos viram janelas.** Acima de `limite_artigo` (800 tokens), o artigo é cortado em janelas de Dispositivos consecutivos de cerca de `tamanho_janela` (400 tokens), **cada uma começando pelo caput**. O caput repetido é a sobreposição que mantém o sentido.
3. **Nunca cortar um Dispositivo.** Um inciso com suas alíneas é indivisível: a alínea "a)" sem o inciso perde o sentido do mesmo jeito que o inciso sem o caput. Pelo mesmo motivo, um parágrafo leva junto os incisos que ele introduz (o § 1º do art. 52 da LGPD, com 11 incisos). A janela é repartida em **unidades**: cada inciso do caput e cada parágrafo, com tudo o que vem abaixo dele.
4. **Cabeçalho de contexto** no começo do texto: Norma › hierarquia › artigo. Ele ajuda a busca a casar "lei do consumidor" ou "contrato" mesmo quando o artigo não usa essas palavras.
5. **Cada Trecho informa os Dispositivos que cobre** (`id_local`). É isso que permite validar as Citações: o LLM só pode citar Dispositivos que estavam nos Trechos recuperados. O `indexar` rejeita Trecho vazio ou que aponte Dispositivo de outro artigo.

O que entra: só Dispositivos **vigentes**, já sem as Notas de alteração (o parser separou). O `ArtigoParaChunking` já chega filtrado e em ordem de leitura, começando pelo caput.

## 3. Tokens, não caracteres

Os limites são em **tokens do tokenizer do modelo de embedding**, porque é o que o modelo enxerga (e ele corta tudo depois de 2.048 tokens). `contar_tokens` é passado como parâmetro: no `indexar` é `Embedder.contar_tokens`; nos seus testes, pode ser uma função simples (contar palavras, por exemplo), o que deixa os testes rápidos e previsíveis.

## 4. Números reais do CDC

Tamanho dos 118 artigos vigentes do CDC, em tokens do EmbeddingGemma:

| | tokens |
|---|---|
| mediana | 93 |
| maior (art. 51, cláusulas abusivas) | 626 |
| art. 104-A (superendividamento) | 558 |
| art. 18 (vício do produto) | 512 |
| menor (art. 119, "Revogam-se as disposições em contrário.") | 10 |

**Nenhum artigo do CDC passa de 800 tokens.** A tabela mede só o texto dos Dispositivos; o Trecho de verdade leva também o cabeçalho e os rótulos ("I -", "§ 1º"), e é ele que entra na conta. Com isso o art. 51 vai a 773 tokens, perto do limite, e a mediana dos Trechos do CDC fica em 165.

No resto do Acervo da fase 1 o ramo das janelas já roda: na primeira Indexação, os arts. 5º, 52 e 55-J da LGPD e o art. 23 da Lei do Inquilinato viraram de 3 a 5 janelas cada. Ele importa de verdade com a CF na fase 2 (o art. 5º tem cerca de 13,5 mil caracteres).

## 5. Como saber se ficou bom

Não dá para saber olhando: é para isso que existe o Conjunto de avaliação. Na fase 2, o chunking v1 é comparado com uma **linha de base ingênua** (pedaços de tamanho fixo, por exemplo 1.000 caracteres com sobreposição de 200) e com variações (com e sem cabeçalho, limites diferentes), medindo o recall@5. A estratégia e os parâmetros ficam registrados na Indexação, então dá para ter as duas lado a lado no banco.

## 6. O que observar enquanto implementa

- Artigo só com caput.
- Artigo que cabe inteiro (o caso de quase todo o CDC).
- Artigo longo: toda janela começa pelo caput? Algum Dispositivo ficou de fora, ou em duas janelas?
- Um inciso com alíneas que, sozinho, já passa de `tamanho_janela`.
- O cabeçalho entra na conta de tokens?

## 7. Para conseguir explicar numa entrevista

- Por que Trechos grandes diluem e pequenos perdem o sentido?
- Por que repetir o caput em vez de usar sobreposição de N caracteres?
- Por que limites em tokens do modelo de embedding, e não em caracteres?
- Para que serve o cabeçalho de contexto?
- Por que o Trecho precisa saber quais Dispositivos cobre?
