# Cuidados éticos e de privacidade

**Status:** rascunho para aprovação do grupo.

Quem conversa com o mAInd pode estar fragilizado e conta coisas muito pessoais. Por isso as decisões abaixo partem de uma ideia simples: **guardar o mínimo, por pouco tempo, e ser honesto sobre o que o bot é.**

## 1. O que o bot diz sobre si mesmo

- **Que é uma IA.** Sempre que perguntarem, e no aviso inicial. Ele nunca finge ser uma pessoa nem um profissional, nem quando pedem ("finge que é psicólogo").
- **Que não faz diagnóstico** e não indica remédio nem dose.
- **Que não substitui um profissional.** Quando faz sentido, sugere psicólogo, psiquiatra, UBS ou CAPS.
- **Que não é um serviço de emergência.** Em crise, encaminha para o CVV 188 e o SAMU 192 (ver `protocolo_crise.md`).

## 2. As conversas são guardadas?

| Decisão | Como funciona hoje |
|---|---|
| **Onde** | Só no computador onde o servidor roda (`dados/conversas.db`). Na versão hospedada no Hugging Face Spaces, esse computador é o servidor do Space: o banco fica no disco do contêiner, que é apagado a cada reinício, e só quem administra o Space tem acesso. |
| **O que** | O texto das mensagens, a ação (crise, encaminhar...) e o tema. Sem nome, e-mail, IP ou qualquer dado de identificação. |
| **Por quê** | Para o bot lembrar o que já foi dito na mesma conversa. Sem isso, cada resposta ignora as anteriores. |
| **Por quanto tempo** | Até a pessoa apagar, ou no máximo 30 dias parada: quando o servidor liga, as conversas sem atividade há mais de 30 dias são apagadas sozinhas (`MAIND_RETER_DIAS` no `.env`). |
| **Desligar** | `MAIND_GUARDAR_CONVERSAS=0` no `.env`: nada é gravado em disco, e a memória dura só enquanto o servidor está ligado. |
| **Logs** | O servidor não deve escrever o texto das mensagens nos logs. |

**A IA que escreve as respostas é de outra empresa.** As mensagens passam pelo Gemini (Google) para a resposta ser escrita e, no modelo de tema, para a tradução. O grupo usa o plano gratuito, em que o Google pode usar o que é enviado para melhorar os próprios produtos, e essa opção não pode ser desligada. Por isso o aviso inicial diz isso com todas as letras e pede para a pessoa não colocar dados pessoais. Num uso real, seria preciso o plano pago, em que os dados não são usados para treino.

## 3. Como o usuário apaga a conversa

Pelo botão **"Apagar conversa"** do chat, que remove do banco todas as mensagens daquela conversa (rota `DELETE` do servidor). O botão fica sempre visível e não pede justificativa.

## 4. O que o grupo pode usar nos testes

- **Nenhuma mensagem real de outras pessoas**: nem de amigos, nem de redes sociais, nem de fóruns, mesmo sem nome.
- As frases de treino e de teste (detector, intenção, conversas de teste) são **inventadas pelo grupo**.
- As bases públicas usadas para treinar o modelo de tema (posts do Reddit) já são públicas e anônimas. Mesmo assim, nenhum post é copiado para o relatório, os slides ou a demonstração.
- Conversas feitas no site durante os testes são apagadas antes da entrega. O banco `dados/*.db` nunca vai para o GitHub (já está no `.gitignore`).
- Na avaliação com pessoas, quem avalia são os próprios integrantes, e isso fica registrado como limitação.

## 5. Texto do aviso inicial (site)

Aparece antes da primeira conversa. A pessoa precisa clicar em "Entendi" para começar. O Integrante 5 coloca no site.

> **Antes de começar**
>
> O mAInd é uma inteligência artificial feita por estudantes para te ouvir e te ajudar a entender o que você está sentindo.
>
> - **Ele não é uma pessoa nem um profissional de saúde.** Não faz diagnóstico, não indica remédio e não substitui psicólogo ou médico.
> - **Não é um serviço de emergência.** Se você está pensando em se machucar ou corre perigo, ligue agora para o **CVV (188)**, gratuito e 24 horas, ou para o **SAMU (192)**.
> - **Sobre suas mensagens:** a conversa fica guardada só neste servidor, para o mAInd lembrar do que você disse, e você pode apagá-la quando quiser no botão "Apagar conversa". Para escrever as respostas, suas mensagens passam pelo Gemini, um serviço de IA do Google, que pode usá-las para melhorar os próprios produtos. Evite colocar seu nome, endereço ou outros dados pessoais.
>
> [Entendi]

## 6. Limitações éticas do projeto (para o relatório)

- **Não é um produto clínico.** O mAInd não foi validado por profissionais de saúde nem testado com pessoas em sofrimento real. Ele é um projeto acadêmico.
- **O detector de crise pode errar** nos dois sentidos. O alarme falso foi aceito como preço por não deixar passar crises, mas nenhum detector encontra 100% das crises reais. As frases de treino foram inventadas pelo grupo, e o jeito real de falar é mais variado.
- **A revisão da saída usa regras.** Ela barra o que conhece (nomes de remédio, frases de diagnóstico e promessa), mas uma resposta inadequada escrita de outro jeito pode passar.
- **Dependência de uma IA externa**, que o grupo não controla: ela pode mudar de comportamento, sair do ar ou guardar dados.
- **Viés dos dados**: o modelo de tema aprendeu com posts em inglês de fóruns do Reddit. O tema de cada post é o fórum onde foi publicado, não um diagnóstico.
- **A avaliação com pessoas foi feita pelo próprio grupo**, que conhece o bot e pode ser menos crítico.
- **Só português do Brasil e só texto.** Pessoas com outras formas de se expressar podem ser mal atendidas.
