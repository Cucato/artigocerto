import { Link } from 'react-router'
import { chavePix, emailContato } from './contato.ts'
import estilos from './Rodape.module.css'

export default function Rodape() {
  const email = emailContato()
  const pix = chavePix()
  return (
    <footer className={estilos.rodape}>
      <p>
        Projeto pessoal de Luan Cucato
        {email && (
          <>
            {' · '}
            <a href={`mailto:${email}`}>{email}</a>
          </>
        )}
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
