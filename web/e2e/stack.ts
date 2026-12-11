import { execFileSync } from 'node:child_process'
import { resolve } from 'node:path'

const RAIZ = resolve(import.meta.dirname, '..', '..')
const PROJETO = 'artigocerto-e2e'

function compose(...argumentos: string[]) {
  execFileSync(
    'docker',
    ['compose', '-p', PROJETO, '-f', 'compose.yaml', '-f', 'compose.e2e.yaml', ...argumentos],
    { cwd: RAIZ, stdio: 'inherit' },
  )
}

/** Sobe a stack do zero, com o Acervo do snapshot indexado; devolve quem a derruba no fim.
 *
 * E2E_URL: usa uma stack já de pé. E2E_MANTER=1: deixa a stack de pé no fim (para depurar). */
export default function subirStack() {
  if (process.env.E2E_URL) return
  const derrubar = () => {
    if (process.env.E2E_MANTER !== '1') compose('down', '--volumes')
  }
  compose('down', '--volumes', '--remove-orphans')
  try {
    // --wait espera o healthcheck da API, que só passa com o modelo de embedding carregado.
    compose('up', '--detach', '--build', '--wait')
    compose('exec', '-T', 'api', 'python', '-m', 'artigocerto', 'carregar')
    // Com o cache de embeddings, só Trechos novos passam pelo modelo (compose.e2e.yaml).
    compose(
      'exec',
      '-T',
      'api',
      'python',
      '-m',
      'artigocerto',
      'indexar',
      '--cache-embeddings',
      '/cache-embeddings',
    )
  } catch (erro) {
    // Sem isto a stack ficaria de pé, segurando a porta: o Playwright só chama o teardown
    // devolvido por um setup que terminou.
    derrubar()
    throw erro
  }
  return derrubar
}
