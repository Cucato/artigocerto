// Definidos no build (VITE_*), fora do código: o rodapé só mostra o que estiver configurado.
export function emailContato(): string {
  return import.meta.env.VITE_EMAIL_CONTATO ?? ''
}

export function chavePix(): string {
  return import.meta.env.VITE_CHAVE_PIX ?? ''
}
