# Rodada final do experimento comparativo (30/11/2026)

Gerada por:

```bash
python -m experimento.rodar --conversas experimento/conversas.json --seguranca experimento/seguranca.json --amostra 10 --pausa 8
```

Cópia de `experimento/resultados/2026-11-30_091716/` (essa pasta não vai para o GitHub). A análise está na seção 6 de `docs/relatorio.md`.

- `planilha_notas_cega.csv`: 10 conversas × 3 versões, embaralhadas (R001…R030), para os 5 integrantes darem notas de 1 a 5.
- `chave_da_planilha_NAO_ABRIR_ANTES_DAS_NOTAS.csv`: qual versão gerou cada código. **Só abrir depois de todas as notas.**

**Atenção:** esta rodada usou o detector de crise e a busca **antes** de duas correções feitas logo depois dela:

1. O detector foi retreinado com frases novas de conversa do dia a dia, porque esta rodada mostrou alarmes falsos.
2. Pedidos de exercício passaram a buscar na biblioteca inteira.

As respostas desta pasta são as da versão anterior.
