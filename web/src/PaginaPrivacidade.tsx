import { emailContato } from './contato.ts'
import estilos from './PaginaTexto.module.css'

export default function PaginaPrivacidade() {
  const email = emailContato()
  return (
    <article className={estilos.texto}>
      <h2>Política de privacidade</h2>
      <p className={estilos.atualizado}>Atualizada em 03/12/2026.</p>

      <h3>Sua pergunta não é guardada</h3>
      <p>
        A pergunta é usada só para gerar a resposta e depois é descartada. Não há cadastro, não
        usamos cookies de rastreamento nem ferramentas de análise de terceiros.
      </p>
      <p>
        Mesmo assim, não escreva nomes, CPF, endereços ou outros dados pessoais, seus ou de outras
        pessoas: eles não são necessários para encontrar o artigo da lei.
      </p>

      <h3>Proteção contra abuso</h3>
      <p>
        Para limitar o número de perguntas por pessoa, calculamos uma impressão do seu endereço IP
        com uma chave secreta que muda todos os dias. O IP em si não é gravado, os contadores
        somem em até 24 horas e não é possível ligar a mesma pessoa entre dias diferentes.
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
        projeto: a pergunta não é enviada a empresas de inteligência artificial. Se isso mudar,
        esta política será atualizada antes.
      </p>

      <h3>Serviços de rede de terceiros</h3>
      <p>
        O acesso à página passa por serviços de rede, como o Tailscale (na fase de testes) e, na
        versão pública, o provedor de hospedagem e a Cloudflare. Esses serviços podem registrar o
        seu IP nos próprios registros, conforme as políticas de privacidade deles.
      </p>

      <h3>Seus direitos</h3>
      <p>
        Como o ArtigoCerto não guarda perguntas nem IPs, não há dados pessoais seus armazenados
        pelo projeto para consultar ou apagar.
        {email && (
          <>
            {' '}
            Dúvidas sobre privacidade: <a href={`mailto:${email}`}>{email}</a>.
          </>
        )}
      </p>
    </article>
  )
}
