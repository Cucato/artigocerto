import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router'
import { afterEach, expect, test, vi } from 'vitest'
import App from './App.tsx'

const RECUSA = {
  tipo: 'recusa',
  mensagem:
    'Não encontrei base nas normas que o ArtigoCerto conhece para responder isso. ' +
    'Assuntos de leis estaduais ou municipais não estão incluídos.',
  link_acervo: '/acervo',
}

const ACERVO = [
  {
    urn: 'urn:lex:br:federal:lei:1990-09-11;8078',
    tipo: 'lei',
    nome_oficial: 'Lei nº 8.078, de 11 de setembro de 1990',
    apelido: 'CDC',
    consultada_em: '2026-12-03',
    link: 'https://normas.leg.br/?urn=urn:lex:br:federal:lei:1990-09-11;8078',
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
