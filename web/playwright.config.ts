import { defineConfig, devices } from '@playwright/test'

// Contra a stack do Compose com o LLM roteirizado (compose.e2e.yaml), subida pelo globalSetup.
// Com E2E_URL, usa uma stack que já está de pé e não sobe nem derruba nada.
const URL_STACK = process.env.E2E_URL ?? `http://127.0.0.1:${process.env.PORTA_WEB_E2E ?? 8081}`

export default defineConfig({
  testDir: './e2e',
  testMatch: '*.e2e.ts',
  globalSetup: './e2e/stack.ts',
  // A primeira Pergunta numa stack recém-subida espera o ONNX aquecer.
  timeout: 60_000,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  reporter: process.env.CI ? [['list'], ['html', { open: 'never' }]] : 'list',
  use: {
    baseURL: URL_STACK,
    locale: 'pt-BR',
    trace: 'retain-on-failure',
  },
  projects: [
    { name: 'desktop', use: { ...devices['Desktop Chrome'] } },
    { name: 'celular', use: { ...devices['Pixel 7'] } },
    { name: 'escuro', use: { ...devices['Desktop Chrome'], colorScheme: 'dark' } },
  ],
})
