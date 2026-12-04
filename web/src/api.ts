export type Recusa = {
  tipo: 'recusa'
  mensagem: string
  link_acervo: string
}

export type NormaDoAcervo = {
  urn: string
  tipo: string
  nome_oficial: string
  apelido: string
  consultada_em: string
  link: string
}

async function lerJson<T>(retorno: Response): Promise<T> {
  if (!retorno.ok) {
    throw new Error(`A API respondeu ${retorno.status}`)
  }
  return (await retorno.json()) as T
}

export async function perguntar(pergunta: string): Promise<Recusa> {
  const retorno = await fetch('/api/perguntas', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ pergunta }),
  })
  return lerJson<Recusa>(retorno)
}

export async function listarAcervo(): Promise<NormaDoAcervo[]> {
  return lerJson<NormaDoAcervo[]>(await fetch('/api/normas'))
}
