import { Link, Route, Routes } from 'react-router'
import estilos from './App.module.css'
import PaginaAcervo from './PaginaAcervo.tsx'
import PaginaPergunta from './PaginaPergunta.tsx'

export default function App() {
  return (
    <main className={estilos.pagina}>
      <header>
        <h1 className={estilos.titulo}>
          <Link to="/" className={estilos.marca}>
            ArtigoCerto
          </Link>
        </h1>
        <p className={estilos.subtitulo}>
          Pergunte sobre a legislação federal e receba a resposta com o artigo e a fonte oficial.
        </p>
      </header>
      <Routes>
        <Route path="/" element={<PaginaPergunta />} />
        <Route path="/acervo" element={<PaginaAcervo />} />
      </Routes>
    </main>
  )
}
