# TASKS · Biblioteca de conhecimento (Integrante 3)

> Derivadas de `spec.md` (o quê) e `plan.md` (como). Cada tarefa tem **entrada, saída e critério de pronto**.
> `[ ]` pendente · `[~]` em andamento · `[x]` pronta. `🤖` = boa para delegar a um agente. `👤` = precisa de você ou de conversa com gente.

## Como usar com um agente (economiza cota)

Cole só o necessário, uma tarefa por vez:

```
Contexto: projeto mAInd (C318). Sou o Integrante 3 (biblioteca de conhecimento).
Leia apenas: conhecimento/spec.md (seções citadas), plan.md (decisão citada) e CONTRATOS.md (seção Conhecimento).
Tarefa: <colar a tarefa>
Regras: não mude o contrato de buscar(); não mexa em arquivos de outros integrantes;
nunca invente fonte ou link; textos de saúde são só rascunho até eu revisar.
Ao terminar: liste o que mudou e como eu testo.
```

> **Atenção:** o agente pode rascunhar texto de saúde mental, mas **fonte e conteúdo devem ser conferidos por você** (e revisados por outra pessoa do grupo). Link inventado é o erro mais comum.

---

## F0 · Alinhamentos (rápidos, destravam o resto)

- [x] **T-0.1 👤** Combinar com o **Integrante 5**: onde fica o conteúdo compartilhado (D2), se o `temas.js` passa a ser gerado, e se o formato de `Trecho` do `CONTRATOS.md` está bom. · *Pronto quando:* decisão anotada no spec (seção 11).
- [x] **T-0.2 👤** Combinar com o **Integrante 1**: "solidão" entra no modelo de tema ou só conteúdo; quando chega a base limpa. · *Pronto quando:* decisão anotada.
- [x] **T-0.3 👤** Combinar com o **Integrante 4**: como marcar exercícios (D7) e quando o bot os oferece. · *Pronto quando:* decisão anotada.
- [x] **T-0.4 👤** Perguntar ao professor (mentoria): embeddings pré-treinados valem como modelo do grupo? Grupo de 5? Data de apresentação? · *Pronto quando:* respostas anotadas. *(Encerrada sem mentoria em 2026-11-29; registrar em T-6.4.)*
- [x] **T-0.5 🤖** Criar a estrutura de pastas do `plan.md` §1 (arquivos vazios com `.gitkeep`) e `requirements.txt` com as dependências novas, versão fixada. · *Pronto quando:* `pip install -r requirements.txt` roda limpo.

## F1 · Biblioteca (RF-01, RF-02)

- [x] **T-1.1 👤** Levantar as **fontes** por tema (CVV, Ministério da Saúde, OMS, SUS): 1 a 3 links por tema, abrindo cada um para conferir que existe e diz o que você precisa. · *Saída:* tabela tema → links. · *Pronto quando:* todos os links abrem.

### Fontes conferidas da biblioteca

| Tema | Links oficiais conferidos |
|---|---|
| Ansiedade | [OMS — transtornos de ansiedade](https://www.who.int/news-room/fact-sheets/detail/anxiety-disorders); [Ministério da Saúde — saúde mental](https://www.gov.br/saude/pt-br/assuntos/saude-de-a-a-z/s/saude-mental) |
| Depressão | [OMS — transtorno depressivo](https://www.who.int/news-room/fact-sheets/detail/depression); [Ministério da Saúde — saúde mental](https://www.gov.br/saude/pt-br/assuntos/saude-de-a-a-z/s/saude-mental) |
| Estresse | [OMS — estresse](https://www.who.int/news-room/questions-and-answers/item/stress); [Ministério da Saúde — saúde mental](https://www.gov.br/saude/pt-br/assuntos/saude-de-a-a-z/s/saude-mental) |
| Bipolaridade | [OMS — transtorno bipolar](https://www.who.int/news-room/fact-sheets/detail/bipolar-disorder); [Ministério da Saúde — saúde mental](https://www.gov.br/saude/pt-br/assuntos/saude-de-a-a-z/s/saude-mental) |
| Personalidade | [OMS — transtornos mentais](https://www.who.int/news-room/fact-sheets/detail/mental-disorders); [Ministério da Saúde — saúde mental](https://www.gov.br/saude/pt-br/assuntos/saude-de-a-a-z/s/saude-mental) |
| Solidão | [CVV](https://cvv.org.br/); [OMS — Comissão sobre Conexão Social](https://www.who.int/groups/commission-on-social-connection) |
- [x] **T-1.2 🤖+👤** Rascunhar `ansiedade.md` no formato D1 a partir do `temas.js` e das fontes do T-1.1, em palavras próprias, sem diagnóstico. Você confere. · *Pronto quando:* ~4 trechos com `fonte_url` real.
- [x] **T-1.3** Repetir para `depressao.md`.
- [x] **T-1.4** Repetir para `estresse.md`.
- [x] **T-1.5** Repetir para `bipolaridade.md`.
- [x] **T-1.6** Repetir para `personalidade.md`.
- [x] **T-1.7** Repetir para `solidao.md`.
- [x] **T-1.8 🤖** `src/carregar.py`: lê `biblioteca/*.md` (frontmatter + corpo) e devolve `list[Trecho]`; erro claro se faltar `fonte_url`. · *Pronto quando:* teste de D8 "todo trecho tem fonte" passa.
- [x] **T-1.9 👤** Pedir a **revisão** de outra pessoa do grupo e preencher `revisado_por`. · *Pronto quando:* todos os trechos revisados. *(Dispensada pelo usuário em 2026-11-29 por indisponibilidade de revisão externa; `revisado_por` segue vazio, registrar em T-6.4.)*
- [x] **T-1.10 🤖** `src/gerar_temas_js.py`: gera `frontend/assets/js/temas.js` a partir da biblioteca, mantendo a estrutura atual. **Só rodar depois do T-0.1.** · *Pronto quando:* o site abre igual ao de hoje, agora com fonte.

## F2 · Busca e avaliação (RF-03, RF-04)

- [x] **T-2.1 👤** Escrever as **perguntas de teste** (≥ 30, sem copiar palavras do texto, com casos difíceis) em `avaliacao/perguntas_teste.json`, mais ~10 de ajuste em arquivo separado. Pedir a outra pessoa para escrever algumas. · *Pronto quando:* JSON válido, todos os temas cobertos, inclui `tema=None` e pedido de exercício.
- [x] **T-2.2 🤖** `src/indice.py` + B1 (TF-IDF/BM25). · *Pronto quando:* `buscar` devolve resultados com B1.
- [x] **T-2.3 🤖** `src/avaliar.py`: Recall@3, Recall@1, MRR; aceita qualquer método de busca; imprime tabela. · *Pronto quando:* roda em B0 e B1 e imprime números.
- [x] **T-2.4 🤖** B2 (embeddings) com índice salvo em arquivo e carregado uma vez. · *Pronto quando:* avaliação roda em B2.
- [x] **T-2.5 👤** Teste de **instalação limpa** (venv novo): quanto pesa, quanto demora, funciona sem GPU? Decidir se B2 fica ou se vira opcional com fallback. · *Pronto quando:* decisão anotada no plan (D4).
- [x] **T-2.6 👤** Notebook `02_busca_avaliacao.ipynb`: tabela B0 vs B1 vs B2, efeito do filtro por tema, **análise de erros** (pergunta, veio, era, causa). · *Pronto quando:* responde PN1, PN2 e PN4.
- [ ] **T-2.7** (opcional) B3 híbrido, se B2 não bater 80%.

## F3 · Integração (RF-03, D8, D9)

- [x] **T-3.1 🤖** Trocar o provisório em `servidor/partes/conhecimento.py` pela busca escolhida, mantendo a assinatura; `PROVISORIO = False`; `DESCRICAO` preenchida. · *Pronto quando:* `python -m servidor` responde com trechos reais.
- [x] **T-3.2 🤖** `testes/test_conhecimento.py` conforme D8. · *Pronto quando:* `python -m pytest` passa.
- [x] **T-3.3 👤** Testar nos perfis `completo`, `ia_tema_conhecimento` e com a parte desligada. Avisar o **Integrante 5** e o **Integrante 4** que a versão real entrou. · *Pronto quando:* os três avisados e o painel "Análise do modelo" mostra a descrição.

## F4 · Clustering (RF-05)

- [x] **T-4.1 🤖** Notebook `01_eda_textos.ipynb` com `legado/data_to_be_cleansed.csv`: tamanhos, vocabulário, balanceamento, duplicados. · *Pronto quando:* gráficos + 5 observações escritas.
- [x] **T-4.2 🤖** `03_clustering.ipynb`: vetorização, PCA (+ t-SNE/UMAP), K-means, escolha de k (cotovelo + silhouette). · *Pronto quando:* ≥ 1 gráfico dos grupos e justificativa de k.
- [x] **T-4.3 👤** Interpretação: palavras características por grupo, tabela grupos × temas, grupo de solidão? Texto técnico + texto em linguagem simples. · *Pronto quando:* responde PN3.
- [ ] **T-4.4 🤖** Refazer com a **base limpa do Integrante 1**, quando chegar. · *Pronto quando:* resultados atualizados.
- [ ] **T-4.5 👤** Mandar o capítulo ao **Integrante 1** (relatório).

## F5 · Exercícios, demo e plano B (RF-06, RF-07)

- [x] **T-5.1 🤖+👤** `exercicios.md`: respiração e atenção ao presente, passo a passo, acolhedor, de fonte confiável. Você revisa e outra pessoa também. · *Pronto quando:* 2 exercícios com fonte e revisão. *(2 exercícios com fonte OMS em `biblioteca/exercicios.md`; `revisado_por` segue vazio conforme decisão T-1.9.)*
- [x] **T-5.2 🤖** Incluir exercícios no índice e no gabarito (≥ 3 perguntas de pedido de exercício). · *Pronto quando:* a busca devolve o exercício certo.
- [ ] **T-5.3 👤** Alinhar com **Integrante 5** como os exercícios aparecem no site. · *Pronto quando:* combinado anotado.
- [x] **T-5.4 👤** `demo/roteiro.md`: ordem, falas, 1 caso de crise, 1 caso "pedir detalhes", 1 de exercício. · *Pronto quando:* lido em voz alta com o tempo contado.
- [ ] **T-5.5 👤** Gravar o **vídeo do plano B** e salvar conversas de exemplo. **Só com o sistema estável (Integrante 5).** *(Conversas de exemplo salvas em `demo/conversas_exemplo.json`; falta apenas gravar o vídeo.)*
- [x] **T-5.6 👤** `demo/checklist.md` e **ensaio** em condições parecidas (internet ruim, sem crédito da IA).

## F6 · Conferência final e envio (RF-08)

- [ ] **T-6.1 👤** Clonar o repo em **outro computador** e seguir só o README. Anotar tudo que falhou. · *Pronto quando:* roda do zero.
- [x] **T-6.2 🤖** Varredura de segredos: `.env`, chaves, senhas, arquivos esquecidos. · *Pronto quando:* nada sensível no repo.
- [x] **T-6.3 👤** Conferir se o relatório bate com o código e se as análises reproduzem (rodar notebooks do zero).
- [x] **T-6.4 👤** Registrar o que ficou de fora e por quê.
- [ ] **T-6.5 👤** Enviar ao professor no formato e prazo pedidos.

---

## Ordem sugerida (caminho crítico em negrito)

**T-0.1 → T-0.5 → T-1.1 → T-1.2…1.7 → T-1.8 → T-1.9 → T-2.1 → T-2.2 → T-2.3 → T-2.4 → T-2.6 → T-3.1 → T-3.2 → T-3.3**
Em paralelo, quando quiser: T-4.1, T-4.2, T-0.4. Depois: F5 e F6.

## Registro de decisões

| Data | Decisão | Quem |
|---|---|---|
| 2026-11-24 | T-0.1: Conteúdo compartilhado em `conhecimento/biblioteca/`; `temas.js` gerado; contrato de `Trecho` e `buscar()` mantidos. | Integrante 3 e Integrante 5 |
| 2026-11-24 | T-0.2: "Solidão" fica apenas como conteúdo informativo na biblioteca (RF-01) e busca, sem entrar no modelo supervisionado de tema; base limpa chega na Fase 4 (usa `legado/` até lá). | Integrante 3 e Integrante 1 |
| 2026-11-29 | T-0.4: Não foi possível consultar o professor (mentoria); pendências ficam para registro no encerramento (T-6.4). | Integrante 3 |
| 2026-11-29 | T-1.9: Revisão por outra pessoa do grupo não será realizada; `revisado_por` permanece vazio e a limitação será registrada em T-6.4. | Integrante 3 |
