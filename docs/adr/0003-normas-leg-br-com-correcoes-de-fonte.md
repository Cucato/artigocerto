# normas.leg.br como fonte, com Correções de fonte manuais

O texto das Normas vem da API do normas.leg.br (oficial, CC BY 4.0, com estrutura por Dispositivo), mas em dez/2026 verificamos que a compilação atrasa: o Código Civil ainda trazia os arts. 757 a 802, revogados pela Lei 15.040/2024, e o Estatuto da Pessoa Idosa não tinha as mudanças da Lei 15.163/2025. O Planalto está mais atualizado, mas o HTML dele é heterogêneo (três marcações de texto riscado, âncoras incompletas, sem charset, URL sem padrão derivável da URN) e não escala para as cerca de 29 mil normas da fase 6. Decidimos manter o normas.leg.br como fonte e aplicar, depois da ingestão, um arquivo versionado de Correções de fonte, cada uma com a Norma que causou a mudança, a referência consultada e um teste. Um verificador de divergência contra a página compilada do Planalto aponta candidatos a Correção, mas nunca corrige sozinho, porque o Planalto também tem erros.

## Consequências

- A Citação informa "texto conforme normas.leg.br, consultado em …" e mostra a Correção como Nota de alteração.
- Correções de fonte são dados curados à mão; a lista precisa ser revista quando o verificador apontar divergências ou quando uma medida provisória for convertida ou caducar.
- A versão usada é a compilação vigente (`version == "Current"`) em português. Duas exceções, vistas na ingestão real: algumas Normas não informam o idioma (aceita-se o ausente, com "pt" tendo prioridade e traduções descartadas), e Normas nunca alteradas podem não ter compilação, caso do Decreto 7.962/2013. Para elas o manifesto marca `texto: original`, com a conferência registrada na observação; a ingestão falha se a fonte passar a ter compilação, para nunca citar redação revogada.
