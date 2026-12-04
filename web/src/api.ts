export type Recusa = {
  tipo: 'recusa'
  mensagem: string
  link_acervo: string
}

export type ResultadoPergunta = Recusa

export async function perguntar(pergunta: string): Promise<ResultadoPergunta> {
  const resposta = await fetch('/api/perguntas', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ pergunta }),
  })
  if (!resposta.ok) {
    throw new Error(`A API respondeu ${resposta.status}`)
  }
  return (await resposta.json()) as ResultadoPergunta
}
