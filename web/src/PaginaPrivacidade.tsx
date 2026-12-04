import LinkDeContato from './LinkDeContato.tsx'
import estilos from './PaginaTexto.module.css'

export default function PaginaPrivacidade() {
  return (
    <article className={estilos.texto}>
      <h2>Política de privacidade</h2>
      <p className={estilos.atualizado}>Atualizada em 03/12/2026.</p>

      <h3>Quem é o responsável</h3>
      <p>
        O ArtigoCerto é um projeto pessoal de Luan Cucato, responsável pelo tratamento dos dados
        descritos aqui. Contato: <LinkDeContato />.
      </p>

      <h3>Sua pergunta não é guardada</h3>
      <p>
        A pergunta é usada só para gerar a resposta e depois é descartada. Não há cadastro, não
        usamos cookies de rastreamento nem ferramentas de análise de terceiros.
      </p>
      <p>
        Mesmo assim, não escreva nomes, CPF, endereços ou outros dados pessoais, seus ou de outras
        pessoas: eles não são necessários para encontrar o artigo da norma.
      </p>

      <h3>Proteção contra abuso</h3>
      <p>
        Para limitar o número de perguntas por pessoa, guardamos por no máximo um dia uma
        impressão do seu endereço IP: um código calculado a partir dele com uma chave secreta que
        muda todos os dias e nunca é gravada junto com os códigos. O IP em si não é gravado. Sem
        essa chave, não é possível voltar do código ao IP nem ligar a mesma pessoa entre dias
        diferentes. As impressões vencem à meia-noite (horário de Brasília) e são apagadas em
        seguida. A impressão é um dado pseudonimizado: ainda conta como dado pessoal pela LGPD, e
        por isso é guardada pelo menor tempo possível e só para esse fim.
      </p>

      <h3>Registros técnicos</h3>
      <p>
        Os registros do servidor guardam só dados técnicos, como o tempo de resposta, se houve
        resposta ou recusa e quais artigos foram citados. Eles nunca guardam o texto da pergunta
        nem o seu IP. O mesmo vale para a ferramenta de monitoramento de erros.
      </p>

      <h3>Quem processa a pergunta</h3>
      <p>
        Hoje, a resposta é gerada por um modelo de linguagem que roda no computador do próprio
        projeto: a pergunta não é enviada a empresas de inteligência artificial nem a outros
        serviços. Se isso mudar, esta política será atualizada antes.
      </p>

      <h3>Serviços de rede de terceiros</h3>
      <p>
        Nesta fase de testes, o acesso à página passa pelo Tailscale, um serviço de rede que pode
        registrar o seu IP nos próprios registros, conforme a política de privacidade dele. Se a
        página passar a usar outros serviços (como hospedagem ou verificação anti-robô), esta
        política será atualizada antes.
      </p>

      <h3>Seus direitos</h3>
      <p>
        Os únicos dados ligados a você que o ArtigoCerto guarda são as impressões do IP descritas
        acima, apagadas em até um dia. Como não dá para saber, sem o seu IP, qual impressão é a
        sua, não há como consultá-la individualmente; ela some sozinha no prazo. Dúvidas ou
        pedidos sobre privacidade: <LinkDeContato />.
      </p>
    </article>
  )
}
