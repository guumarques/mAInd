# O que ficou de fora e limitações · Conhecimento (T-6.4)

Este documento registra os itens não realizados ou encerrados com limitação na parte de **Biblioteca de Conhecimento (Integrante 3)** e o motivo de cada um:

1. **T-0.4 · Mentoria com o professor:** não foi possível consultar o professor sobre o uso de embeddings pré-treinados, composição do grupo e data de apresentação. A decisão técnica adotada foi manter B2 (`paraphrase-multilingual-MiniLM-L12-v2`) com fallback automático para B1 (TF-IDF).
2. **T-1.9 e `revisado_por` (F1 / T-5.1):** os textos da biblioteca (`conhecimento/biblioteca/*.md`) possuem `fonte_url` verificada (OMS, Ministério da Saúde, CVV), mas **não passaram por revisão externa de outro integrante do grupo** por indisponibilidade de revisão cruzada; por transparência, o campo `revisado_por` permanece vazio (`""`).
3. **T-4.4 · Reexecução do clustering com base limpa em português:** o Integrante 1 não disponibilizou um CSV separado de treino em `dados/` (apenas `modelos/tema/teste_portugues.csv`). O EDA (`01_eda_textos.ipynb`) e o clustering (`03_clustering.ipynb`) foram executados sobre `legado/data_to_be_cleansed.csv` deduplicado (4.708 textos únicos em inglês, com `target` 0–4 sem dicionário oficial).
4. **T-5.3 · Exercícios no site (`frontend/assets/js/temas.js`):** o script `gerar_temas_js.py` exporta apenas os 6 temas principais para `frontend/assets/js/temas.js`; a exibição de exercícios no site não foi alterada para não modificar arquivos de outro integrante sem alinhamento prévio com o Integrante 5.
5. **T-5.5 · Vídeo do plano B:** as conversas de exemplo da demonstração já foram salvas em `conhecimento/demo/conversas_exemplo.json`, restando apenas a gravação do vídeo pelo integrante.
6. **T-6.1 e T-6.5:** o teste de clonagem em outro computador (`T-6.1`) e o envio final ao professor (`T-6.5`) dependem de ambiente externo e entrega humana.
