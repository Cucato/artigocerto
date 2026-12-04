import { emailContato, URL_REPOSITORIO } from './contato.ts'

/** O canal de contato: o e-mail, se configurado; senão, as issues do repositório. */
export default function LinkDeContato() {
  const email = emailContato()
  return email ? (
    <a href={`mailto:${email}`}>{email}</a>
  ) : (
    <a href={`${URL_REPOSITORIO}/issues`}>issues do repositório do projeto</a>
  )
}
