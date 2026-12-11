import estilos from './CanaisDeAjuda.module.css'

/** A página do Ligue 180 no gov.br, que também manda acionar o 190 em emergências. */
export const FONTE_CANAIS_DE_AJUDA = 'https://www.gov.br/mulheres/pt-br/ligue180'

/** Mostrado quando algum Trecho recuperado é da Lei Maria da Penha, seja Resposta ou Recusa.
 *
 * Texto fixo, nunca gerado pelo LLM, conferido em 11/12/2026 em FONTE_CANAIS_DE_AJUDA e em
 * https://www.gov.br/pt-br/servicos/denunciar-e-buscar-ajuda-a-vitimas-de-violencia-contra-mulheres */
export default function CanaisDeAjuda() {
  return (
    <section className={estilos.bloco} aria-labelledby="canais-de-ajuda">
      <h2 id="canais-de-ajuda" className={estilos.titulo}>
        Em situação de violência, peça ajuda
      </h2>
      <ul className={estilos.canais}>
        <li>
          <a href="tel:180" className={estilos.numero}>
            Ligue 180
          </a>{' '}
          — Central de Atendimento à Mulher. A ligação é gratuita e o serviço funciona 24 horas
          por dia, todos os dias. Orienta sobre leis, direitos das mulheres e serviços da rede de
          atendimento, e registra e encaminha denúncias aos órgãos competentes. Também pelo
          WhatsApp <a href="https://wa.me/556196100180">(61) 9610-0180</a>.
        </li>
        <li>
          <a href="tel:190" className={estilos.numero}>
            190
          </a>{' '}
          — Polícia Militar, em casos de emergência.
        </li>
      </ul>
      <p className={estilos.fonte}>
        Fonte: <a href={FONTE_CANAIS_DE_AJUDA}>Ministério das Mulheres (gov.br)</a>
      </p>
    </section>
  )
}
