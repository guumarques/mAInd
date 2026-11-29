"""Treino do modelo de tema do mAInd.

Uso (na raiz do repositório, com MAIND_IA_CHAVE no .env para a tradução do teste em português):
    python -m modelos.tema.treinar

Passos:
1. Lê os ~6 mil posts do Reddit de `legado/data_to_be_cleansed.csv` e limpa: tira textos vazios ou
   curtos demais, duplicados, textos repetidos com temas diferentes e posts de moderação.
2. Separa 20% dos posts (estratificado, semente fixa) para a conferência final. Essa parte não é
   usada em nenhuma decisão.
3. Compara 4 modelos nos outros 80% por validação cruzada estratificada (5 dobras, F1 macro),
   incluindo uma referência que sempre responde o tema mais comum.
4. Avalia o melhor nos 20% separados e no teste em português (`teste_portugues.csv`), com e sem
   tradução para o inglês.
5. Mostra quanto o modelo acerta em cada nível de confiança, para escolher o limiar.
6. Treina o modelo final com todos os posts limpos e salva:

    modelo.joblib       pipeline treinado (lido por servidor/partes/tema.py)
    metricas.json       todos os números acima, matrizes de confusão e exemplos de erro
    teste_portugues_traduzido.csv   tradução das frases de teste, guardada para o resultado ser
                                    reproduzível sem chamar a IA de novo
"""
from __future__ import annotations

import csv
import json
from datetime import datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, f1_score
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.naive_bayes import ComplementNB
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

PASTA = Path(__file__).resolve().parent
RAIZ = PASTA.parents[1]
DADOS = RAIZ / "legado" / "data_to_be_cleansed.csv"
SEMENTE = 42

# Número do arquivo → id do tema em servidor/contratos.py. Conferido pelas palavras mais típicas de
# cada número: 0 stress/work, 1 depression/die, 2 bipolar/manic, 3 avpd/avoidant, 4 anxiety/panic.
# O número 3 é o fórum de transtorno de personalidade EVITATIVA (AvPD), não de personalidade em geral.
TEMAS = {0: "estresse", 1: "depressao", 2: "bipolaridade", 3: "personalidade", 4: "ansiedade"}
LIMIARES = [0.3, 0.4, 0.5, 0.6, 0.7, 0.8]


# ---------------------------------------------------------------- dados
def carregar() -> tuple[pd.DataFrame, dict]:
    d = pd.read_csv(DADOS)
    d["texto"] = (d["title"].fillna("") + ". " + d["text"].fillna("")).str.strip(" .")
    d["tema"] = d["target"].map(TEMAS)
    passos = {"posts no arquivo": len(d)}

    d = d[d["texto"].str.len() >= 30]
    passos["sem textos vazios ou com menos de 30 caracteres"] = len(d)

    conflito = d.groupby("texto")["tema"].transform("nunique") > 1
    d = d[~conflito]
    passos["sem textos repetidos com temas diferentes"] = len(d)

    d = d.drop_duplicates("texto")
    passos["sem duplicados"] = len(d)

    moderacao = d["texto"].str.contains(r"(?i)check-in post|welcome to r/", regex=True)
    d = d[~moderacao]
    passos["sem posts de moderação"] = len(d)

    return d.reset_index(drop=True)[["texto", "tema"]], passos


def ler_teste_portugues() -> tuple[list[str], list[str]]:
    with open(PASTA / "teste_portugues.csv", encoding="utf-8") as f:
        linhas = list(csv.DictReader(f))
    return [l["frase"] for l in linhas], [l["tema"] for l in linhas]


def traducoes(frases: list[str]) -> list[str]:
    arquivo = PASTA / "teste_portugues_traduzido.csv"
    if arquivo.exists():
        guardadas = pd.read_csv(arquivo)
        if guardadas["frase"].tolist() == frases:
            return guardadas["traducao"].tolist()
    from modelos.tema.traducao import traduzir_lote
    print("Traduzindo o teste em português com o Gemini (só na primeira vez)...")
    traduzidas = traduzir_lote(frases)
    pd.DataFrame({"frase": frases, "traducao": traduzidas}).to_csv(arquivo, index=False, encoding="utf-8")
    return traduzidas


# ---------------------------------------------------------------- modelos
def tfidf() -> TfidfVectorizer:
    return TfidfVectorizer(ngram_range=(1, 2), stop_words="english", min_df=2, max_df=0.9,
                           sublinear_tf=True, strip_accents="unicode")


def candidatos() -> dict[str, Pipeline]:
    return {
        "referencia_tema_mais_comum": Pipeline([("vet", tfidf()),
                                                ("clf", DummyClassifier(strategy="most_frequent"))]),
        "naive_bayes": Pipeline([("vet", tfidf()), ("clf", ComplementNB(alpha=0.3))]),
        "regressao_logistica": Pipeline([("vet", tfidf()),
                                         ("clf", LogisticRegression(C=10, max_iter=3000, class_weight="balanced"))]),
        "svm_linear_calibrado": Pipeline([("vet", tfidf()),
                                          ("clf", CalibratedClassifierCV(LinearSVC(C=0.5, class_weight="balanced"), cv=3))]),
    }


# ---------------------------------------------------------------- avaliação
def avaliar(modelo: Pipeline, X: list[str], y: list[str], rotulos: list[str]) -> dict:
    probs = modelo.predict_proba(X)
    classes = list(modelo.classes_)
    pred = [classes[i] for i in probs.argmax(1)]
    conf = probs.max(1)
    acerto = np.array(pred) == np.array(y)
    por_limiar = []
    for limiar in LIMIARES:
        aceitos = conf >= limiar
        por_limiar.append({
            "limiar": limiar,
            "segue_com_o_tema": round(float(aceitos.mean()), 3),
            "acerto_quando_segue": round(float(acerto[aceitos].mean()), 3) if aceitos.any() else None,
        })
    return {
        "f1_macro": round(f1_score(y, pred, average="macro"), 4),
        "acuracia": round(float(acerto.mean()), 4),
        "por_tema": {k: round(v["f1-score"], 3) for k, v in
                     classification_report(y, pred, labels=rotulos, output_dict=True, zero_division=0).items()
                     if k in rotulos},
        "matriz_confusao": confusion_matrix(y, pred, labels=rotulos).tolist(),
        "por_limiar": por_limiar,
        "_pred": pred, "_conf": conf,
    }


def publico(r: dict) -> dict:
    return {k: v for k, v in r.items() if not k.startswith("_")}


def erros(X: list[str], y: list[str], r: dict, limite: int, cortar: int = 220) -> list[dict]:
    lista = [{"texto": x[:cortar], "esperado": e, "previsto": p, "confianca": round(float(c), 2)}
             for x, e, p, c in zip(X, y, r["_pred"], r["_conf"]) if e != p]
    return lista[:limite]


def imprimir(titulo: str, r: dict) -> None:
    print(f"\n{titulo}: F1 macro {r['f1_macro']:.3f} · acurácia {r['acuracia']:.3f}")
    print("  por tema: " + ", ".join(f"{k} {v:.2f}" for k, v in r["por_tema"].items()))
    print("  limiar  segue com o tema  acerta quando segue")
    for l in r["por_limiar"]:
        acerto = "-" if l["acerto_quando_segue"] is None else f"{l['acerto_quando_segue']:.0%}"
        print(f"  {l['limiar']:.1f}     {l['segue_com_o_tema']:>6.0%}            {acerto:>5}")


# ---------------------------------------------------------------- principal
def main() -> None:
    dados, passos = carregar()
    print("Limpeza dos dados:")
    for passo, n in passos.items():
        print(f"  {passo:52s} {n:5d}")
    rotulos = sorted(TEMAS.values())

    X_tr, X_sep, y_tr, y_sep = train_test_split(dados["texto"].tolist(), dados["tema"].tolist(),
                                                test_size=0.2, stratify=dados["tema"], random_state=SEMENTE)
    print(f"\nTreino e escolha: {len(X_tr)} posts · separados para a conferência final: {len(X_sep)} posts")

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEMENTE)
    validacao = {}
    print("\nValidação cruzada (5 dobras, só nos 80%):")
    for nome, modelo in candidatos().items():
        notas = cross_val_score(modelo, X_tr, y_tr, cv=cv, scoring="f1_macro")
        validacao[nome] = {"media": round(notas.mean(), 4), "desvio": round(notas.std(), 4)}
        print(f"  {nome:28s} F1 macro {notas.mean():.3f} (± {notas.std():.3f})")

    melhor = max(validacao, key=lambda n: validacao[n]["media"])
    print(f"\nEscolhido: {melhor}")
    modelo = candidatos()[melhor].fit(X_tr, y_tr)

    sep = avaliar(modelo, X_sep, y_sep, rotulos)
    imprimir("Conferência final (20% separados, posts em inglês)", sep)

    X_pt, y_pt = ler_teste_portugues()
    pt_direto = avaliar(modelo, X_pt, y_pt, rotulos)
    imprimir(f"Teste em português SEM tradução ({len(X_pt)} frases)", pt_direto)
    X_pt_en = traducoes(X_pt)
    pt_traduzido = avaliar(modelo, X_pt_en, y_pt, rotulos)
    imprimir(f"Teste em português COM tradução ({len(X_pt)} frases)", pt_traduzido)

    print("\nErros no teste em português (com tradução):")
    for e in erros(X_pt, y_pt, pt_traduzido, limite=100):
        print(f"  {e['texto']!r}: esperado {e['esperado']}, previsto {e['previsto']} ({e['confianca']:.2f})")

    # Modelo final: mesmo tipo e parâmetros, treinado com todos os posts limpos.
    final = candidatos()[melhor].fit(dados["texto"].tolist(), dados["tema"].tolist())
    joblib.dump(final, PASTA / "modelo.joblib")

    metricas = {
        "data": datetime.now().isoformat(timespec="seconds"),
        "dados": {"origem": "legado/data_to_be_cleansed.csv (posts do Reddit, em inglês)",
                  "limpeza": passos, "temas": TEMAS,
                  "posts_por_tema": dados["tema"].value_counts().sort_index().to_dict()},
        "separacao": {"treino_e_escolha": len(X_tr), "conferencia_final": len(X_sep), "semente": SEMENTE},
        "f1_macro_validacao_cruzada": validacao,
        "modelo_escolhido": melhor,
        "rotulos": rotulos,
        "conferencia_final": publico(sep),
        "teste_portugues_sem_traducao": publico(pt_direto),
        "teste_portugues_com_traducao": publico(pt_traduzido),
        "erros_conferencia_final": erros(X_sep, y_sep, sep, limite=15),
        "erros_teste_portugues": erros(X_pt, y_pt, pt_traduzido, limite=100),
        "modelo_salvo": "treinado com todos os posts limpos, depois da avaliação",
    }
    (PASTA / "metricas.json").write_text(json.dumps(metricas, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nSalvo em {PASTA / 'modelo.joblib'} e metricas.json")


if __name__ == "__main__":
    main()
