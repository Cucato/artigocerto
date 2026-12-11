import { randomInt } from 'node:crypto'
import AxeBuilder from '@axe-core/playwright'
import { test as base, expect, type Page } from '@playwright/test'

// As Perguntas casam com as regras de e2e/roteiro-llm.json, que faz as vezes do LLM.
const ARREPENDIMENTO = 'Comprei pela internet e me arrependi, posso devolver?'
const SEM_RELACAO = 'Qual a receita de bolo de cenoura?'
const SAIDA_FORA_DO_ESQUEMA = 'Meu fiador pode sair do contrato de aluguel?'
const VIOLENCIA = 'Meu marido me humilha e controla o meu dinheiro. Isso é violência doméstica?'
const TEXTO_DA_RESPOSTA = 'Você pode desistir da compra feita pela internet em até 7 dias [1].'

const test = base.extend({
  page: async ({ page }, usar) => {
    // Cada teste pergunta de um IP próprio, para o limite por IP não vazar entre testes. O nginx
    // aceita o X-Forwarded-For porque a conexão do navegador chega pela rede do Docker.
    const ip = `10.${randomInt(256)}.${randomInt(256)}.${randomInt(1, 255)}`
    await page.setExtraHTTPHeaders({ 'X-Forwarded-For': ip })
    await usar(page)
  },
})

async function perguntar(page: Page, pergunta: string) {
  await page.getByLabel('Sua pergunta').fill(pergunta)
  await page.getByRole('button', { name: 'Perguntar' }).click()
}

/** axe com as regras WCAG 2.1 A e AA (contraste, rótulos, nomes acessíveis, ARIA...). */
async function semViolacoes(page: Page) {
  const { violations } = await new AxeBuilder({ page })
    .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'])
    .analyze()
  expect(
    violations.map((v) => ({ regra: v.id, onde: v.nodes.map((n) => n.target.join(' ')) })),
  ).toEqual([])
}

test('Resposta com o cartão montado do banco, anunciada na região aria-live', async ({ page }) => {
  await page.goto('/')
  await semViolacoes(page)

  await perguntar(page, ARREPENDIMENTO)

  await expect(page.getByRole('status')).toHaveText(TEXTO_DA_RESPOSTA)
  const cartao = page.getByRole('article', { name: /Lei nº 8\.078.*Art\. 49\./ })
  await expect(cartao).toContainText('O consumidor pode desistir do contrato')
  await expect(cartao.getByRole('link', { name: 'Fonte: normas.leg.br' })).toHaveAttribute(
    'href',
    /normas\.leg\.br.*art49/,
  )
  await semViolacoes(page)
})

test('Recusa pelo corte de similaridade, com link para o Acervo', async ({ page }) => {
  await page.goto('/')

  await perguntar(page, SEM_RELACAO)

  await expect(page.getByRole('status')).toContainText('Não encontrei base nas normas')
  await semViolacoes(page)
  await page.getByRole('link', { name: 'Ver as normas que o ArtigoCerto conhece' }).click()
  await expect(page.getByRole('link', { name: /Lei nº 8\.078/ })).toBeVisible()
  await semViolacoes(page)
})

test('Recusa com Trecho da Lei Maria da Penha mostra os canais de ajuda', async ({ page }) => {
  await page.goto('/')

  // A regra genérica do roteiro recusa; os Trechos da Lei 11.340 vêm da busca de verdade.
  await perguntar(page, VIOLENCIA)

  await expect(page.getByRole('status')).toContainText('Não encontrei base nas normas')
  const bloco = page.getByRole('region', { name: 'Em situação de violência, peça ajuda' })
  await expect(bloco.getByRole('link', { name: 'Ligue 180' })).toHaveAttribute('href', 'tel:180')
  await expect(bloco.getByRole('link', { name: '190', exact: true })).toHaveAttribute('href', 'tel:190')
  await semViolacoes(page)
})

test('Pergunta sem Trecho da Lei Maria da Penha não mostra os canais de ajuda', async ({
  page,
}) => {
  await page.goto('/')

  await perguntar(page, ARREPENDIMENTO)

  await expect(page.getByRole('status')).toHaveText(TEXTO_DA_RESPOSTA)
  await expect(page.getByRole('region', { name: /Em situação de violência/ })).toHaveCount(0)
})

test('LLM fora do esquema (502) mostra o erro', async ({ page }) => {
  await page.goto('/')

  await perguntar(page, SAIDA_FORA_DO_ESQUEMA)

  await expect(page.getByRole('status')).toHaveText(
    'Algo deu errado do nosso lado. Tente de novo em alguns instantes.',
  )
  await semViolacoes(page)
})

test('limite por IP estourado mostra a mensagem da API', async ({ page }) => {
  await page.goto('/')
  const regiao = page.getByRole('status')
  // compose.e2e.yaml: LIMITE_POR_MINUTO=3.
  for (let i = 0; i < 3; i++) {
    await perguntar(page, SEM_RELACAO)
    await expect(regiao).toContainText('Não encontrei base')
  }

  await perguntar(page, SEM_RELACAO)

  await expect(regiao).toContainText('Você fez muitas perguntas em pouco tempo.')
  await semViolacoes(page)
})

test('só pelo teclado: perguntar, ouvir a Resposta e seguir para os cartões', async ({ page }) => {
  await page.goto('/')
  const campo = page.getByLabel('Sua pergunta')
  const botao = page.getByRole('button', { name: 'Perguntar' })

  await page.keyboard.press('Tab') // a marca no cabeçalho
  await page.keyboard.press('Tab')
  await expect(campo).toBeFocused()
  await expect(campo).toHaveCSS('outline-style', 'solid')
  await page.keyboard.type(ARREPENDIMENTO)
  await page.keyboard.press('Tab')
  await expect(botao).toBeFocused()
  await expect(botao).toHaveCSS('outline-style', 'solid')
  await page.keyboard.press('Enter')

  await expect(page.getByRole('status')).toHaveText(TEXTO_DA_RESPOSTA)
  // O foco não se perde enquanto a busca acontece: o próximo Tab já entra nos cartões.
  await expect(botao).toBeFocused()
  await page.keyboard.press('Tab')
  await expect(page.getByRole('article').first().locator(':focus')).toHaveCount(1)
})

test('na largura de 320 px a página não rola para o lado', async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 640 })
  await page.goto('/')

  await perguntar(page, ARREPENDIMENTO)
  await expect(page.getByRole('status')).toHaveText(TEXTO_DA_RESPOSTA)

  const larguras = await page.evaluate(() => ({
    conteudo: document.documentElement.scrollWidth,
    tela: document.documentElement.clientWidth,
  }))
  expect(larguras.conteudo).toBeLessThanOrEqual(larguras.tela)
  await semViolacoes(page)
})

for (const [caminho, titulo] of [
  ['/acervo', 'Normas que o ArtigoCerto conhece'],
  ['/termos', 'Não é consultoria jurídica'],
  ['/privacidade', 'Sua pergunta não é guardada'],
  ['/fontes', 'Sobre as fontes'],
]) {
  test(`${caminho} sem violações de acessibilidade`, async ({ page }) => {
    await page.goto(caminho)
    await expect(page.getByRole('heading', { name: titulo })).toBeVisible()
    if (caminho === '/acervo') {
      await expect(page.getByText('CDC')).toBeVisible()
      await expect(page.getByRole('heading', { level: 3 })).toHaveCount(8)
      await expect(page.getByRole('list', { name: 'Consumo' })).toContainText('Decreto do SAC')
    }
    await semViolacoes(page)
  })
}
