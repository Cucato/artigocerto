import { Link } from 'react-router'
import estilos from './PaginaTexto.module.css'

export default function PaginaFontes() {
  return (
    <article className={estilos.texto}>
      <h2>Sobre as fontes</h2>

      <h3>De onde vem o texto das normas</h3>
      <p>
        O texto vigente de cada norma vem do{' '}
        <a href="https://normas.leg.br" target="_blank" rel="noopener noreferrer">
          normas.leg.br
        </a>
        , portal de normas do Congresso Nacional (Câmara dos Deputados e Senado Federal), sob a
        licença{' '}
        <a
          href="https://creativecommons.org/licenses/by/4.0/deed.pt_BR"
          target="_blank"
          rel="noopener noreferrer"
        >
          Creative Commons Atribuição 4.0 (CC BY 4.0)
        </a>
        . O ArtigoCerto adapta esse texto: separa cada artigo, parágrafo, inciso e alínea, indica
        o que foi revogado ou vetado e separa as notas de alteração. Cada citação traz o link para
        a norma no normas.leg.br e a data em que o texto foi consultado; a data de consulta de
        cada norma também aparece na lista de{' '}
        <Link to="/acervo">normas que o ArtigoCerto conhece</Link>.
      </p>

      <h3>Conferência com o Planalto</h3>
      <p>
        Cada citação também terá um link para a mesma norma no site do Planalto
        (planalto.gov.br/ccivil_03), muito usado como referência. A compilação do normas.leg.br às
        vezes demora a incorporar uma alteração recente; uma comparação automática entre as duas
        fontes, para apontar essas diferenças, está em desenvolvimento.
      </p>

      <h3>Correções de fonte</h3>
      <p>
        Quando a fonte oficial ainda não tiver refletido uma alteração já em vigor, o ArtigoCerto
        vai aplicar uma correção manual, sempre registrando qual norma causou a mudança e onde ela
        foi conferida. A citação vai mostrar essa correção como uma nota de alteração. Por
        enquanto, nenhuma correção foi necessária nas normas disponíveis.
      </p>

      <h3>Não é um site oficial</h3>
      <p>
        O ArtigoCerto é um projeto pessoal, sem vínculo com o governo ou com o Congresso Nacional.
        A publicação oficial prevalece.
      </p>
    </article>
  )
}
