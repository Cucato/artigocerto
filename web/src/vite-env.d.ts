/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_EMAIL_CONTATO?: string
  readonly VITE_CHAVE_PIX?: string
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}
