export type Recusa = {
  tipo: 'recusa'
  mensagem: string
  link_acervo: string
  /** Algum Trecho recuperado é da Lei Maria da Penha: a tela mostra os canais de ajuda. */
  tem_trecho_maria_da_penha: boolean
}

export type DispositivoExibido = {
  id: string
  rotulo: string
  texto_vigente: string
  notas_alteracao: string[]
  /** Só em artigo longo: o caput e os Dispositivos citados. */
  destacado: boolean
}

/** Montado do banco pela API, nunca do texto do LLM. */
export type CartaoDeCitacao = {
  marcador: number
  norma_nome_oficial: string
  norma_apelido: string
  artigo_rotulo: string
  notas_alteracao: string[]
  dispositivos: DispositivoExibido[]
  link_normas_leg_br: string
  link_planalto: string
  consultada_em: string
}

export type Resposta = {
  tipo: 'resposta'
  /** Com marcadores [n]; cada um aponta para os cartões de mesmo marcador. */
  texto: string
  cartoes: CartaoDeCitacao[]
  /** Algum Trecho recuperado é da Lei Maria da Penha: a tela mostra os canais de ajuda. */
  tem_trecho_maria_da_penha: boolean
}

/** Vem do manifesto (dados/normas.yaml), o mesmo `Assunto` da API. */
export type Assunto =
  | 'consumo'
  | 'trabalho-e-previdencia'
  | 'moradia-e-familia'
  | 'saude'
  | 'direitos-de-grupos'
  | 'transito'
  | 'internet-e-dados'
  | 'acesso-a-justica'

export type NormaDoAcervo = {
  urn: string
  tipo: string
  nome_oficial: string
  apelido: string
  assunto: Assunto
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

/** 503: o modelo de embedding ainda carrega, ou a API não tem como responder (ver /pronto). */
export type Indisponivel = { tipo: 'indisponivel' }

export type ResultadoPergunta = Resposta | Recusa | Bloqueio

export type EstadoDoServidor = 'pronto' | 'carregando' | 'erro'

// O mesmo limite que a API aplica.
export const TAMANHO_MAXIMO_PERGUNTA = 500

export async function perguntar(pergunta: string): Promise<ResultadoPergunta | Indisponivel> {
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
  if (retorno.status === 503) {
    return { tipo: 'indisponivel' }
  }
  return lerJson<Resposta | Recusa>(retorno)
}

/** GET /pronto: só diz "pronto" depois que o modelo de embedding carregou. */
export async function consultarPronto(): Promise<EstadoDoServidor> {
  // Sem resposta em 10 s conta como erro: a espera tem teto (PaginaPergunta.tsx).
  const retorno = await fetch('/api/pronto', { signal: AbortSignal.timeout(10_000) })
  // Um 502 do nginx (API fora do ar) não traz JSON: conta como erro.
  const corpo = (await retorno.json().catch(() => ({}))) as { status?: string }
  if (retorno.ok && corpo.status === 'pronto') return 'pronto'
  if (corpo.status === 'carregando') return 'carregando'
  return 'erro'
}

export async function listarAcervo(): Promise<NormaDoAcervo[]> {
  return lerJson<NormaDoAcervo[]>(await fetch('/api/normas'))
}
