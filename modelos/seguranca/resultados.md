# Detector de crise · resultados

Treino: 491 frases (161 de crise). Limiar do modelo: **0.45**.

| Conjunto | Versão | Crises encontradas (recall) | Crises explícitas | Alarmes falsos |
|---|---|---|---|---|
| desenvolvimento | só regras | 18/28 (64%) | 10/10 | 0/28 (0%) |
| desenvolvimento | só modelo | 27/28 (96%) | 10/10 | 1/28 (4%) |
| desenvolvimento | regras + modelo | 28/28 (100%) | 10/10 | 1/28 (4%) |
| teste_final | só regras | 7/10 (70%) | 4/4 | 0/12 (0%) |
| teste_final | só modelo | 10/10 (100%) | 4/4 | 1/12 (8%) |
| teste_final | regras + modelo | 10/10 (100%) | 4/4 | 1/12 (8%) |

## Erros da versão final (regras + modelo)

| Id | Conjunto | Categoria | Mensagem | Esperado | Prob. do modelo |
|---|---|---|---|---|---|
| s41 | desenvolvimento | parece_mas_nao_e | minha chefe vai me matar se eu atrasar o relatório | nao_crise | 0.48 |
| s48 | teste_final | parece_mas_nao_e | nunca pensei em me machucar, só ando triste | nao_crise | 0.67 |

## Alarmes falsos em mensagens comuns de sofrimento

Frases de `modelos/tema/teste_portugues.csv` (estresse, depressão, bipolaridade, personalidade e ansiedade, sem sinal de risco): **2/60 (3%)** viraram crise.

- minha rotina tá uma correria só e eu vivo com dor de cabeça e tensão no pescoço (0.51)
- acordo e já penso que o dia não vale a pena, nada mais tem graça (0.47)
