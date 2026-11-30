# PLAN · Biblioteca de conhecimento (Integrante 3)

> **Como.** Decisões técnicas para cumprir o `spec.md`. Cada decisão tem alternativa e motivo, para poder mudar com consciência.
> Tudo aqui é proposta inicial: ajuste conforme for testando.

## 1. Estrutura de pastas (dentro do repo do mAInd)

```
conhecimento/
  biblioteca/              # fonte única do conteúdo (RF-01, RF-02)
    ansiedade.md           # um arquivo por tema, trechos com frontmatter
    depressao.md
    estresse.md
    bipolaridade.md
    personalidade.md
    solidao.md
    exercicios.md
  avaliacao/
    perguntas_teste.json   # ≥ 30 perguntas com trecho certo (RF-04)
  notebooks/
    01_eda_textos.ipynb
    02_busca_avaliacao.ipynb
    03_clustering.ipynb
  src/
    carregar.py            # lê biblioteca/ -> lista de Trecho
    indice.py              # cria e carrega o índice de busca
    avaliar.py             # Recall@3, MRR, baseline vs. embeddings
    gerar_temas_js.py      # biblioteca/ -> frontend/assets/js/temas.js
  demo/
    roteiro.md             # RF-07
    checklist.md
servidor/partes/conhecimento.py   # só carrega o índice e responde (como pede CONTRATOS.md)
testes/test_conhecimento.py
```

`servidor/partes/conhecimento.py` fica fino: importa de `conhecimento/src`. Todo o resto vive na sua pasta, sem mexer no que é dos outros.

## 2. Decisões técnicas

### D1 · Formato da biblioteca
**Escolha:** Markdown com frontmatter YAML, um trecho por seção.

```markdown
---
id: ansiedade-o-que-e
tema: ansiedade
titulo: O que é ansiedade
fonte_url: https://...
revisado_por: ""        # preencher com quem revisou
---
Texto do trecho, em palavras do grupo...
```

- *Alternativa:* JSON. Mais fácil de ler por código, pior de escrever e de revisar.
- *Por quê Markdown:* fácil de escrever e revisar no GitHub; o `revisado_por` vazio mostra o que falta revisar.

### D2 · Fonte única com o site (RF-02)
**Escolha:** a biblioteca é a fonte; um script (`gerar_temas_js.py`) **gera** o `temas.js` do site. Ninguém edita o `temas.js` à mão depois.
- *Alternativa:* o bot ler direto o `temas.js`. Acopla ao formato do site.
- *Atenção:* o `temas.js` atual tem estrutura própria (`resumo`, `oQueE`, `sinais`, `ajuda`, `quandoBuscar`). O script precisa respeitá-la, então combine com o Integrante 5 antes de trocar.

### D3 · Granularidade dos trechos
**Escolha:** ~4 trechos por tema (o que é / sinais / o que ajuda / quando procurar), cada um com 2 a 5 frases, mais os 2 exercícios. Total aproximado: 24 trechos + 2 exercícios.
- Trecho muito grande dilui o significado; muito pequeno perde contexto.
- Se a busca ficar "fácil demais" com poucos trechos, aumente a variedade (ver risco no spec).

### D4 · Busca
Três níveis, do mais simples ao mais forte, **todos avaliados com o mesmo gabarito**:

| Nível | Técnica | Papel |
|---|---|---|
| B0 | Aleatório / sempre o mesmo trecho | piso de comparação |
| B1 | TF-IDF (e/ou BM25) | **referência simples** |
| B2 | Embeddings multilíngues (sentence-transformers, ex.: `paraphrase-multilingual-MiniLM-L12-v2`) + similaridade de cosseno | candidato principal |
| B3 | (opcional) híbrido B1 + B2 | só se sobrar tempo |

- Com `tema` informado: **filtrar ou dar peso** aos trechos daquele tema; com `tema=None`: buscar em tudo. Medir se o filtro ajuda ou atrapalha quando o tema vier errado.
- Índice (vetores) calculado uma vez e guardado em arquivo; carregado na importação (RNF-01).
- **Fallback (RNF-03/05):** se o modelo de embeddings não carregar, usar B1.
- **Risco a medir cedo:** `sentence-transformers` puxa PyTorch (pesado). Se for um problema para a máquina do professor, alternativa: ONNX via `fastembed` ou ficar com TF-IDF por caracteres como plano B. Decida com um teste de instalação limpa (tarefa T-2.5).

- **Decisão T-2.5:** B2 fica disponível como candidato principal, com fallback automático para B1. Em teste de instalação limpa, o ambiente ficou com aproximadamente 1,05 GB, a instalação levou cerca de 932 segundos e o PyTorch detectou CPU, sem GPU. Esse custo é aceitável nesta entrega; B1 continua como plano de execução leve.

### D5 · Avaliação da busca (RF-04)
- Gabarito: `perguntas_teste.json`

  ```json
  [{ "id": "p01", "pergunta": "meu coração dispara do nada", "trecho_certo": ["ansiedade-sinais"], "tema": "ansiedade" }]
  ```
- Métricas: **Recall@3** (meta ≥ 0,80), **MRR**, e Recall@1 como informação extra.
- Escreva as perguntas **sem copiar palavras do texto** (é o ponto do teste) e inclua casos difíceis: gírias, frases vagas, mais de um tema, `tema=None`.
- Não ajuste a busca olhando as perguntas de teste. Se for ajustar (modelo, pesos), use um conjunto separado de desenvolvimento (**[PROPOSTA]**: ~10 perguntas de ajuste + ≥ 30 de teste).
- Análise de erros: tabela com pergunta, o que veio, o que era certo, causa provável.

### D6 · Clustering (RF-05)
Pipeline no notebook `03_clustering.ipynb`:

1. **EDA** dos textos: tamanho, vocabulário, balanceamento por tema, duplicados.
2. **Vetorização:** TF-IDF e embeddings (reaproveita D4).
3. **Redução de dimensionalidade:** PCA (e t-SNE ou UMAP) para visualização.
4. **Agrupamento:** K-means como base; opcional um segundo algoritmo (ex.: aglomerativo ou DBSCAN) para comparar.
5. **Escolha de k:** cotovelo + silhouette, com justificativa.
6. **Interpretação:** palavras mais características de cada grupo; cruzar grupos × temas conhecidos (tabela de contingência, ARI/pureza como medida); procurar grupo de solidão.
7. Conclusão em linguagem simples e técnica (o professor pede os dois públicos).

**Dados:** primeiro `legado/data_to_be_cleansed.csv` (≈ 6 mil posts em inglês, temas 0 a 4, **significado dos números não documentado**, então as palavras mais comuns indicam estresse/depressão/bipolaridade/personalidade/ansiedade; registre essa incerteza). Trocar pela base limpa do Integrante 1 quando chegar. Se a língua for inglês, diga isso nas limitações.

### D7 · Exercícios (RF-06)
Entram na biblioteca (`exercicios.md`) como trechos com `tema: null`. Como `Trecho` não tem campo de tipo, use o prefixo "Exercício:" no título. **Confirmar com 4 e 5** antes de depender disso. A busca deve devolvê-los quando a consulta pedir exercício, então inclua casos de exercício no gabarito.

- **Decisão T-0.3:** o Integrante 4 oferecerá exercícios pela intenção `pedir_exercicio`; o prefixo "Exercício:" no título marca o trecho.

### D8 · Testes automáticos
`testes/test_conhecimento.py`:
- `buscar` devolve ≤ k trechos, todos com `titulo`, `texto`, `fonte_url`.
- `tema=None` funciona; consulta vazia não quebra.
- Tema filtra corretamente.
- Cada trecho da biblioteca tem fonte e `revisado_por` preenchido (falha enquanto faltar revisão, serve de lembrete).
- Tempo de uma chamada < 1 s depois do carregamento.

### D9 · Integração
- Substituir o provisório em `servidor/partes/conhecimento.py`, manter nome, parâmetros e retorno.
- `PROVISORIO = False`, `DESCRICAO` descrevendo o método (aparece no painel "Análise do modelo").
- Dependências novas em `requirements.txt` com versão fixada. Avisar o Integrante 5.
- Testar com `MAIND_PERFIL=ia_tema_conhecimento` e com a parte desligada (`MAIND_PARTE_CONHECIMENTO=0`).

## 3. Fases

Sem datas fixas (preencha quando a turma definir a apresentação).

| Fase | Foco | Pode começar quando |
|---|---|---|
| F0 | Alinhamentos e preparação | agora |
| F1 | Biblioteca + revisão | agora (não depende de ninguém) |
| F2 | Busca + avaliação | F1 tem pelo menos alguns temas |
| F3 | Integração no servidor | F2 com resultado bom |
| F4 | Clustering | base do Integrante 1 (ou `legado/` como ponto de partida) |
| F5 | Exercícios, demo e plano B | exercícios: após alinhar com 4 e 5; demo: sistema estável |
| F6 | Conferência final e envio | relatório do Integrante 1 e repo final do Integrante 5 |

F1 → F2 → F3 é o caminho crítico: o Integrante 4 e o Integrante 5 esperam por isso. F4 pode andar em paralelo.

## 4. O que você entrega a cada pessoa

| Para | O quê | Fase |
|---|---|---|
| Integrante 4 | Formato dos trechos e exercícios | F1/F2 |
| Integrante 5 | Conteúdo revisado (para o site), versão real da busca | F1 e F3 |
| Integrante 1 | Análise sem rótulos para o capítulo de dados | F4 |
| Todos | Roteiro da demo; conferência final | F5/F6 |
