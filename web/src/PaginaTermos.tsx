import estilos from './PaginaTexto.module.css'

export default function PaginaTermos() {
  return (
    <article className={estilos.texto}>
      <h2>Termos de uso</h2>
      <p className={estilos.atualizado}>Atualizado em 03/12/2026.</p>

      <h3>O que é o ArtigoCerto</h3>
      <p>
        Uma ferramenta informativa e gratuita: você faz uma pergunta e ela procura, nas normas
        federais que conhece, os artigos relacionados, mostrando o texto e o link da fonte oficial.
      </p>

      <h3>Não é consultoria jurídica</h3>
      <p>
        O ArtigoCerto não analisa o seu caso nem diz o que você deve fazer. Para isso, procure um
        advogado, a Defensoria Pública ou, em questões de consumo, o Procon.
      </p>

      <h3>Pode haver erros</h3>
      <p>
        As respostas são geradas automaticamente e podem estar erradas ou incompletas. O texto das
        normas vem de fonte oficial, mas pode estar desatualizado. Os resultados medidos da
        ferramenta são publicados no repositório do projeto, em vez de promessas de acerto.
      </p>

      <h3>A fonte oficial prevalece</h3>
      <p>
        Em caso de diferença entre o que aparece aqui e a publicação oficial, vale a publicação
        oficial. Confira sempre pelo link de cada citação.
      </p>

      <h3>Uso</h3>
      <p>
        Não automatize consultas em massa nem tente contornar os limites de uso. O serviço é
        oferecido como está, sem garantia de disponibilidade.
      </p>

      <h3>Conteúdo e código</h3>
      <p>
        O texto das normas vem do normas.leg.br, sob a licença CC BY 4.0. O código do ArtigoCerto
        é aberto, sob a licença MIT.
      </p>
    </article>
  )
}
