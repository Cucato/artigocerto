import type { CartaoDeCitacao, DispositivoExibido } from './api.ts'
import { formatarData } from './datas.ts'
import estilos from './CartoesDeCitacao.module.css'

/** Os cartões da Resposta; o texto dela fica na região aria-live da página. */
export default function CartoesDeCitacao({ cartoes }: { cartoes: CartaoDeCitacao[] }) {
  return (
    <>
      <h2 className={estilos.titulo}>Artigos citados</h2>
      {cartoes.map((cartao, indice) => (
        <Cartao key={indice} cartao={cartao} id={`cartao-${indice}`} />
      ))}
    </>
  )
}

function Cartao({ cartao, id }: { cartao: CartaoDeCitacao; id: string }) {
  const destacados = cartao.dispositivos.filter((d) => d.destacado)
  return (
    <article className={estilos.cartao} aria-labelledby={id}>
      <h3 id={id} className={estilos.cabecalho}>
        <span className={estilos.marcador}>[{cartao.marcador}]</span> {cartao.norma_nome_oficial} (
        {cartao.norma_apelido}), {cartao.artigo_rotulo}
      </h3>
      <Notas notas={cartao.notas_alteracao} />
      {destacados.length > 0 ? (
        <>
          <Dispositivos dispositivos={destacados} />
          <details className={estilos.inteiro}>
            <summary>Ver o artigo inteiro</summary>
            <Dispositivos dispositivos={cartao.dispositivos} />
          </details>
        </>
      ) : (
        <Dispositivos dispositivos={cartao.dispositivos} />
      )}
      <p className={estilos.links}>
        <a href={cartao.link_normas_leg_br} target="_blank" rel="noopener noreferrer">
          Fonte: normas.leg.br
        </a>
        <a href={cartao.link_planalto} target="_blank" rel="noopener noreferrer">
          Ver no Planalto
        </a>
      </p>
      <p className={estilos.consulta}>Texto consultado em {formatarData(cartao.consultada_em)}</p>
    </article>
  )
}

function Dispositivos({ dispositivos }: { dispositivos: DispositivoExibido[] }) {
  return (
    <ul className={estilos.dispositivos}>
      {dispositivos.map((d) => (
        <li key={d.id}>
          {/* O rótulo do caput é só "caput": o rótulo do artigo já está no cabeçalho. */}
          {d.rotulo !== 'caput' && <strong>{d.rotulo}</strong>} {d.texto_vigente}
          <Notas notas={d.notas_alteracao} />
        </li>
      ))}
    </ul>
  )
}

function Notas({ notas }: { notas: string[] }) {
  if (notas.length === 0) return null
  return <span className={estilos.notas}>({notas.join('; ')})</span>
}
