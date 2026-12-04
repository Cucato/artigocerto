import { useEffect, useState } from 'react'
import { listarAcervo, type NormaDoAcervo } from './api.ts'
import estilos from './PaginaAcervo.module.css'

type Estado =
  | { fase: 'carregando' }
  | { fase: 'pronto'; normas: NormaDoAcervo[] }
  | { fase: 'erro' }

function formatarData(iso: string): string {
  const [ano, mes, dia] = iso.split('-')
  return `${dia}/${mes}/${ano}`
}

export default function PaginaAcervo() {
  const [estado, setEstado] = useState<Estado>({ fase: 'carregando' })

  useEffect(() => {
    listarAcervo()
      .then((normas) => setEstado({ fase: 'pronto', normas }))
      .catch(() => setEstado({ fase: 'erro' }))
  }, [])

  return (
    <section>
      <h2>Normas que o ArtigoCerto conhece</h2>
      <p>
        O ArtigoCerto só responde com base nestas normas federais. Leis estaduais e municipais não
        estão incluídas.
      </p>
      {estado.fase === 'carregando' && <p>Carregando…</p>}
      {estado.fase === 'erro' && (
        <p>Não foi possível carregar a lista agora. Tente de novo em alguns instantes.</p>
      )}
      {estado.fase === 'pronto' && (
        <ul className={estilos.lista}>
          {estado.normas.map((norma) => (
            <li key={norma.urn} className={estilos.item}>
              <strong>{norma.apelido}</strong>{' '}
              <a href={norma.link} target="_blank" rel="noopener noreferrer">
                {norma.nome_oficial}
              </a>
              <span className={estilos.consulta}>
                Texto consultado em {formatarData(norma.consultada_em)}
              </span>
            </li>
          ))}
        </ul>
      )}
    </section>
  )
}
