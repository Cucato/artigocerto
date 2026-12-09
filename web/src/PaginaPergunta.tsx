import { type FormEvent, useState } from 'react'
import { Link } from 'react-router'
import { perguntar, type ResultadoPergunta, TAMANHO_MAXIMO_PERGUNTA } from './api.ts'
import estilos from './PaginaPergunta.module.css'
import RespostaComCitacoes from './RespostaComCitacoes.tsx'

type Estado =
  | { fase: 'inicial' }
  | { fase: 'carregando' }
  | { fase: 'resultado'; resultado: ResultadoPergunta }
  | { fase: 'erro' }

export default function PaginaPergunta() {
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
    <>
      <form className={estilos.formulario} onSubmit={enviar}>
        <label htmlFor="pergunta" className={estilos.rotulo}>
          Sua pergunta
        </label>
        <p id="pergunta-dica" className={estilos.dica}>
          Não escreva nomes, CPF ou outros dados pessoais: eles não são necessários para encontrar o
          artigo da norma.
        </p>
        <textarea
          id="pergunta"
          className={estilos.campo}
          rows={4}
          maxLength={TAMANHO_MAXIMO_PERGUNTA}
          aria-describedby="pergunta-dica pergunta-contador"
          value={pergunta}
          onChange={(evento) => setPergunta(evento.target.value)}
        />
        <div className={estilos.acoes}>
          <button type="submit" className={estilos.botao} disabled={estado.fase === 'carregando'}>
            Perguntar
          </button>
          <span id="pergunta-contador" className={estilos.contador}>
            {pergunta.length}/{TAMANHO_MAXIMO_PERGUNTA} caracteres
          </span>
        </div>
      </form>

      <section aria-live="polite" className={estilos.resultado}>
        {estado.fase === 'carregando' && <p>Procurando nas normas…</p>}
        {estado.fase === 'erro' && (
          <p>Algo deu errado do nosso lado. Tente de novo em alguns instantes.</p>
        )}
        {estado.fase === 'resultado' && estado.resultado.tipo === 'bloqueio' && (
          <p>{estado.resultado.mensagem}</p>
        )}
        {estado.fase === 'resultado' && estado.resultado.tipo === 'resposta' && (
          <RespostaComCitacoes resposta={estado.resultado} />
        )}
        {estado.fase === 'resultado' && estado.resultado.tipo === 'recusa' && (
          <>
            <p>{estado.resultado.mensagem}</p>
            <Link to={estado.resultado.link_acervo}>Ver as normas que o ArtigoCerto conhece</Link>
          </>
        )}
      </section>
    </>
  )
}
