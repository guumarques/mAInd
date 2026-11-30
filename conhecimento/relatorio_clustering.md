# Capítulo · Análise Exploratória e Clustering (Conhecimento / RF-05)

> Material preparado pelo Integrante 3 a partir dos notebooks [01_eda_textos.ipynb](notebooks/01_eda_textos.ipynb) e [03_clustering.ipynb](notebooks/03_clustering.ipynb) sobre `legado/data_to_be_cleansed.csv` (etapa T-4.5).

## 1. Análise Exploratória dos Textos (EDA)

- **Volume e nulos:** 5.957 registros (`title`, `text`, `target` de 0 a 4), sendo 350 sem corpo (`text` nulo), tratados via concatenação `title + text`.
- **Balanceamento:** distribuição uniforme entre as 5 classes (`target` 0 a 4 entre 1.181 e 1.202 registros cada).
- **Duplicados:** 1.249 duplicados exatos em `(title, text)` (~21,0%), removidos antes do agrupamento, resultando em **4.708 textos únicos**.
- **Tamanho dos textos:** mediana de 112 palavras (média 156,4; mínimo 1; máximo 5.419), indicando forte assimetria à direita.

## 2. Metodologia de Clustering

- **Vetorização:** `TfidfVectorizer(stop_words="english", max_features=5000, min_df=3, ngram_range=(1, 2))` sobre os 4.708 textos únicos (`matriz 4708 × 5000`).
- **Redução de dimensionalidade:** `TruncatedSVD` com 50 componentes (semente `42`, variância explicada acumulada de `0,1380`) para estabilidade numérica; `TruncatedSVD(2)` e `t-SNE(2)` para visualização.
- **Agrupamento e escolha de `k`:** K-Means (`n_init=10`, `random_state=42`) avaliado para `k` de 2 a 9 pelo método do cotovelo e Silhouette Score (`0,0539` em `k=2` até `0,0724` em `k=7`; `0,0606` em `k=5`). Adotou-se **`k = 5`** para alinhar a granularidade aos 5 rótulos conhecidos da base.

## 3. Resultados e Interpretação (PN3)

| Grupo | Tamanho | Principais termos TF-IDF | Leitura do grupo | % com termos de solidão |
|---|---:|---|---|---:|
| **Grupo 0** | 634 | `anxiety, panic, heart, attack, symptoms` | Relatos de ansiedade e crises de pânico (502/634 em `target=4`) | 6,15% (39) |
| **Grupo 1** | 40 | `youtu, https youtu, stress relief, rain, music` | Links do YouTube de relaxamento/meditação (ruído de coleta) | 0,00% (0) |
| **Grupo 2** | 2.233 | `stress, bipolar, day, work, life, help` | Desabafos mistos de rotina, estresse e sobrecarga | 5,19% (116) |
| **Grupo 3** | 1.752 | `feel, people, want, know, life, feel like` | Desabafos emocionais/interpessoais (`target=1` e `target=3`) | **23,97% (420)** |
| **Grupo 4** | 49 | `poll, view poll, reddit com, https www` | Enquetes do Reddit (ruído estrutural de coleta) | 2,04% (1) |

- **Concordância com os rótulos:** `ARI = 0,0818` e `Pureza = 0,3762`. A baixa concordância global reflete a sobreposição natural de vocabulário emocional entre temas de saúde mental e a presença de artefatos de coleta (URLs e enquetes).

### Resposta à PN3 (*Os dados mostram subtemas ou um grupo de "solidão" que ninguém previu?*)

- **Texto técnico:** Não emerge um cluster exclusivo de solidão em `k=5`, mas o léxico de solidão (`lonely`, `loneliness`, `alone`, `isolated`, `isolation`) concentra-se fortemente no **Grupo 3** (23,97% dos textos), mais de 4× acima dos Grupos 0 e 2. Além disso, o agrupamento não-supervisionado revelou dois subgrupos inesperados de ruído estrutural (links do YouTube e enquetes do Reddit), reforçando a necessidade de limpeza de URLs e metadados na base final.
- **Texto em linguagem simples:** O computador separou bem os relatos de ansiedade e pânico, além de dois grupos pequenos formados só por links de vídeos e enquetes. A solidão não formou um grupo separado sozinha, mas apareceu com força dentro de um dos grandes grupos de desabafos (quase 1 em cada 4 textos fala de se sentir sozinho). Isso confirma que faz sentido manter "solidão" como conteúdo informativo na biblioteca do mAInd, sem precisar criar uma classe separada no modelo supervisionado.

## 4. Limitações

- Base `legado/data_to_be_cleansed.csv` em **inglês** e com rótulos numéricos `target` (0–4) sem dicionário oficial na origem.
- Quando a base limpa em português do Integrante 1 estiver disponível, este pipeline deverá ser reexecutado (T-4.4).
