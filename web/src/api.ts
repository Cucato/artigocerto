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

/** Limite estourado (429) ou verificação anti-robô recusada (403): não é uma Recusa. */
export type Bloqueio = {
  tipo: 'bloqueio'
  motivo: 'limite_ip' | 'teto_global' | 'verificacao'
  mensagem: string
}

export type ResultadoPergunta = Recusa | Bloqueio

export async function perguntar(pergunta: string): Promise<ResultadoPergunta> {
  const retorno = await fetch('/api/perguntas', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ pergunta }),
  })
  if (retorno.status === 429 || retorno.status === 403) {
    const corpo = (await retorno.json()) as Omit<Bloqueio, 'tipo'>
    return { tipo: 'bloqueio', ...corpo }
  }
  return lerJson<Recusa>(retorno)
}

export async function listarAcervo(): Promise<NormaDoAcervo[]> {
  return lerJson<NormaDoAcervo[]>(await fetch('/api/normas'))
}
