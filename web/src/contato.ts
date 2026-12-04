// Definidos no build (VITE_*), fora do código: o que não estiver configurado não aparece.
export function emailContato(): string {
  return import.meta.env.VITE_EMAIL_CONTATO ?? ''
}

export function chavePix(): string {
  return import.meta.env.VITE_CHAVE_PIX ?? ''
}

export const URL_REPOSITORIO = 'https://github.com/Cucato/artigocerto'
