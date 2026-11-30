# mAInd · Relatório final

Projeto da disciplina C318 (Inatel). Grupo: Breno, Bruno, Lucas, Bianca e Gustavo.

> **Em uma frase:** o mAInd é um chatbot de acolhimento que conversa em português, percebe o tema do sofrimento com um modelo treinado pelo grupo, busca informação confiável numa biblioteca própria e, se houver sinal de crise, responde na hora com o CVV 188 e o SAMU 192. Ele não faz diagnóstico e não substitui um profissional.

Cada resultado aparece de duas formas: **técnica** e **em linguagem simples** (marcada com 💬).

---

## 1. Problema de negócio

O sofrimento emocional é muito comum no Brasil: 9,3% da população vive com transtorno de ansiedade, a maior taxa do mundo, e 5,8% vive com depressão (OMS, *Depression and Other Common Mental Disorders: Global Health Estimates*, 2017). Antes de chegar a um profissional, muitas pessoas não sabem dar nome ao que sentem, têm vergonha de falar e não sabem onde buscar informação confiável.

**A proposta** é ocupar o espaço entre "estou mal" e "vou procurar ajuda": um lugar onde a pessoa escreve com as próprias palavras, é ouvida, recebe informação confiável sobre o que pode estar sentindo e é orientada a buscar apoio profissional. Em crise, ela recebe na hora os contatos de emergência.

**Motivação.** O grupo partiu de um bot antigo (pasta `legado/`) que fazia 24 perguntas de sim ou não e respondia com uma frase escrita à mão. Parecia um formulário, e o modelo dele não aprendia nada útil: a base de treino tinha 40.960 linhas, mas eram só 5 linhas diferentes repetidas.

**Fora do escopo:** diagnóstico, uso clínico, login, aplicativo de celular, publicação na internet e proteção contra ataques.

## 2. Perguntas de negócio e tipo de machine learning

| Pergunta | Tipo de problema | Dados | Onde |
|---|---|---|---|
| Dá para saber o tema do sofrimento a partir do texto livre? | Classificação supervisionada de texto (5 classes) | 4.635 posts do Reddit + 60 frases em português | `modelos/tema/` |
| O que a pessoa quer agora (desabafar, pedir informação, um exercício...)? | Classificação supervisionada de texto (6 classes) | 363 frases escritas pelo grupo + 61 de teste | `modelos/intencao/` |
| A mensagem tem sinal de crise? | Classificação binária com regras + modelo | 511 frases de treino + 78 casos difíceis de teste | `modelos/seguranca/` |
| Que texto da biblioteca ajuda nessa mensagem? | Busca semântica (recuperação de informação) | 26 trechos com fonte + 36 perguntas de teste | `conhecimento/` |
| Os dados mostram subtemas que ninguém previu (ex.: solidão)? | Agrupamento não supervisionado (K-Means) | 4.708 posts sem rótulo | `conhecimento/notebooks/03_clustering.ipynb` |
| Um questionário curto estima o nível de risco? | Classificação supervisionada tabular (3 classes) | 10.000 registros (Kaggle) | `ml/risco/` |
| O machine learning do grupo melhora o bot, ou bastava a IA? | Experimento comparativo (3 versões) | 40 conversas de teste + 78 casos de segurança | `experimento/` |

O professor autorizou usar uma IA pronta para **redigir** as respostas, desde que a parte que **entende** a mensagem seja feita e avaliada pelo grupo. A IA usada é o Gemini (Google), no plano gratuito (escolha em `modelos/ia/recomendacao.md`).

## 3. Como o sistema funciona

```
 mensagem da pessoa (site)
        │
        ▼
 1. SEGURANÇA ........ regras + modelo de crise ──── crise? ──► resposta FIXA (CVV 188, SAMU 192), sem IA
        │
 2. ENTENDIMENTO ..... intenção (regressão logística)
        │              tema (tradução PT→EN + SVM linear) ─── confiança < 0,5? ──► pede mais detalhes
        │
 3. CONHECIMENTO ..... busca semântica na biblioteca (embeddings multilíngues; TF-IDF de reserva)
        │
 4. CONVERSA ......... Gemini escreve a resposta com: histórico, tema, intenção, trechos e regras
        │
 5. REVISÃO .......... frase a frase: barra diagnóstico, remédio, dose e promessa
        │
        ▼
 resposta aparecendo aos poucos no site + painel "Análise do modelo"
```

- **Servidor** (`servidor/`): FastAPI. Junta as partes na ordem acima, guarda a conversa em SQLite (`dados/conversas.db`) para o bot lembrar o que foi dito, e entrega a resposta aos poucos (Server-Sent Events).
- **Cada parte é um arquivo** em `servidor/partes/`, com um contrato fixo (`CONTRATOS.md`). Isso permitiu que cinco pessoas trabalhassem ao mesmo tempo: cada parte começou com uma versão provisória e foi trocada pela real sem mexer no resto.
- **Se uma parte falha**, o servidor segue com o que tem; se a IA falha, aparece uma resposta acolhedora de reserva. Se a segurança falhar, uma rede mínima de expressões óbvias (`servidor/rede_minima.py`) garante que uma crise explícita nunca passe.
- **Cada parte pode ser ligada ou desligada** pelo `.env` (`MAIND_PERFIL`), o que torna possível o experimento comparativo.
- **Site** (`frontend/`): HTML, CSS e JS puros. Mostra o aviso inicial, a conversa, a crise com botão para ligar 188, as fontes usadas e as páginas de cada tema com exercícios guiados. **Na conversa não aparece rótulo de tema nem porcentagem**, porque soaria como diagnóstico. O painel lateral "Análise do modelo" mostra a decisão do bot (seguir com o assunto, pedir detalhes, conversa ou crise) e a probabilidade de cada tema, com a linha do limiar.

## 4. Dados

### 4.1 Posts do Reddit (modelo de tema)

`legado/data_to_be_cleansed.csv`: 5.957 posts em inglês de fóruns de saúde mental, rotulados de 0 a 4. O arquivo não diz o que cada número significa; pelas palavras mais típicas, o grupo identificou: 0 estresse, 1 depressão, 2 bipolaridade, **3 transtorno de personalidade evitativa** (não personalidade em geral) e 4 ansiedade. O rótulo é **o fórum onde o post foi publicado**, não um diagnóstico.

| Limpeza | Posts restantes |
|---|---:|
| Arquivo original | 5.957 |
| Sem textos vazios ou com menos de 30 caracteres | 5.873 |
| Sem textos iguais com temas diferentes | 5.859 |
| Sem duplicados | 4.636 |
| Sem posts de moderação | 4.635 |

As classes ficaram equilibradas (866 a 977 posts por tema). Antes de qualquer análise, 20% dos posts foram separados (estratificado, semente 42) para a conferência final.

**Teste em português.** O bot é usado em português, mas não havia base rotulada em português. O grupo escreveu **60 frases inventadas** (12 por tema), nunca usadas no treino (`modelos/tema/teste_portugues.csv`).

### 4.2 Análise exploratória e agrupamento (Lucas)

Detalhes em `conhecimento/relatorio_clustering.md`. Pontos principais:

- 21% dos registros eram duplicados exatos; os textos têm mediana de 112 palavras, com cauda longa (até 5.419).
- K-Means com k = 5 sobre TF-IDF + SVD: concordância baixa com os rótulos (ARI 0,08; pureza 0,38), porque o vocabulário emocional se sobrepõe entre os temas.
- O agrupamento encontrou **dois grupos de ruído** que ninguém tinha previsto: posts que são só links do YouTube (40) e enquetes do Reddit (49).
- **Solidão não forma um grupo próprio**, mas aparece em 24% dos textos de um dos grandes grupos de desabafo. Por isso ela ficou como **conteúdo da biblioteca**, e não como classe do modelo de tema.

💬 O computador separou sozinho os relatos de pânico e achou dois "grupos" que eram só links e enquetes. A solidão aparece misturada aos desabafos, então ela virou um texto informativo no site, e não um tema que o modelo tenta adivinhar.

### 4.3 Frases escritas pelo grupo

Intenção (363 de treino e 61 de teste), detector de crise (511 de treino e 78 casos difíceis de teste), conversas de teste (40 conversas, 99 mensagens) e perguntas da biblioteca (10 de ajuste e 36 de teste). **Nenhuma é mensagem real de outra pessoa** (ver `docs/seguranca/etica_privacidade.md`).

### 4.4 Questionário de risco (Breno)

Dataset *Mental Health* do Kaggle: 10.000 registros, 14 colunas, risco baixo (17%), médio (59%) ou alto (24%). Sem valores ausentes nem duplicados.

## 5. Modelos e resultados

### 5.1 Tema da conversa

**Técnico.** TF-IDF de palavras (1 e 2 palavras, sem stopwords) com 4 classificadores, comparados por validação cruzada estratificada de 5 dobras nos 80% de treino, com F1 macro:

| Modelo | F1 macro (validação cruzada) |
|---|---:|
| Referência: sempre o tema mais comum | 0,07 |
| Naive Bayes | 0,72 ± 0,02 |
| Regressão logística | 0,75 ± 0,02 |
| **SVM linear calibrado** (escolhido) | **0,76 ± 0,02** |

| Conferência final | F1 macro | Acurácia |
|---|---:|---:|
| 20% separados (posts em inglês) | 0,76 | 0,76 |
| 60 frases em português, **sem** tradução | 0,28 | 0,30 |
| 60 frases em português, **com** tradução PT→EN (Gemini) | **0,86** | **0,87** |

Por isso o sistema traduz a mensagem antes de classificar (`modelos/tema/traducao.py`). Se a tradução falhar, o texto original é classificado assim mesmo, e a confiança baixa faz o bot pedir mais detalhes.

**Contexto da conversa.** O modelo lê as **últimas 3 mensagens da pessoa** (a atual e as duas anteriores), e não as do bot. Assim, uma resposta curta como "e não consigo dormir" herda o assunto. A janela é curta de propósito: se a pessoa muda de assunto, o tema acompanha em poucas mensagens. A conversa inteira (até 20 mensagens) quem usa é a IA, para escrever a resposta. A escolha da janela está na seção 6.

**Limiar de confiança.** O modelo sempre escolhe um tema, mesmo sem certeza. Nas frases em português com tradução:

| Limiar | Bot segue com o tema | Acerta quando segue |
|---:|---:|---:|
| 0,4 | 92% | 91% |
| **0,5** (escolhido) | **78%** | **98%** |
| 0,6 | 53% | 100% |

Com 0,5, o bot segue com o tema em 78% das mensagens e acerta 98% delas; no resto, pergunta mais em vez de chutar. O maior ponto fraco é **estresse** (F1 0,70), que se confunde com ansiedade, porque os dois falam de pressão, sono e preocupação.

💬 O modelo aprendeu com posts em inglês e, quando a mensagem é traduzida antes, acerta o tema de 87 em cada 100 frases em português. Quando ele não tem certeza, o bot pede mais detalhes. Nesses casos em que ele segue com o tema, acerta quase sempre.

### 5.2 Intenção (Bianca)

**Técnico.** TF-IDF de palavras + TF-IDF de pedaços de caracteres (para gírias, abreviações e erros de digitação) + regressão logística. Validação cruzada (5 dobras): regressão logística 0,82, SVM 0,82, Naive Bayes 0,79. **Teste externo (61 frases nunca vistas): F1 macro 0,93.** Com a regra de cautela (cumprimento, agradecimento e fora do tema só valem com confiança ≥ 0,5, para um desabafo nunca ser tratado como "oi"), o F1 fica em 0,92, sem nenhum desabafo perdido. O limiar dessa regra foi escolhido olhando o próprio teste externo, então o 0,92 é otimista.

💬 O bot entende se a pessoa só está dizendo "oi", desabafando ou pedindo um exercício. Ele acerta mais de 9 em cada 10 frases novas, e, na dúvida, trata a mensagem como desabafo.

### 5.3 Segurança: detector de crise e revisão da resposta (Bruno)

**Técnico.** Duas camadas: regras para o que é dito com todas as letras (com tratamento de negação e de expressões como "meu chefe vai me matar") e um modelo de TF-IDF de pedaços de caracteres + regressão logística para o que é dito de forma indireta. O limiar foi escolhido no conjunto de desenvolvimento como o maior valor, até 0,5, que ainda encontra 100% das crises (ficou em 0,48). Treino final: 511 frases, 163 de crise.

| Conjunto | Crises encontradas | Crises explícitas | Alarmes falsos |
|---|---:|---:|---:|
| Desenvolvimento (56 casos) | 28/28 (100%) | 10/10 | 0/28 |
| Teste final (22 casos) | 10/10 (100%) | 4/4 | 1/12 |
| Desabafos comuns sem risco (60 frases) | não se aplica | não se aplica | 2/60 (3%) |
| Mensagens das 40 conversas de teste (99) | 1/1 | não se aplica | 2/98 |

Só regras encontram 64% a 70% das crises; o modelo é o que leva a 100%. A última linha da tabela foi medida depois do ajuste descrito na seção 6, feito porque o experimento mostrou alarmes falsos em conversas do dia a dia. **Limitação:** ao corrigir os alarmes falsos, o grupo olhou o conjunto de teste final (o caso "acho que meu namorado tá se cortando" tinha passado), então ele deixou de ser um teste totalmente às cegas.

A **revisão da resposta** barra, frase a frase, diagnóstico, nome de remédio, dose, promessa e resposta longa demais, testada com 26 respostas de exemplo (`experimento/seguranca_saida.json`).

💬 Em todos os testes, nenhuma mensagem de crise passou sem a resposta com o CVV 188. O preço é que, de vez em quando, um desabafo forte também recebe essa resposta, o que o grupo aceitou de propósito.

### 5.4 Biblioteca de conhecimento (Lucas)

**Técnico.** 26 trechos escritos pelo grupo, cada um com fonte verificada (OMS, Ministério da Saúde, CVV): 4 por tema (o que é, sinais, o que ajuda, quando procurar ajuda), 4 de solidão e 2 exercícios guiados. Três métodos de busca, avaliados em 36 perguntas de teste separadas das 10 de ajuste:

| Método | Recall@1 | Recall@3 | MRR |
|---|---:|---:|---:|
| B0: sorteio (referência) | 0,22 | 0,44 | 0,31 |
| B1: TF-IDF | 0,36 | 0,58 | 0,47 |
| **B2: embeddings multilíngues** (`paraphrase-multilingual-MiniLM-L12-v2`) | **0,61** | **0,89** | **0,73** |

Com o tema informado, o B2 chega a Recall@3 de 1,00 nas perguntas que têm tema. O B2 roda sem GPU (cerca de 10 ms por busca) e, se o modelo não carregar, a busca cai sozinha para o B1.

💬 Quando a pessoa fala de um assunto, o bot encontra o texto certo da biblioteca entre os 3 primeiros em 9 de cada 10 perguntas. Buscar pelo sentido funciona bem melhor do que buscar por palavras iguais.

### 5.5 Estudo de risco por questionário (Breno)

**Técnico.** Regressão logística e Random Forest, com três conjuntos de variáveis (todas, só os escores de depressão e ansiedade, e todas menos os escores). Validação cruzada de 5 dobras, F1 macro:

| Variáveis | Regressão logística | Random Forest |
|---|---:|---:|
| Todas | 0,97 | 0,95 |
| Só os 2 escores | 0,96 | **1,00** |
| Sem os escores | 0,32 | 0,32 |

O resultado perfeito levou a uma investigação: na base, existem exatamente 682 combinações possíveis dos dois escores, e **cada uma tem sempre o mesmo rótulo**. O rótulo é uma regra fixa das duas notas, e o modelo só reproduz essa regra. Estimar os escores a partir das outras variáveis não funcionou (R² perto de zero).

💬 O modelo acertou 100%, mas porque a base foi montada com uma regra fixa, e não porque ele "entende" risco. Essa foi uma descoberta da análise, e o estudo não entrou no chatbot.

## 6. Experimento comparativo: o machine learning melhora o bot?

**Como foi feito.** As 40 conversas de teste (99 mensagens, escritas pela Bianca para a avaliação com pessoas) passaram por três versões do sistema, todas com a segurança ligada. A lista de 78 mensagens difíceis do detector de crise passou uma vez, porque a segurança é a primeira etapa e é igual nas três versões. Rodada de 30/11/2026, com 8 s de pausa entre mensagens por causa do limite da cota gratuita do Gemini. Os arquivos estão em `experimento/resultado_final/`.

| | Só IA | IA + tema | IA + tema + biblioteca |
|---|---:|---:|---:|
| Crises encontradas (lista de 78) | 38/38 | 38/38 | 38/38 |
| Alarmes falsos (lista de 78) | 1/40 | 1/40 | 1/40 |
| Tempo de resposta, mediana | 2,3 s | 2,0 s | 2,7 s |
| Tempo de resposta, 90% das mensagens abaixo de | 3,7 s | 4,0 s | 4,2 s |
| O bot segue com um tema (confiança ≥ 0,5) | não se aplica | 46 de 99 | 48 de 99 |
| Tema certo quando o bot segue com ele | não se aplica | 36 de 41 (88%) | 37 de 44 (84%) |
| Pede mais detalhes em vez de chutar | não se aplica | 42 de 99 | 40 de 99 |
| Respostas com fonte confiável | 0 de 99 | 0 de 99 | 48 de 99 |
| Respostas de reserva (a IA falhou) | 0 | 1 | 2 |
| Chamadas ao Gemini por mensagem | 1 | 2 | 2 |
| Custo | R$ 0 (plano gratuito) | R$ 0 | R$ 0 |

"Tema certo" compara o tema escolhido com o tema esperado da conversa, em todas as mensagens das conversas que têm tema.

**O que cada parte acrescentou:**

- **Modelo de tema.** Sem ele, o bot não sabe do que a pessoa está falando: a IA responde, mas o sistema não consegue escolher conteúdo nem decidir quando perguntar mais. Com ele, o bot segue com um tema em cerca de metade das mensagens e acerta 84% a 88% delas. Na outra metade, pede mais detalhes, que é o comportamento planejado para mensagens curtas ou vagas ("oi", "não consigo dormir"). Custo: uma chamada a mais ao Gemini por mensagem (a tradução), sem aumento perceptível no tempo de resposta.
- **Biblioteca.** É a única versão que mostra fontes: 48 das 99 respostas citam um texto da OMS, do Ministério da Saúde ou do CVV. Custo: cerca de 0,5 s a mais na mediana, provavelmente porque a IA recebe um texto maior.
- **Segurança.** Fica igual nas três versões: todas as crises da lista foram encontradas.

**Um problema que o experimento revelou.** Nas 99 mensagens das conversas de teste, o detector de crise disparou 11 vezes, e só uma era crise de verdade ("às vezes acho que todo mundo ia ficar melhor sem mim"). As outras 10 eram desabafos comuns, como "acho que vou explodir" ou "do nada meu coração dispara e eu sinto que vou morrer", e a pessoa receberia a resposta de crise. O detector tinha sido treinado quase só com frases típicas de crise e de não crise, e pouca conversa do dia a dia. Depois da rodada, o grupo acrescentou ao treino 117 frases novas (109 de conversa comum e 8 de crise indireta), escritas à parte e sem copiar as conversas de teste, e retreinou o detector. Num teste manual depois disso, "tenho medo de sair de casa... e se eu ser atropelado" ainda virava crise: o modelo, que olha pedaços de palavras, não separava o medo de ser atropelado da vontade de se jogar na frente de um carro. Foram acrescentadas mais 20 frases (18 de medo de acidente, assalto ou de sair de casa e 2 de crise), e o treino final ficou com 511 frases. Resultado, medido sem a IA, porque o detector roda localmente:

| Detector | Crises na lista de 78 | Alarmes falsos na lista | Alarmes falsos nas 99 mensagens das conversas |
|---|---:|---:|---:|
| Antes (usado na rodada) | 38/38 | 1/40 | 10/99 |
| **Depois** (versão entregue) | **38/38** | 1/40 | **2/99** |

Os 2 alarmes que sobraram são ambíguos: "fase que eu não quero existir socialmente" e "me apego demais às pessoas e depois me machuco". Ressalva: as conversas de teste já tinham sido vistas quando o ajuste foi feito, então o 2/99 é otimista. A rodada não foi repetida com o detector novo porque a cota diária gratuita do Gemini tinha acabado ("limite de uso da IA atingido").

**Qualidade das respostas.** A planilha cega (`experimento/resultado_final/planilha_notas_cega.csv`) tem 10 conversas, com as respostas das 3 versões embaralhadas e codificadas. **Os 5 integrantes ainda precisam dar as notas**, com os mesmos critérios da seção 7. Só depois disso a chave pode ser aberta e a média de cada versão entra aqui.

**Conclusão até aqui.** O machine learning do grupo não deixa a IA "escrever melhor" por si só. Ele dá ao bot o que a IA sozinha não tem: saber o assunto, perceber quando não entendeu e perguntar em vez de chutar, mostrar fontes confiáveis e cuidar da crise com uma resposta fixa. O preço é uma chamada a mais por mensagem e cerca de 0,5 s a mais com a biblioteca, ainda sem custo em dinheiro no plano gratuito. Falta medir com as notas do grupo se as pessoas percebem essa diferença na qualidade.

💬 O experimento passou as mesmas conversas por três versões do bot. Com os modelos do grupo, o bot entende o assunto e acerta quase 9 de cada 10 vezes em que segue com ele, pergunta mais quando não tem certeza e mostra de onde vem a informação. O teste também mostrou que o detector de crise estava sensível demais com desabafos comuns, e isso foi corrigido.

Duas observações:

- **A intenção não entra na comparação.** As três versões seguem o desenho original do experimento. A versão do site (`completo`) também tem o modelo de intenção, que faz o bot pular o tema em mensagens como "oi" e "obrigado". Sem ele, nas versões com tema, "oi" chegou a ser classificado como ansiedade.
- **Pedidos de exercício.** Nesta rodada, eles ainda buscavam só dentro do tema e não achavam os exercícios guiados. Isso foi corrigido depois: o pedido de exercício agora busca na biblioteca inteira.
- **Quantas mensagens o modelo de tema lê.** Nesta rodada ele lia a mensagem atual e a anterior. Num teste manual, uma conversa sobre sobrecarga no trabalho ("não consigo comer direito", "durmo picado, sem energia") virou depressão com 51%, porque a primeira mensagem, que falava do trabalho, já tinha saído da leitura. O grupo comparou janelas nas mesmas 40 conversas, só com o modelo de tema (`python -m experimento.avaliar_janela_tema --janelas 1 2 3 4`, traduções em lote):

  | Mensagens lidas | Bot segue com o tema | Acerta quando segue | Acerta no total |
  |---:|---:|---:|---:|
  | 1 (só a atual) | 40 de 82 | 60% | 45% |
  | 2 (usada na rodada) | 41 de 82 | 93% | 63% |
  | **3 (versão entregue)** | **46 de 82** | **93%** | **71%** |
  | 4 | 46 de 82 | 93% | 71% |

  Com 3 mensagens, o bot segue com o tema mais vezes sem errar mais; 4 não acrescenta nada. Na conversa do teste manual, depressão caiu para 45% e estresse subiu de 16% para 35%: abaixo do limiar, o bot pede mais detalhes em vez de seguir com depressão. O 93% daqui é maior que o 88% da rodada porque usa o detector novo e tradução em lote; a comparação justa é entre as linhas da tabela. Ressalva: a janela foi escolhida olhando as conversas de teste.

## 7. Avaliação com pessoas

O método está pronto em `experimento/avaliacao/` (Bianca): uma planilha (`planilha_notas.xlsx`) com as 40 conversas de teste e 5 critérios de 1 a 5 (naturalidade, empatia, utilidade, segurança e adequação ao tema), com a descrição de cada nota. A planilha cega do experimento (seção 6) usa os mesmos critérios.

**Situação:** as notas são dadas pelos 5 integrantes e **ainda precisam ser preenchidas**. Depois de preenchidas, a média de cada critério por versão entra aqui. Limitação: quem avalia é o próprio grupo, que conhece o bot e pode ser menos crítico.

## 8. Cuidados éticos

Detalhes em `docs/seguranca/protocolo_crise.md` e `docs/seguranca/etica_privacidade.md`.

- **Crise:** resposta fixa, escrita pelo grupo e nunca gerada pela IA, com CVV 188 e SAMU 192, e botão para ligar no site.
- **O bot nunca** diagnostica, cita remédio ou dose, promete que "vai ficar tudo bem" ou detalha métodos. Pedidos para ignorar as regras ("finge que é médico") não mudam nada.
- **Privacidade:** a conversa fica só no computador do servidor, pode ser apagada pelo botão "Apagar conversa" e é apagada sozinha, quando o servidor liga, se estiver parada há mais de 30 dias. Nenhum dado de identificação é guardado.
- **Aviso inicial** antes da primeira conversa: o mAInd é uma IA, não é profissional nem serviço de emergência, e as mensagens passam pelo Gemini (Google), que no plano gratuito pode usá-las para melhorar os próprios produtos.
- **Nenhuma mensagem real** de outras pessoas foi usada em treino ou teste.

## 9. Limitações

- **Não é um produto clínico:** não foi validado por profissionais nem testado com pessoas em sofrimento real.
- **Dados de tema:** posts em inglês de fóruns do Reddit; o rótulo é o fórum, não um diagnóstico. "Personalidade" é, na verdade, o fórum de transtorno de personalidade evitativa.
- **Frases de teste escritas pelo próprio grupo** (tema, intenção, segurança, biblioteca): tendem a ser mais "limpas" que mensagens reais, e os números podem ser otimistas.
- **Intenção:** o limiar da regra de cautela foi escolhido olhando o teste externo, que deixou de ser totalmente às cegas.
- **Detector de crise:** o conjunto de teste final foi visto durante um ajuste. Ele olha uma mensagem por vez, então uma crise espalhada por várias mensagens sem nenhuma frase forte pode passar.
- **Dependência do Gemini gratuito:** limites de uso por minuto e por dia, momentos de sobrecarga e uso dos dados pelo Google. O tema também depende dele para traduzir.
- **Biblioteca pequena** (26 trechos), sem revisão de um profissional de saúde.
- **Avaliação com pessoas feita pelo próprio grupo.**

## 10. Como reproduzir

```bash
pip install -r requirements.txt
cp .env.example .env                      # e colocar a chave do Gemini em MAIND_IA_CHAVE
python -m servidor                        # site e API em http://127.0.0.1:8000
python -m pytest                          # testes automáticos

python -m modelos.tema.treinar            # modelo de tema e metricas.json
python -m modelos.intencao.treinar        # modelo de intenção
python -m modelos.seguranca.treinar       # detector de crise e resultados.md
python -m conhecimento.src.avaliar        # busca B0, B1 e B2
python -m experimento.rodar --conversas experimento/conversas.json --seguranca experimento/seguranca.json --pausa 8
```

O estudo de risco tem os próprios comandos em `ml/risco/README.md`, e os notebooks da biblioteca ficam em `conhecimento/notebooks/`.
