import { Link, Route, Routes } from 'react-router'
import estilos from './App.module.css'
import PaginaAcervo from './PaginaAcervo.tsx'
import PaginaFontes from './PaginaFontes.tsx'
import PaginaNaoEncontrada from './PaginaNaoEncontrada.tsx'
import PaginaPergunta from './PaginaPergunta.tsx'
import PaginaPrivacidade from './PaginaPrivacidade.tsx'
import PaginaTermos from './PaginaTermos.tsx'
import Rodape from './Rodape.tsx'

export default function App() {
  return (
    <div className={estilos.pagina}>
      <header>
        <h1 className={estilos.titulo}>
          <Link to="/" className={estilos.marca}>
            ArtigoCerto
          </Link>
        </h1>
        <p className={estilos.subtitulo}>
          Pergunte sobre a legislação federal e receba a resposta com o artigo e a fonte oficial.
        </p>
        <p className={estilos.aviso} role="note">
          Ferramenta informativa: não substitui a orientação de um advogado ou da Defensoria
          Pública. A fonte oficial prevalece.
        </p>
      </header>
      <main>
        <Routes>
          <Route path="/" element={<PaginaPergunta />} />
          <Route path="/acervo" element={<PaginaAcervo />} />
          <Route path="/termos" element={<PaginaTermos />} />
          <Route path="/privacidade" element={<PaginaPrivacidade />} />
          <Route path="/fontes" element={<PaginaFontes />} />
          <Route path="*" element={<PaginaNaoEncontrada />} />
        </Routes>
      </main>
      <Rodape />
    </div>
  )
}
