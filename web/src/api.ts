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

/** A Pergunta não pôde ser processada agora (limite, verificação anti-robô ou tamanho).
 * Não é uma Recusa: a Recusa é a falta de base nas normas. */
export type Bloqueio = {
  tipo: 'bloqueio'
  motivo: 'limite_ip' | 'teto_global' | 'verificacao' | 'tamanho'
  mensagem: string
}

export type ResultadoPergunta = Recusa | Bloqueio

// O mesmo limite que a API aplica.
export const TAMANHO_MAXIMO_PERGUNTA = 500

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
  if (retorno.status === 422) {
    return {
      tipo: 'bloqueio',
      motivo: 'tamanho',
      mensagem: `A pergunta pode ter no máximo ${TAMANHO_MAXIMO_PERGUNTA} caracteres.`,
    }
  }
  return lerJson<Recusa>(retorno)
}

export async function listarAcervo(): Promise<NormaDoAcervo[]> {
  return lerJson<NormaDoAcervo[]>(await fetch('/api/normas'))
}
