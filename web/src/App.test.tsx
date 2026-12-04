import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, expect, test, vi } from 'vitest'
import App from './App.tsx'

const RECUSA = {
  tipo: 'recusa',
  mensagem:
    'Não encontrei base nas normas que o ArtigoCerto conhece para responder isso. ' +
    'Assuntos de leis estaduais ou municipais não estão incluídos.',
  link_acervo: '/acervo',
}

afterEach(() => {
  vi.unstubAllGlobals()
})

test('envia a Pergunta e mostra a Recusa com link para o Acervo', async () => {
  const fetchFalso = vi.fn().mockResolvedValue(
    new Response(JSON.stringify(RECUSA), {
      status: 200,
      headers: { 'Content-Type': 'application/json' },
    }),
  )
  vi.stubGlobal('fetch', fetchFalso)
  const usuario = userEvent.setup()
  render(<App />)

  await usuario.type(screen.getByLabelText('Sua pergunta'), 'comprei pela internet e me arrependi')
  await usuario.click(screen.getByRole('button', { name: 'Perguntar' }))

  expect(await screen.findByText(/Não encontrei base nas normas/)).toBeInTheDocument()
  expect(screen.getByRole('link', { name: /normas que o ArtigoCerto conhece/i })).toHaveAttribute(
    'href',
    '/acervo',
  )
  expect(fetchFalso).toHaveBeenCalledWith(
    '/api/perguntas',
    expect.objectContaining({
      method: 'POST',
      body: JSON.stringify({ pergunta: 'comprei pela internet e me arrependi' }),
    }),
  )
})

test('não envia uma Pergunta vazia', async () => {
  const fetchFalso = vi.fn()
  vi.stubGlobal('fetch', fetchFalso)
  const usuario = userEvent.setup()
  render(<App />)

  await usuario.click(screen.getByRole('button', { name: 'Perguntar' }))

  expect(fetchFalso).not.toHaveBeenCalled()
})
