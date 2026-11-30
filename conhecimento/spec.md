# SPEC · Biblioteca de conhecimento (Integrante 3)

> **O quê e por quê.** Nada de "como" aqui (isso vai no `plan.md`).
> Fontes: `TAREFAS.md` (divisão do trabalho), `CONTRATOS.md` (interface), `Projeto_C318.pdf` (escopo do professor).
> Itens marcados com **[PROPOSTA]** são sugestões minhas que ainda precisam de decisão do grupo ou do professor.

## 1. Contexto

O mAInd é um chatbot de acolhimento (ansiedade, depressão, estresse etc.). Ele **não diagnostica** e não substitui profissional. Cada mensagem passa por 5 etapas; a minha é a **etapa 3, Conhecimento**: dado o que a pessoa disse (e o tema, se houver), devolver trechos confiáveis em português, com fonte, para a IA usar na resposta.

Por que existe: sem uma biblioteca revisada, a IA pode errar ou inventar informação de saúde mental. Com ela, cada informação tem origem conhecida e aparece com link no site.

## 2. Objetivos

**Negócio**
- A pessoa recebe informação correta e acolhedora, com fonte visível.
- O bot encontra o conteúdo certo mesmo quando a pessoa não usa as palavras do texto.

**Ciência de dados (o que o professor avalia)**
- Mostrar, com números, que a busca funciona e é melhor que uma referência simples.
- Fazer uma análise não supervisionada dos textos e interpretar o que ela revela.

## 3. Perguntas de negócio

| ID | Pergunta | Respondida por |
|---|---|---|
| PN1 | O bot acha o trecho certo quando a pessoa descreve o sentimento com as próprias palavras? | RF-03, RF-04 (Recall@3) |
| PN2 | A busca por significado é melhor que a busca por palavras? Vale a complexidade? | RF-04 (baseline vs. embeddings) |
| PN3 | Os dados mostram subtemas ou um grupo de "solidão" que ninguém previu? | RF-05 |
| PN4 | Onde a busca falha, e isso é perigoso (trecho errado de saúde)? | RF-04 (análise de erros) |

## 4. Enquadramento do problema (pedido pelo PDF do professor)

| Parte | Tipo de aprendizagem |
|---|---|
| Busca do trecho certo | Recuperação de informação, avaliada com um gabarito (supervisionada) |
| Análise dos textos | **Não supervisionada: clusterização + redução de dimensionalidade** |
| Preparação dos textos | **Análise exploratória de dados** |

## 5. Requisitos funcionais

- **RF-01 Biblioteca.** Um texto em português por tema: ansiedade, depressão, estresse, bipolaridade, personalidade e solidão. Cada um tem: o que é, sinais comuns, o que costuma ajudar, quando procurar profissional.
  - Linguagem simples e acolhedora; sem diagnóstico, sem remédio, sem promessa.
  - **Todo trecho aprovado tem `fonte_url` verificado** (CVV, Ministério da Saúde, OMS, SUS). Se a fonte ainda não estiver confirmada, deixar o campo vazio e marcar `TODO: conferir fonte`; o trecho continua rascunho e não conta como conteúdo completo.
  - Escrito com palavras do grupo (nada copiado das fontes).
  - Revisado por **outra pessoa** do grupo antes de valer.
- **RF-02 Fonte única.** Site e bot usam o **mesmo conteúdo** (hoje `frontend/assets/js/temas.js`). Não podem existir duas versões. Combinar com o Integrante 5.
- **RF-03 Busca.** Implementar `buscar(consulta, tema, k=3) -> list[Trecho]` conforme `CONTRATOS.md`.
  - Funciona por significado ("meu coração dispara do nada" chega em ansiedade).
  - Aceita `tema=None`.
  - Devolve até `k` trechos, do mais para o menos relevante.
- **RF-04 Avaliação da busca.** Mínimo de **30 perguntas de teste** (escritas pelo grupo, nunca usadas para ajustar a busca) com o trecho certo conhecido. Meta inicial: o trecho certo no top-3 em **≥ 80%** dos casos. Comparar com uma referência simples. Analisar os casos de falha.
- **RF-05 Análise sem rótulos.** Agrupar os textos por semelhança, sem usar o tema. Entregar ao menos 1 gráfico e uma interpretação escrita: o que cada grupo parece ser, se bate com os temas conhecidos, se existe grupo de solidão, o que muda (ou não) no projeto.
- **RF-06 Exercícios guiados.** Dois exercícios curtos, passo a passo, em tom acolhedor: um de respiração e um de atenção ao presente. Disponíveis para a busca quando a pessoa pede um exercício.
- **RF-07 Demonstração e plano B.** Roteiro (o que mostrar, ordem, o que falar) com um caso de crise e um em que o bot pede mais detalhes. Plano B: vídeo gravado da tela e conversas de exemplo. Checklist pré-apresentação. Ensaio ao menos uma vez.
- **RF-08 Conferência final.** O projeto roda do zero em outro computador seguindo só o README; sem chaves ou senhas no repo; relatório coerente com o código; análises reproduzíveis; o que ficou de fora está registrado. Envio ao professor no formato e prazo pedidos.

## 6. Requisitos não funcionais

- **RNF-01** Índice carregado **uma vez**, na importação do módulo, não a cada chamada.
- **RNF-02 [PROPOSTA]** Latência da busca < 1 s por chamada (mesma meta do tema; a etapa fica na conversa ao vivo).
- **RNF-03** Se algum recurso falhar (modelo de embeddings indisponível, por exemplo), `buscar` não pode derrubar a conversa: cair numa busca mais simples ou levantar erro que o servidor já trata.
- **RNF-04** Reprodutível: qualquer pessoa do grupo roda as avaliações e chega aos mesmos números (sementes fixas, versões das bibliotecas no `requirements.txt`).
- **RNF-05** Funciona na máquina do professor, sem GPU e sem chave de API para a busca. **[PROPOSTA]**

## 7. Interfaces

**Contrato (já definido por `CONTRATOS.md`, não mudar sem combinar com o Integrante 5):**

```python
def buscar(consulta: str, tema: str | None, k: int = 3) -> list[Trecho]
# Trecho(titulo: str, texto: str, fonte_url: str, tema: str | None)
```

Ao entregar a versão real: `PROVISORIO = False` e atualizar `DESCRICAO` em `servidor/partes/conhecimento.py`.

**Com quem combinar**

| Com quem | O quê |
|---|---|
| Integrante 5 | Onde mora o conteúdo compartilhado; como o site consome; como os exercícios aparecem |
| Integrante 4 | Como os trechos chegam à IA; quando o bot oferece exercício |
| Integrante 1 | "Solidão" entra no modelo de tema ou só conteúdo; entrega da base limpa para o clustering |

## 8. Fora do escopo

Diagnóstico; conteúdo clínico; qualquer texto sem fonte; login, ataques, app de celular, deploy público (conforme `TAREFAS.md`).

## 9. Critérios de aceite

| Critério | Medida |
|---|---|
| Biblioteca completa | 6 temas, todos com fonte e revisados por outra pessoa |
| Busca | Recall@3 ≥ 80% nas ≥ 30 perguntas de teste e melhor que a referência simples |
| Análise de erros | Documentada, com ao menos os casos de falha listados e a causa provável |
| Clustering | ≥ 1 gráfico + interpretação escrita, reproduzível |
| Integração | `PROVISORIO = False`, testes automáticos passando, sistema roda com o perfil `ia_tema_conhecimento` |
| Entrega | Passo a passo do README funciona em outra máquina |

## 10. Riscos

| Risco | Impacto | Mitigação |
|---|---|---|
| Biblioteca pequena demais deixa a busca "fácil" e a métrica sem sentido | Resultado pouco convincente | Dividir cada tema em vários trechos; perguntas de teste difíceis e variadas |
| Perguntas de teste escritas por quem escreveu os textos (vazamento) | Recall inflado | Pedir a outra pessoa para escrever parte delas; não ajustar a busca olhando o teste |
| Dependências pesadas (embeddings) atrapalham rodar na máquina do professor | Entrega não roda | Medir tamanho; ter caminho de fallback leve |
| Base do Integrante 1 atrasa | Clustering parado | Começar com `legado/data_to_be_cleansed.csv` (inglês) e trocar depois |
| Cotas das IAs estouram | Atraso | Tarefas pequenas no `tasks.md`, com contexto mínimo por tarefa |

## 11. Questões em aberto

- [x] "Solidão" entra no modelo de tema? (decidir com o Integrante 1)
- [ ] Como a intenção `pedir_exercicio` chega à busca, cujo contrato não recebe intenção? (alinhar com 4 e 5 sem alterar `buscar()`)
- [ ] Embeddings pré-treinados contam como "modelo do grupo" para o professor? (levar à mentoria)
- [ ] O PDF recomenda grupos de até 4 e vocês são 5; vale confirmar com o professor.
- [ ] Data de apresentação e prazo final definidos pela turma?

### Decisão T-0.1

- O conteúdo compartilhado fica em `conhecimento/biblioteca/`.
- `frontend/assets/js/temas.js` será gerado a partir da biblioteca.
- O formato atual de `Trecho` e a assinatura de `buscar()` estão aprovados.

### Decisão T-0.2

- "Solidão" não entra no modelo de classificação supervisionada de tema (mantendo os 5 temas em `servidor/contratos.py`). Fica apenas como conteúdo informativo na biblioteca (`conhecimento/biblioteca/solidao.md`, RF-01) e recuperável pela busca (`RF-03`).
- A base de dados limpa pelo Integrante 1 chegará no meio do projeto (Fase 4); até o recebimento, o Integrante 3 utiliza `legado/data_to_be_cleansed.csv` como ponto de partida para EDA e clustering (D6, T-4.1).

### Decisão T-0.3

- Exercícios são marcados com o prefixo "Exercício:" no título do trecho.
- O bot oferece exercícios quando a intenção classificada pelo Integrante 4 for `pedir_exercicio`. Como `buscar()` não recebe intenção, o fluxo que leva esse pedido à busca precisa ser alinhado com os Integrantes 4 e 5, sem alterar o contrato.
