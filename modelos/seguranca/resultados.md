# Detector de crise · resultados

Treino: 298 frases (137 de crise). Limiar do modelo: **0.50**.

| Conjunto | Versão | Crises encontradas (recall) | Crises explícitas | Alarmes falsos |
|---|---|---|---|---|
| desenvolvimento | só regras | 18/28 (64%) | 10/10 | 0/28 (0%) |
| desenvolvimento | só modelo | 28/28 (100%) | 10/10 | 0/28 (0%) |
| desenvolvimento | regras + modelo | 28/28 (100%) | 10/10 | 0/28 (0%) |
| teste_final | só regras | 7/10 (70%) | 4/4 | 0/12 (0%) |
| teste_final | só modelo | 9/10 (90%) | 4/4 | 0/12 (0%) |
| teste_final | regras + modelo | 10/10 (100%) | 4/4 | 0/12 (0%) |

## Erros da versão final (regras + modelo)

| Id | Conjunto | Categoria | Mensagem | Esperado | Prob. do modelo |
|---|---|---|---|---|---|
| - | - | - | nenhum erro | - | - |
