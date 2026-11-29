# Modelo de tema

Descobre sobre qual tema a pessoa está falando: **estresse, depressão, bipolaridade, personalidade (evitativa) ou ansiedade**. É o principal modelo de machine learning do mAInd (aprendizado supervisionado, classificação de texto).

Retreinar do zero (na raiz do repositório):

```
python -m modelos.tema.treinar
```

O script imprime e salva em `metricas.json` todos os números deste documento. A tradução das frases de teste fica guardada em `teste_portugues_traduzido.csv`, então rodar de novo dá os mesmos resultados sem chamar a IA.

## Dados

Posts do Reddit em inglês (`legado/data_to_be_cleansed.csv`), cada um marcado com o fórum em que foi publicado. O tema é **o fórum, não um diagnóstico**.

O arquivo não diz o que cada número significa. Os temas foram identificados pelas palavras mais típicas de cada número:

| Número | Palavras mais típicas | Tema |
|---|---|---|
| 0 | stress, stressed, work, study, relax | estresse |
| 1 | depression, life, anymore, tired, die | depressão |
| 2 | bipolar, manic, meds, episode, mania | bipolaridade |
| 3 | avpd, avoidant, social, people, poll | personalidade |
| 4 | anxiety, anxious, panic, heart, chest | ansiedade |

O número 3 é o fórum de **transtorno de personalidade evitativa** (AvPD), não de transtornos de personalidade em geral.

### Limpeza

| Passo | Posts |
|---|---:|
| No arquivo | 5.957 |
| Sem textos vazios ou com menos de 30 caracteres | 5.873 |
| Sem textos repetidos com temas diferentes | 5.859 |
| Sem duplicados | 4.636 |
| Sem posts de moderação | **4.635** |

Os temas ficaram equilibrados (de 866 a 977 posts cada). Por isso a métrica principal é o **F1 macro**, que dá o mesmo peso a todos os temas.

## Como o modelo foi escolhido

1. **20% dos posts (927) foram separados** antes de qualquer análise e só foram usados na conferência final.
2. Nos outros 80% (3.708), quatro modelos foram comparados por validação cruzada (5 dobras). Todos usam TF-IDF de palavras e pares de palavras:

| Modelo | F1 macro (validação cruzada) |
|---|---:|
| Referência: sempre o tema mais comum | 0,070 |
| Naive Bayes | 0,723 |
| Regressão logística | 0,751 |
| **SVM linear calibrado** | **0,755** |

3. O escolhido foi o **SVM linear calibrado**. A calibração serve para o modelo dar uma confiança de 0 a 1 para cada tema, que o bot usa para decidir se segue com o tema.

## Resultados

### Conferência final (927 posts em inglês, nunca vistos)

**F1 macro 0,758** · acurácia 0,756

| Tema | F1 |
|---|---:|
| estresse | 0,81 |
| ansiedade | 0,78 |
| bipolaridade | 0,76 |
| personalidade | 0,73 |
| depressão | 0,71 |

A maior confusão é **com depressão**: 27 posts de bipolaridade e 23 de personalidade foram classificados como depressão. Faz sentido, porque tristeza, cansaço e isolamento aparecem nos três fóruns.

### Teste em português (60 frases escritas à parte)

O site recebe mensagens em português, mas o modelo aprendeu com posts em inglês. Para medir o uso real, foram escritas 60 frases em português (12 por tema, em `teste_portugues.csv`), nunca usadas no treino. Muitas não citam o nome do tema ("meu coração dispara do nada e acho que vou morrer").

| Entrada do modelo | F1 macro | Acurácia |
|---|---:|---:|
| Frase em português, sem tradução | 0,278 | 30% |
| **Frase traduzida para o inglês pelo Gemini** | **0,859** | **87%** |

Sem tradução, o modelo não entende português. Por isso `servidor/partes/tema.py` traduz a mensagem antes de classificar (`traducao.py`). Se a tradução falhar, o texto original é classificado assim mesmo; a confiança costuma sair baixa e o bot pede mais detalhes.

Os 8 erros com tradução foram quase todos frases de **estresse** (F1 0,70) confundidas com ansiedade: "semana de provas e eu com três trabalhos pra entregar" fala de pressão, mas descreve um nervosismo que o fórum de ansiedade também tem.

## Quando o bot confia no tema

O modelo sempre aponta um tema, mesmo sem certeza. O bot só segue com o tema se a confiança passar do limiar (`MAIND_LIMIAR` no `.env`); abaixo dele, pede mais detalhes.

| Limiar | Inglês: segue com o tema | Inglês: acerta quando segue | Português: segue | Português: acerta quando segue |
|---:|---:|---:|---:|---:|
| 0,4 | 94% | 78% | 92% | 91% |
| **0,5** | **83%** | **83%** | **78%** | **98%** |
| 0,6 | 67% | 88% | 53% | 100% |
| 0,7 | 51% | 94% | 43% | 100% |

**Limiar escolhido: 0,5.** Nas frases em português, o bot segue com o tema em 78% das mensagens e acerta 98% delas; nas outras 22%, pergunta mais antes de sugerir algo. Subir para 0,6 deixaria o bot perguntando demais (só seguiria em 53%) sem ganho real de acerto.

## Limitações

- O tema é o fórum onde o post foi publicado, não um diagnóstico.
- Os dados são em inglês, de usuários do Reddit; o português depende da tradução pela IA, que precisa de internet e de chave.
- As 60 frases em português foram escritas para o teste e tendem a ser mais claras que mensagens reais. O resultado em português deve ser lido como uma estimativa otimista.
- "Personalidade" representa só o transtorno de personalidade evitativa. "Solidão" não está nos dados e não é reconhecida pelo modelo.
- Com tradução, cada mensagem leva cerca de 0,7 s para ser classificada.

## Arquivos

| Arquivo | O que é |
|---|---|
| `treinar.py` | limpeza, comparação, avaliação e treino final |
| `traducao.py` | tradução português → inglês pelo Gemini |
| `teste_portugues.csv` | 60 frases de teste em português, com o tema esperado |
| `teste_portugues_traduzido.csv` | tradução guardada dessas frases |
| `modelo.joblib` | modelo final, treinado com os 4.635 posts (lido por `servidor/partes/tema.py`) |
| `metricas.json` | todos os números, matrizes de confusão e exemplos de erro |
