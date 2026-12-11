import { type FormEvent, useEffect, useRef, useState } from 'react'
import { Link } from 'react-router'
import {
  consultarPronto,
  perguntar,
  type ResultadoPergunta,
  TAMANHO_MAXIMO_PERGUNTA,
} from './api.ts'
import CanaisDeAjuda from './CanaisDeAjuda.tsx'
import CartoesDeCitacao from './CartoesDeCitacao.tsx'
import estilos from './PaginaPergunta.module.css'

/** De quanto em quanto tempo a página pergunta ao /pronto se o servidor já acordou. */
export const INTERVALO_PRONTO_MS = 2000
/** Depois disso acordando, desiste e mostra o erro: a carga do modelo leva segundos, não minutos. */
export const ESPERA_MAXIMA_ACORDAR_MS = 120_000

const MENSAGEM_ERRO = 'Algo deu errado do nosso lado. Tente de novo em alguns instantes.'

type Estado =
  | { fase: 'inicial' }
  | { fase: 'carregando' }
  | { fase: 'acordando' }
  | { fase: 'resultado'; resultado: ResultadoPergunta }
  | { fase: 'erro' }

function esperar(ms: number) {
  return new Promise((resolver) => setTimeout(resolver, ms))
}

/** Consulta o /pronto até o servidor acordar; false se ele falhar ou demorar demais. */
async function esperarAcordar(vigente: () => boolean): Promise<boolean> {
  // Pelo relógio, não pela soma dos intervalos: cada consulta também leva tempo.
  const limite = Date.now() + ESPERA_MAXIMA_ACORDAR_MS
  while (Date.now() < limite) {
    await esperar(INTERVALO_PRONTO_MS)
    if (!vigente()) return false
    const estado = await consultarPronto()
    if (estado !== 'carregando') return estado === 'pronto'
  }
  return false
}

export default function PaginaPergunta() {
  const [pergunta, setPergunta] = useState('')
  const [estado, setEstado] = useState<Estado>({ fase: 'inicial' })
  // Cada envio ganha um número; o que chega de um envio antigo (ou da página fechada) é ignorado.
  const envioAtual = useRef(0)
  const ocupado = estado.fase === 'carregando' || estado.fase === 'acordando'

  useEffect(
    () => () => {
      envioAtual.current += 1
    },
    [],
  )

  async function processar(texto: string) {
    const envio = ++envioAtual.current
    const vigente = () => envioAtual.current === envio
    setEstado({ fase: 'carregando' })
    try {
      let resultado = await perguntar(texto)
      if (resultado.tipo === 'indisponivel') {
        // O mesmo 503 serve para "modelo carregando" e para falhas que esperar não resolve.
        const servidor = await consultarPronto()
        if (servidor === 'erro') throw new Error('servidor indisponível')
        if (!vigente()) return
        // "pronto" aqui: o modelo terminou de carregar entre o 503 e a consulta; reenvia já.
        if (servidor === 'carregando') {
          setEstado({ fase: 'acordando' })
          if (!(await esperarAcordar(vigente))) throw new Error('o servidor não acordou')
          if (!vigente()) return
          setEstado({ fase: 'carregando' })
        }
        resultado = await perguntar(texto)
        if (resultado.tipo === 'indisponivel') throw new Error('servidor indisponível')
      }
      if (vigente()) setEstado({ fase: 'resultado', resultado })
    } catch {
      if (vigente()) setEstado({ fase: 'erro' })
    }
  }

  function enviar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault()
    const texto = pergunta.trim()
    if (!texto || ocupado) return
    void processar(texto)
  }

  const resultado = estado.fase === 'resultado' ? estado.resultado : null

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
          {/* aria-disabled em vez de disabled: um botão desabilitado perde o foco do teclado. */}
          <button type="submit" className={estilos.botao} aria-disabled={ocupado}>
            Perguntar
          </button>
          <span id="pergunta-contador" className={estilos.contador}>
            {pergunta.length}/{TAMANHO_MAXIMO_PERGUNTA} caracteres
          </span>
        </div>
      </form>

      <div className={estilos.resultado}>
        {/* O leitor de tela lê tudo o que muda aqui: só a mensagem e o texto da Resposta (de 2 a 5
            frases, pelo prompt); os cartões ficam fora, para navegar com calma. */}
        <div role="status">
          {estado.fase === 'carregando' && <p>Procurando nas normas…</p>}
          {estado.fase === 'acordando' && (
            <p>
              O servidor está acordando. Sua pergunta será enviada assim que ele estiver pronto,
              em alguns segundos.
            </p>
          )}
          {estado.fase === 'erro' && <p className={estilos.alerta}>{MENSAGEM_ERRO}</p>}
          {resultado?.tipo === 'bloqueio' && (
            <p className={estilos.alerta}>{resultado.mensagem}</p>
          )}
          {resultado?.tipo === 'recusa' && <p>{resultado.mensagem}</p>}
          {resultado?.tipo === 'resposta' && <p className={estilos.texto}>{resultado.texto}</p>}
        </div>
        {/* Antes dos cartões, para não ficar escondido depois de artigos longos. */}
        {(resultado?.tipo === 'resposta' || resultado?.tipo === 'recusa') &&
          resultado.tem_trecho_maria_da_penha && <CanaisDeAjuda />}
        {resultado?.tipo === 'recusa' && (
          <Link to={resultado.link_acervo}>Ver as normas que o ArtigoCerto conhece</Link>
        )}
        {resultado?.tipo === 'resposta' && <CartoesDeCitacao cartoes={resultado.cartoes} />}
      </div>
    </>
  )
}
