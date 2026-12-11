import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router'
import { afterEach, expect, test, vi } from 'vitest'
import App from './App.tsx'
import { FONTE_CANAIS_DE_AJUDA } from './CanaisDeAjuda.tsx'
import { ESPERA_MAXIMA_ACORDAR_MS, INTERVALO_PRONTO_MS } from './PaginaPergunta.tsx'

const RECUSA = {
  tipo: 'recusa',
  mensagem:
    'Não encontrei base nas normas que o ArtigoCerto conhece para responder isso. ' +
    'Assuntos de leis estaduais ou municipais não estão incluídos.',
  link_acervo: '/acervo',
  tem_trecho_maria_da_penha: false,
}

const ACERVO = [
  {
    urn: 'urn:lex:br:federal:lei:1990-09-11;8078',
    tipo: 'lei',
    nome_oficial: 'Lei nº 8.078, de 11 de setembro de 1990',
    apelido: 'CDC',
    assunto: 'consumo',
    consultada_em: '2026-12-03',
    link: 'https://normas.leg.br/?urn=urn:lex:br:federal:lei:1990-09-11;8078',
  },
  {
    urn: 'urn:lex:br:federal:decreto.lei:1943-05-01;5452',
    tipo: 'decreto-lei',
    nome_oficial: 'Decreto-Lei nº 5.452, de 1º de maio de 1943',
    apelido: 'CLT',
    assunto: 'trabalho-e-previdencia',
    consultada_em: '2026-12-11',
    link: 'https://normas.leg.br/?urn=urn:lex:br:federal:decreto.lei:1943-05-01;5452',
  },
  {
    urn: 'urn:lex:br:federal:decreto:2013-03-15;7962',
    tipo: 'decreto',
    nome_oficial: 'Decreto nº 7.962, de 15 de março de 2013',
    apelido: 'Decreto do Comércio Eletrônico',
    assunto: 'consumo',
    consultada_em: '2026-12-04',
    link: 'https://normas.leg.br/?urn=urn:lex:br:federal:decreto:2013-03-15;7962',
  },
  {
    urn: 'urn:lex:br:federal:lei:1991-10-18;8245',
    tipo: 'lei',
    nome_oficial: 'Lei nº 8.245, de 18 de outubro de 1991',
    apelido: 'Lei do Inquilinato',
    assunto: 'moradia-e-familia',
    consultada_em: '2026-12-05',
    link: 'https://normas.leg.br/?urn=urn:lex:br:federal:lei:1991-10-18;8245',
  },
]

function respostaJson(corpo: unknown, status = 200): Response {
  return new Response(JSON.stringify(corpo), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

function apiFalsa() {
  return vi.fn(async (url: string) => {
    if (url === '/api/perguntas') return respostaJson(RECUSA)
    if (url === '/api/normas') return respostaJson(ACERVO)
    return respostaJson({}, 404)
  })
}

function renderizar(caminho = '/') {
  render(
    <MemoryRouter initialEntries={[caminho]}>
      <App />
    </MemoryRouter>,
  )
}

afterEach(() => {
  vi.unstubAllGlobals()
  vi.unstubAllEnvs()
})

test('envia a Pergunta e mostra a Recusa com link para o Acervo', async () => {
  const fetchFalso = apiFalsa()
  vi.stubGlobal('fetch', fetchFalso)
  const usuario = userEvent.setup()
  renderizar()

  await usuario.type(screen.getByLabelText('Sua pergunta'), 'comprei pela internet e me arrependi')
  await usuario.click(screen.getByRole('button', { name: 'Perguntar' }))

  expect(await screen.findByText(/Não encontrei base nas normas/)).toBeInTheDocument()
  expect(fetchFalso).toHaveBeenCalledWith(
    '/api/perguntas',
    expect.objectContaining({
      method: 'POST',
      body: JSON.stringify({ pergunta: 'comprei pela internet e me arrependi' }),
    }),
  )
})

test('não envia uma Pergunta vazia', async () => {
  const fetchFalso = apiFalsa()
  vi.stubGlobal('fetch', fetchFalso)
  const usuario = userEvent.setup()
  renderizar()

  await usuario.click(screen.getByRole('button', { name: 'Perguntar' }))

  expect(fetchFalso).not.toHaveBeenCalled()
})

test('o link da Recusa leva ao Acervo', async () => {
  vi.stubGlobal('fetch', apiFalsa())
  const usuario = userEvent.setup()
  renderizar()

  await usuario.type(screen.getByLabelText('Sua pergunta'), 'qual o horário da lei do silêncio?')
  await usuario.click(screen.getByRole('button', { name: 'Perguntar' }))
  await usuario.click(
    await screen.findByRole('link', { name: 'Ver as normas que o ArtigoCerto conhece' }),
  )

  expect(
    await screen.findByRole('heading', { name: 'Normas que o ArtigoCerto conhece' }),
  ).toBeInTheDocument()
})

function dispositivo(
  id: string,
  rotulo: string,
  texto: string,
  destacado = false,
  notas: string[] = [],
) {
  return { id, rotulo, texto_vigente: texto, notas_alteracao: notas, destacado }
}

const CARTAO_ART49 = {
  marcador: 1,
  norma_nome_oficial: 'Lei nº 8.078, de 11 de setembro de 1990',
  norma_apelido: 'CDC',
  artigo_rotulo: 'Art. 49.',
  notas_alteracao: [],
  dispositivos: [
    dispositivo(
      'cdc:art49_cpt',
      'caput',
      'O consumidor pode desistir do contrato, no prazo de 7 dias.',
    ),
    dispositivo(
      'cdc:art49_par1u',
      'Parágrafo único.',
      'Os valores pagos serão devolvidos.',
      false,
      ['Redação dada pela Lei nº 99, de 2099'],
    ),
  ],
  link_normas_leg_br: 'https://normas.leg.br/?urn=urn:lex:br:federal:lei:1990-09-11;8078!art49',
  link_planalto: 'https://www.planalto.gov.br/ccivil_03/leis/l8078.htm#art49',
  consultada_em: '2026-12-03',
}

const CARTAO_ART6 = {
  ...CARTAO_ART49,
  marcador: 2,
  artigo_rotulo: 'Art. 6º',
  notas_alteracao: ['Artigo com redação de teste'],
  dispositivos: [
    dispositivo('cdc:art6_cpt', 'caput', 'São direitos básicos do consumidor:', true),
    dispositivo('cdc:art6_cpt_inc1', 'I -', 'a proteção da vida, saúde e segurança;'),
    dispositivo(
      'cdc:art6_cpt_inc13',
      'XIII -',
      'a informação acerca dos preços por quilo.',
      true,
    ),
  ],
  link_planalto: 'https://www.planalto.gov.br/ccivil_03/leis/l8078.htm#art6',
}

const RESPOSTA = {
  tipo: 'resposta',
  texto: 'Você pode desistir em 7 dias [1]. O preço por quilo deve aparecer [2].',
  cartoes: [CARTAO_ART49, CARTAO_ART6],
  tem_trecho_maria_da_penha: false,
}

async function perguntarComResposta() {
  vi.stubGlobal('fetch', vi.fn(async () => respostaJson(RESPOSTA)))
  const usuario = userEvent.setup()
  renderizar()
  await usuario.type(screen.getByLabelText('Sua pergunta'), 'comprei e me arrependi')
  await usuario.click(screen.getByRole('button', { name: 'Perguntar' }))
  await screen.findByText(RESPOSTA.texto)
}

test('mostra a Resposta com marcadores e um cartão por Citação, sem o link da Recusa', async () => {
  await perguntarComResposta()

  const cartao = screen.getByRole('article', {
    name: /\[1\] Lei nº 8.078.*\(CDC\), Art\. 49\./,
  })
  expect(cartao).toHaveTextContent('O consumidor pode desistir do contrato, no prazo de 7 dias.')
  expect(cartao).toHaveTextContent('Parágrafo único. Os valores pagos serão devolvidos.')
  expect(cartao).toHaveTextContent('Redação dada pela Lei nº 99, de 2099')
  expect(cartao).toHaveTextContent('Texto consultado em 03/12/2026')
  expect(cartao).not.toHaveTextContent('caput')
  expect(screen.getAllByRole('article')).toHaveLength(2)
  expect(
    screen.queryByRole('link', { name: 'Ver as normas que o ArtigoCerto conhece' }),
  ).not.toBeInTheDocument()
})

test('cada cartão leva à fonte oficial e ao artigo no Planalto', async () => {
  await perguntarComResposta()

  const cartao = screen.getByRole('article', { name: /Art\. 49\./ })
  expect(within(cartao).getByRole('link', { name: /Fonte: normas.leg.br/ })).toHaveAttribute(
    'href',
    CARTAO_ART49.link_normas_leg_br,
  )
  expect(within(cartao).getByRole('link', { name: /Ver no Planalto/ })).toHaveAttribute(
    'href',
    CARTAO_ART49.link_planalto,
  )
})

test('artigo longo mostra os destacados e guarda o resto em "Ver o artigo inteiro"', async () => {
  await perguntarComResposta()

  const cartao = screen.getByRole('article', { name: /Art\. 6º/ })
  expect(cartao).toHaveTextContent('Artigo com redação de teste')
  const [destacado] = within(cartao).getAllByText('a informação acerca dos preços por quilo.')
  expect(destacado).toBeVisible()
  expect(within(cartao).getByText('a proteção da vida, saúde e segurança;')).not.toBeVisible()
  expect(within(cartao).getByText('Ver o artigo inteiro')).toBeInTheDocument()
})

// Canais de ajuda (#64): a API diz se havia Trecho da Lei Maria da Penha; o texto é do front.

const CANAIS_DE_AJUDA = 'Em situação de violência, peça ajuda'

async function perguntarCom(corpo: typeof RESPOSTA | typeof RECUSA) {
  vi.stubGlobal('fetch', vi.fn(async () => respostaJson(corpo)))
  await enviarPergunta()
  await screen.findByText('texto' in corpo ? corpo.texto : corpo.mensagem)
}

test('Resposta com Trecho da Lei Maria da Penha mostra o Ligue 180 e o 190', async () => {
  await perguntarCom({ ...RESPOSTA, tem_trecho_maria_da_penha: true })

  const bloco = screen.getByRole('region', { name: CANAIS_DE_AJUDA })
  expect(bloco).toHaveTextContent('Central de Atendimento à Mulher')
  expect(bloco).toHaveTextContent('Polícia Militar, em casos de emergência')
  expect(within(bloco).getByRole('link', { name: 'Ligue 180' })).toHaveAttribute('href', 'tel:180')
  expect(within(bloco).getByRole('link', { name: '190' })).toHaveAttribute('href', 'tel:190')
  expect(screen.getAllByRole('article')).toHaveLength(2)
})

test('Recusa com Trecho da Lei Maria da Penha também mostra os canais de ajuda', async () => {
  await perguntarCom({ ...RECUSA, tem_trecho_maria_da_penha: true })

  expect(screen.getByRole('region', { name: CANAIS_DE_AJUDA })).toBeInTheDocument()
  expect(
    screen.getByRole('link', { name: 'Ver as normas que o ArtigoCerto conhece' }),
  ).toBeInTheDocument()
})

test.each([
  ['Resposta', RESPOSTA],
  ['Recusa', RECUSA],
])('%s sem Trecho da Lei Maria da Penha não mostra os canais de ajuda', async (_, corpo) => {
  await perguntarCom(corpo)

  expect(screen.queryByRole('region', { name: CANAIS_DE_AJUDA })).not.toBeInTheDocument()
  expect(screen.queryByText(/Ligue 180/)).not.toBeInTheDocument()
})

test('os canais de ajuda são uma região com título, fora da região aria-live', async () => {
  await perguntarCom({ ...RESPOSTA, tem_trecho_maria_da_penha: true })

  const bloco = screen.getByRole('region', { name: CANAIS_DE_AJUDA })
  expect(within(bloco).getByRole('heading', { level: 2, name: CANAIS_DE_AJUDA })).toBeVisible()
  // A região aria-live lê só a Resposta; o bloco é navegável pelo título, sem atropelar a leitura.
  expect(within(screen.getByRole('status')).queryByText(/Ligue 180/)).not.toBeInTheDocument()
  // Antes dos cartões: quem lê em ordem encontra a ajuda sem passar pelos artigos.
  const [primeiroCartao] = screen.getAllByRole('article')
  expect(bloco.compareDocumentPosition(primeiroCartao)).toBe(Node.DOCUMENT_POSITION_FOLLOWING)
  expect(within(bloco).getByRole('link', { name: '(61) 9610-0180' })).toHaveAttribute(
    'href',
    'https://wa.me/556196100180',
  )
  expect(
    within(bloco).getByRole('link', { name: 'Ministério das Mulheres (gov.br)' }),
  ).toHaveAttribute('href', FONTE_CANAIS_DE_AJUDA)
})

test('o Acervo lista as Normas com nome oficial, link da fonte e data de consulta', async () => {
  vi.stubGlobal('fetch', apiFalsa())
  renderizar('/acervo')

  const link = await screen.findByRole('link', { name: 'Lei nº 8.078, de 11 de setembro de 1990' })
  expect(link).toHaveAttribute(
    'href',
    'https://normas.leg.br/?urn=urn:lex:br:federal:lei:1990-09-11;8078',
  )
  expect(screen.getByText('CDC')).toBeInTheDocument()
  expect(screen.getByText('Texto consultado em 03/12/2026')).toBeInTheDocument()
})

test('o Acervo agrupa as Normas por assunto, só os assuntos com Norma, em ordem', async () => {
  vi.stubGlobal('fetch', apiFalsa())
  renderizar('/acervo')

  const titulos = await screen.findAllByRole('heading', { level: 3 })
  expect(titulos.map((t) => t.textContent)).toEqual([
    'Consumo',
    'Trabalho e previdência',
    'Moradia e família',
  ])
  // Cada lista leva o nome do seu grupo, para quem navega por listas no leitor de tela.
  const consumo = within(screen.getByRole('list', { name: 'Consumo' })).getAllByRole('listitem')
  expect(consumo.map((item) => item.querySelector('strong')?.textContent)).toEqual([
    'CDC',
    'Decreto do Comércio Eletrônico',
  ])
  const trabalho = screen.getByRole('list', { name: 'Trabalho e previdência' })
  expect(within(trabalho).getByText('CLT')).toBeInTheDocument()
  const moradia = screen.getByRole('list', { name: 'Moradia e família' })
  expect(within(moradia).getByText('Lei do Inquilinato')).toBeInTheDocument()
})

test('o Acervo avisa enquanto carrega', async () => {
  vi.stubGlobal('fetch', vi.fn(() => new Promise<Response>(() => {})))
  renderizar('/acervo')

  expect(await screen.findByText('Carregando…')).toBeInTheDocument()
  expect(screen.queryByRole('heading', { level: 3 })).not.toBeInTheDocument()
})

test('o Acervo avisa quando a lista não carrega', async () => {
  vi.stubGlobal('fetch', vi.fn(async () => respostaJson({}, 500)))
  renderizar('/acervo')

  expect(await screen.findByText(/Não foi possível carregar a lista agora/)).toBeInTheDocument()
})

test.each([
  ['limite_ip', 'Você fez muitas perguntas em pouco tempo. Tente de novo em um minuto.'],
  ['teto_global', 'O ArtigoCerto atingiu o limite de perguntas de hoje. Volte amanhã.'],
])('limite estourado (%s) mostra a mensagem da API, sem link do Acervo', async (motivo, mensagem) => {
  vi.stubGlobal(
    'fetch',
    vi.fn(async () => respostaJson({ motivo, mensagem }, 429)),
  )
  const usuario = userEvent.setup()
  renderizar()

  await usuario.type(screen.getByLabelText('Sua pergunta'), 'posso devolver?')
  await usuario.click(screen.getByRole('button', { name: 'Perguntar' }))

  expect(await screen.findByText(mensagem)).toBeInTheDocument()
  expect(
    screen.queryByRole('link', { name: 'Ver as normas que o ArtigoCerto conhece' }),
  ).not.toBeInTheDocument()
})

test('pergunta longa demais (422) mostra o limite de tamanho, não um erro do servidor', async () => {
  vi.stubGlobal('fetch', vi.fn(async () => respostaJson({ detail: [] }, 422)))
  const usuario = userEvent.setup()
  renderizar()

  await usuario.type(screen.getByLabelText('Sua pergunta'), 'posso devolver?')
  await usuario.click(screen.getByRole('button', { name: 'Perguntar' }))

  expect(
    await screen.findByText('A pergunta pode ter no máximo 500 caracteres.'),
  ).toBeInTheDocument()
  expect(screen.queryByText(/Algo deu errado do nosso lado/)).not.toBeInTheDocument()
  expect(screen.getByLabelText('Sua pergunta')).toHaveAttribute('maxLength', '500')
})

test('mostra o aviso fixo de ferramenta informativa em todas as páginas', () => {
  vi.stubGlobal('fetch', apiFalsa())
  renderizar('/termos')

  expect(screen.getByRole('note')).toHaveTextContent(
    'Ferramenta informativa: não substitui a orientação de um advogado ou da Defensoria Pública.',
  )
})

test('campo de Pergunta avisa sobre dados pessoais e conta os caracteres', async () => {
  vi.stubGlobal('fetch', apiFalsa())
  const usuario = userEvent.setup()
  renderizar()
  const campo = screen.getByLabelText('Sua pergunta')

  await usuario.type(campo, 'posso devolver?')

  expect(campo).toHaveAccessibleDescription(
    expect.stringContaining('Não escreva nomes, CPF ou outros dados pessoais'),
  )
  expect(screen.getByText('15/500 caracteres')).toBeInTheDocument()
  expect(campo).toHaveAttribute('maxLength', '500')
})

test('caminho desconhecido diz que a página não existe e leva de volta à Pergunta', async () => {
  // #52: o nginx entrega o index.html para qualquer caminho; sem rota, o miolo ficava vazio.
  vi.stubGlobal('fetch', apiFalsa())
  const usuario = userEvent.setup()
  renderizar('/login')

  expect(screen.getByRole('heading', { name: 'Página não encontrada' })).toBeInTheDocument()

  await usuario.click(screen.getByRole('link', { name: 'Fazer uma pergunta' }))
  expect(screen.getByLabelText('Sua pergunta')).toBeInTheDocument()
})

test('rodapé leva às páginas de fontes, termos e privacidade', async () => {
  vi.stubGlobal('fetch', apiFalsa())
  const usuario = userEvent.setup()
  renderizar()

  await usuario.click(screen.getByRole('link', { name: 'Sobre as fontes' }))
  expect(screen.getByRole('heading', { name: 'Sobre as fontes' })).toBeInTheDocument()
  expect(screen.getByRole('link', { name: /CC BY 4.0/ })).toBeInTheDocument()

  await usuario.click(screen.getByRole('link', { name: 'Termos de uso' }))
  expect(screen.getByRole('heading', { name: 'Não é consultoria jurídica' })).toBeInTheDocument()

  await usuario.click(screen.getByRole('link', { name: 'Privacidade' }))
  expect(screen.getByRole('heading', { name: 'Sua pergunta não é guardada' })).toBeInTheDocument()
})

test('rodapé sem e-mail configurado aponta o contato para as issues e não mostra Pix', () => {
  vi.stubGlobal('fetch', apiFalsa())
  vi.stubEnv('VITE_EMAIL_CONTATO', '')
  vi.stubEnv('VITE_CHAVE_PIX', '')
  renderizar()

  expect(screen.getByText(/Projeto pessoal de Luan Cucato/)).toBeInTheDocument()
  expect(screen.getByRole('link', { name: 'issues do repositório do projeto' })).toHaveAttribute(
    'href',
    'https://github.com/Cucato/artigocerto/issues',
  )
  expect(screen.queryByText(/Pix/)).not.toBeInTheDocument()
})

test('rodapé com e-mail e Pix configurados', () => {
  vi.stubGlobal('fetch', apiFalsa())
  vi.stubEnv('VITE_EMAIL_CONTATO', 'contato@exemplo.com')
  vi.stubEnv('VITE_CHAVE_PIX', '123e4567-e89b-12d3-a456-426614174000')
  renderizar()

  expect(screen.getByRole('link', { name: 'contato@exemplo.com' })).toHaveAttribute(
    'href',
    'mailto:contato@exemplo.com',
  )
  expect(screen.getByText(/Apoio voluntário por Pix, sem contrapartida/)).toBeInTheDocument()
  expect(screen.getByText('123e4567-e89b-12d3-a456-426614174000')).toBeInTheDocument()
})

// Estados da tela de Pergunta (#15), contra o contrato HTTP de POST /perguntas e GET /pronto.

type Retorno = [corpo: unknown, status?: number]

/** API simulada por rota; cada rota devolve a sua fila em ordem e depois repete o último. */
function apiComFilas(filas: Record<string, Retorno[]>) {
  return vi.fn(async (url: string) => {
    const fila = filas[url]
    if (!fila) return respostaJson({}, 404)
    const [corpo, status] = fila.length > 1 ? fila.shift()! : fila[0]
    return respostaJson(corpo, status)
  })
}

const ACORDANDO: Retorno = [
  { mensagem: 'O servidor está acordando. Tente de novo em alguns segundos.' },
  503,
]
const CARREGANDO: Retorno = [{ status: 'carregando' }, 503]
const ERRO_DO_SERVIDOR: Retorno = [
  { mensagem: 'Algo deu errado do nosso lado. Tente de novo em alguns instantes.' },
  502,
]

async function enviarPergunta(usuario = userEvent.setup()) {
  renderizar()
  await usuario.type(screen.getByLabelText('Sua pergunta'), 'comprei e me arrependi')
  await usuario.click(screen.getByRole('button', { name: 'Perguntar' }))
  return usuario
}

test('enquanto procura, anuncia o carregamento e não envia a Pergunta de novo', async () => {
  const fetchPendente = vi.fn(() => new Promise<Response>(() => {}))
  vi.stubGlobal('fetch', fetchPendente)

  const usuario = await enviarPergunta()
  await usuario.click(screen.getByRole('button', { name: 'Perguntar' }))

  expect(screen.getByRole('status')).toHaveTextContent('Procurando nas normas…')
  expect(screen.getByRole('button', { name: 'Perguntar' })).toHaveAttribute(
    'aria-disabled',
    'true',
  )
  expect(fetchPendente).toHaveBeenCalledTimes(1)
})

test('o botão continua focável durante a busca, sem perder o foco do teclado', async () => {
  vi.stubGlobal('fetch', vi.fn(() => new Promise<Response>(() => {})))
  const usuario = userEvent.setup()
  renderizar()

  await usuario.type(screen.getByLabelText('Sua pergunta'), 'posso devolver?')
  await usuario.tab()
  await usuario.keyboard('{Enter}')

  const botao = screen.getByRole('button', { name: 'Perguntar' })
  expect(botao).toBeEnabled()
  expect(botao).toHaveFocus()
})

test('a Resposta é anunciada pela região aria-live, e os cartões ficam fora dela', async () => {
  await perguntarComResposta()

  const regiao = screen.getByRole('status')
  expect(regiao).toHaveTextContent(RESPOSTA.texto)
  expect(within(regiao).queryAllByRole('article')).toHaveLength(0)
  expect(screen.getAllByRole('article')).toHaveLength(2)
})

test('a Recusa é anunciada pela região aria-live', async () => {
  vi.stubGlobal('fetch', apiFalsa())
  await enviarPergunta()

  expect(await within(screen.getByRole('status')).findByText(/Não encontrei base/)).toBeVisible()
})

test.each([
  ['limite_ip', 'Você fez muitas perguntas em pouco tempo. Tente de novo em um minuto.'],
  ['teto_global', 'O ArtigoCerto atingiu o limite de perguntas de hoje. Volte amanhã.'],
])('o bloqueio (%s) é anunciado pela região aria-live', async (motivo, mensagem) => {
  vi.stubGlobal('fetch', vi.fn(async () => respostaJson({ motivo, mensagem }, 429)))
  await enviarPergunta()

  expect(await within(screen.getByRole('status')).findByText(mensagem)).toBeVisible()
})

test('servidor acordando (503 e /pronto carregando) mostra a espera, não um erro', async () => {
  vi.stubGlobal(
    'fetch',
    apiComFilas({ '/api/perguntas': [ACORDANDO], '/api/pronto': [CARREGANDO] }),
  )
  await enviarPergunta()

  expect(
    await within(screen.getByRole('status')).findByText(/O servidor está acordando/),
  ).toBeVisible()
  expect(screen.queryByText(/Algo deu errado/)).not.toBeInTheDocument()
})

test('quando o servidor acorda, a Pergunta é reenviada sozinha e a Resposta aparece', async () => {
  vi.useFakeTimers({ shouldAdvanceTime: true })
  try {
    const fetchFalso = apiComFilas({
      '/api/perguntas': [ACORDANDO, [RESPOSTA]],
      '/api/pronto': [CARREGANDO, CARREGANDO, [{ status: 'pronto' }]],
    })
    vi.stubGlobal('fetch', fetchFalso)
    await enviarPergunta(userEvent.setup({ advanceTimers: vi.advanceTimersByTime }))
    await screen.findByText(/O servidor está acordando/)

    await vi.advanceTimersByTimeAsync(INTERVALO_PRONTO_MS * 2)

    expect(await within(screen.getByRole('status')).findByText(RESPOSTA.texto)).toBeVisible()
    const perguntas = fetchFalso.mock.calls.filter(([url]) => url === '/api/perguntas')
    expect(perguntas).toHaveLength(2)
  } finally {
    vi.useRealTimers()
  }
})

test('se o modelo falhou ao carregar (/pronto erro), mostra o erro e não a espera', async () => {
  vi.stubGlobal(
    'fetch',
    apiComFilas({ '/api/perguntas': [ACORDANDO], '/api/pronto': [[{ status: 'erro' }, 503]] }),
  )
  await enviarPergunta()

  expect(
    await within(screen.getByRole('status')).findByText(/Algo deu errado do nosso lado/),
  ).toBeVisible()
  expect(screen.queryByText(/acordando/)).not.toBeInTheDocument()
})

test('servidor que não acorda a tempo vira erro, em vez de esperar para sempre', async () => {
  vi.useFakeTimers({ shouldAdvanceTime: true })
  try {
    vi.stubGlobal(
      'fetch',
      apiComFilas({ '/api/perguntas': [ACORDANDO], '/api/pronto': [CARREGANDO] }),
    )
    await enviarPergunta(userEvent.setup({ advanceTimers: vi.advanceTimersByTime }))
    await screen.findByText(/O servidor está acordando/)

    await vi.advanceTimersByTimeAsync(ESPERA_MAXIMA_ACORDAR_MS)

    expect(await screen.findByText(/Algo deu errado do nosso lado/)).toBeVisible()
  } finally {
    vi.useRealTimers()
  }
})

test.each([
  ['o LLM falhou (502)', apiComFilas({ '/api/perguntas': [ERRO_DO_SERVIDOR] })],
  [
    'erro interno sem JSON (500)',
    vi.fn(async () => new Response('Internal Server Error', { status: 500 })),
  ],
  ['sem rede', vi.fn(async () => Promise.reject(new TypeError('Failed to fetch')))],
])('erro: %s mostra a mensagem de erro', async (_caso, fetchFalso) => {
  vi.stubGlobal('fetch', fetchFalso)
  await enviarPergunta()

  expect(
    await within(screen.getByRole('status')).findByText(
      'Algo deu errado do nosso lado. Tente de novo em alguns instantes.',
    ),
  ).toBeVisible()
})

test('depois de um erro, perguntar de novo funciona', async () => {
  vi.stubGlobal('fetch', apiComFilas({ '/api/perguntas': [ERRO_DO_SERVIDOR, [RESPOSTA]] }))
  const usuario = await enviarPergunta()
  await screen.findByText(/Algo deu errado/)

  await usuario.click(screen.getByRole('button', { name: 'Perguntar' }))

  expect(await screen.findByText(RESPOSTA.texto)).toBeVisible()
  expect(screen.queryByText(/Algo deu errado/)).not.toBeInTheDocument()
})

test('se o servidor acordou entre o 503 e o /pronto, reenvia na hora em vez de dar erro', async () => {
  const fetchFalso = apiComFilas({
    '/api/perguntas': [ACORDANDO, [RESPOSTA]],
    '/api/pronto': [[{ status: 'pronto' }]],
  })
  vi.stubGlobal('fetch', fetchFalso)
  await enviarPergunta()

  expect(await within(screen.getByRole('status')).findByText(RESPOSTA.texto)).toBeVisible()
  expect(screen.queryByText(/Algo deu errado/)).not.toBeInTheDocument()
})

test('o teto de espera conta o tempo real, mesmo com o /pronto demorando a responder', async () => {
  vi.useFakeTimers({ shouldAdvanceTime: true })
  try {
    const demorar = () => new Promise((resolver) => setTimeout(resolver, 30_000))
    vi.stubGlobal(
      'fetch',
      vi.fn(async (url: string) => {
        if (url === '/api/perguntas') return respostaJson(...ACORDANDO)
        await demorar()
        return respostaJson(...CARREGANDO)
      }),
    )
    await enviarPergunta(userEvent.setup({ advanceTimers: vi.advanceTimersByTime }))
    await vi.advanceTimersByTimeAsync(30_000)
    await screen.findByText(/O servidor está acordando/)

    await vi.advanceTimersByTimeAsync(ESPERA_MAXIMA_ACORDAR_MS + 40_000)

    expect(await screen.findByText(/Algo deu errado do nosso lado/)).toBeVisible()
  } finally {
    vi.useRealTimers()
  }
})
