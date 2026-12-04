export type Recusa = {
  tipo: 'recusa'
  mensagem: string
  link_acervo: string
}

export async function perguntar(pergunta: string): Promise<Recusa> {
  const retorno = await fetch('/api/perguntas', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ pergunta }),
  })
  if (!retorno.ok) {
    throw new Error(`A API respondeu ${retorno.status}`)
  }
  return (await retorno.json()) as Recusa
}
