# Modelo de intenção

Classifica o que a pessoa quer com a mensagem: `cumprimentar`, `desabafar`, `pedir_informacao`, `pedir_exercicio`, `agradecer` ou `fora_do_tema`. Usado por `servidor/partes/intencao.py`.

```bash
python -m modelos.intencao.treinar     # treina, avalia e salva modelo.joblib + metricas.json
```

## Arquivos

| Arquivo | O que é |
|---|---|
| `frases.csv` | 363 frases de treino marcadas à mão (59 a 64 por intenção): informais, com gíria, abreviação e sem acento |
| `teste_externo.csv` | 61 frases escritas à parte, nunca usadas no treino nem na escolha do modelo |
| `treinar.py` | compara 3 modelos por validação cruzada e salva o melhor |
| `modelo.joblib` | modelo treinado |
| `metricas.json` | F1 macro, matrizes de confusão e erros do teste externo |

## Modelo

TF-IDF de palavras (1 e 2 palavras) + TF-IDF de pedaços de caracteres (2 a 5), sem acento e em minúsculas, + regressão logística. Os pedaços de caracteres fazem "obg", "vlw", "to pessima" e erros de digitação funcionarem. Responde em ~1 ms.

## Resultados (F1 macro, meta 0,80)

| Modelo | Validação cruzada (5 dobras) | Teste externo |
|---|---|---|
| **Regressão logística** (escolhido) | **0,819** | **0,934** |
| SVM linear calibrado | 0,817 | |
| Naive Bayes | 0,785 | |

Com a **regra de cautela** do `intencao.py` (abaixo), o teste externo fica em **0,916**.

- **Ponto fraco:** `fora_do_tema` (na validação cruzada, 13 de 60 viraram `pedir_exercicio` e 9 viraram `pedir_informacao`; ex.: "me ensina a fazer café coado"). O erro é barato: a IA recebe a intenção errada, mas as instruções dela já a mandam não responder assuntos fora do propósito.
- **Cuidado ao relatar:** as frases de treino e de teste foram escritas pelas mesmas pessoas, então o teste externo tende a ser otimista. Vale juntar frases reais (com consentimento) e escritas por outras pessoas do grupo para um teste mais honesto.

## Regra de cautela

`cumprimentar`, `agradecer` e `fora_do_tema` fazem o bot **pular o tema**. Esse é o erro mais caro: "boa noite, hoje o dia foi difícil" virar só um cumprimento. Por isso essas três só valem com confiança ≥ 0,5. Abaixo disso, a mensagem vira `desabafar` e o bot segue procurando o tema.

No teste externo, a regra zera os desabafos que iam pular o tema (era 1) ao custo de alguns cumprimentos que viram desabafo (F1 de 0,934 para 0,916). O limiar foi escolhido olhando o teste externo; para o relatório, o ideal é confirmá-lo com frases novas.

## Como melhorar

Adicione frases em `frases.csv` (principalmente `fora_do_tema` e mensagens que misturam cumprimento e desabafo) e rode o treino de novo. Intenção nova: inclua em `INTENCOES` (`servidor/contratos.py`) e no CSV.
