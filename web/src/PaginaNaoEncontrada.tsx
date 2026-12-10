import { Link } from 'react-router'
import estilos from './PaginaTexto.module.css'

/** Qualquer caminho sem rota: o nginx entrega o index.html para todos eles (#52). */
export default function PaginaNaoEncontrada() {
  return (
    <article className={estilos.texto}>
      <h2>Página não encontrada</h2>
      <p>Este endereço não existe no ArtigoCerto. Talvez o link esteja incompleto ou seja antigo.</p>
      <p>
        <Link to="/">Fazer uma pergunta</Link>
      </p>
    </article>
  )
}
