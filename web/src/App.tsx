import { type FormEvent, useState } from 'react'
import { perguntar, type ResultadoPergunta } from './api.ts'
import estilos from './App.module.css'

type Estado =
  | { fase: 'inicial' }
  | { fase: 'carregando' }
  | { fase: 'resultado'; resultado: ResultadoPergunta }
  | { fase: 'erro' }

function App() {
  const [pergunta, setPergunta] = useState('')
  const [estado, setEstado] = useState<Estado>({ fase: 'inicial' })

  async function enviar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault()
    const texto = pergunta.trim()
    if (!texto) return
    setEstado({ fase: 'carregando' })
    try {
      setEstado({ fase: 'resultado', resultado: await perguntar(texto) })
    } catch {
      setEstado({ fase: 'erro' })
    }
  }

  return (
    <main className={estilos.pagina}>
      <header>
        <h1 className={estilos.titulo}>ArtigoCerto</h1>
        <p className={estilos.subtitulo}>
          Pergunte sobre a legislação federal e receba a resposta com o artigo e a fonte oficial.
        </p>
      </header>

      <form className={estilos.formulario} onSubmit={enviar}>
        <label htmlFor="pergunta" className={estilos.rotulo}>
          Sua pergunta
        </label>
        <textarea
          id="pergunta"
          className={estilos.campo}
          rows={4}
          value={pergunta}
          onChange={(evento) => setPergunta(evento.target.value)}
        />
        <button type="submit" className={estilos.botao} disabled={estado.fase === 'carregando'}>
          Perguntar
        </button>
      </form>

      <section aria-live="polite" className={estilos.resultado}>
        {estado.fase === 'carregando' && <p>Procurando nas normas…</p>}
        {estado.fase === 'erro' && (
          <p>Algo deu errado do nosso lado. Tente de novo em alguns instantes.</p>
        )}
        {estado.fase === 'resultado' && (
          <>
            <p>{estado.resultado.mensagem}</p>
            <a href={estado.resultado.link_acervo}>Ver as normas que o ArtigoCerto conhece</a>
          </>
        )}
      </section>
    </main>
  )
}

export default App
