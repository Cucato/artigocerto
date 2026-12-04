import { Link } from 'react-router'
import { chavePix } from './contato.ts'
import LinkDeContato from './LinkDeContato.tsx'
import estilos from './Rodape.module.css'

export default function Rodape() {
  const pix = chavePix()
  return (
    <footer className={estilos.rodape}>
      <p>
        Projeto pessoal de Luan Cucato · Contato: <LinkDeContato />
      </p>
      <nav aria-label="Informações">
        <ul className={estilos.links}>
          <li>
            <Link to="/fontes">Sobre as fontes</Link>
          </li>
          <li>
            <Link to="/termos">Termos de uso</Link>
          </li>
          <li>
            <Link to="/privacidade">Privacidade</Link>
          </li>
        </ul>
      </nav>
      {pix && (
        <p className={estilos.apoio}>
          Gostou? Apoio voluntário por Pix, sem contrapartida: <code>{pix}</code>
        </p>
      )}
    </footer>
  )
}
