import { useEffect, useState } from 'react'
import { listarAcervo, type Assunto, type NormaDoAcervo } from './api.ts'
import { formatarData } from './datas.ts'
import estilos from './PaginaAcervo.module.css'

/** Título de cada grupo, na ordem em que aparecem na página. */
const ASSUNTOS: Record<Assunto, string> = {
  consumo: 'Consumo',
  'trabalho-e-previdencia': 'Trabalho e previdência',
  'moradia-e-familia': 'Moradia e família',
  saude: 'Saúde',
  'direitos-de-grupos': 'Direitos de grupos',
  transito: 'Trânsito',
  'internet-e-dados': 'Internet e dados',
  'acesso-a-justica': 'Acesso à Justiça',
}

/** Só os assuntos que têm Norma no Acervo; dentro de cada um, a ordem da API (por apelido). */
function agruparPorAssunto(normas: NormaDoAcervo[]) {
  return (Object.keys(ASSUNTOS) as Assunto[])
    .map((assunto) => ({ assunto, normas: normas.filter((n) => n.assunto === assunto) }))
    .filter((grupo) => grupo.normas.length > 0)
}

type Estado =
  | { fase: 'carregando' }
  | { fase: 'pronto'; normas: NormaDoAcervo[] }
  | { fase: 'erro' }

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
      {estado.fase === 'pronto' &&
        agruparPorAssunto(estado.normas).map(({ assunto, normas }) => (
          <div key={assunto} className={estilos.grupo}>
            <h3 id={`assunto-${assunto}`} className={estilos.assunto}>
              {ASSUNTOS[assunto]}
            </h3>
            {/* A lista leva o nome do grupo: o leitor de tela anuncia "Consumo, lista, 3 itens". */}
            <ul className={estilos.lista} aria-labelledby={`assunto-${assunto}`}>
              {normas.map((norma) => (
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
          </div>
        ))}
    </section>
  )
}
