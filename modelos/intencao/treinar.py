"""Treino do modelo de intenção do mAInd.

Uso (na raiz do repositório):
    python -m modelos.intencao.treinar

Lê `frases.csv` (treino) e `teste_externo.csv` (frases escritas à parte, nunca usadas no treino
nem na escolha do modelo), compara alguns modelos por validação cruzada estratificada (5 dobras,
métrica F1 macro), treina o melhor com todas as frases e salva:

    modelo.joblib     o pipeline treinado (lido por servidor/partes/intencao.py)
    metricas.json     F1 macro na validação cruzada e no teste externo, matriz de confusão
"""
from __future__ import annotations

import csv
import json
from datetime import datetime
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, f1_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.naive_bayes import ComplementNB
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.svm import LinearSVC
from sklearn.calibration import CalibratedClassifierCV

PASTA = Path(__file__).resolve().parent
SEMENTE = 42


def ler(arquivo: Path) -> tuple[list[str], list[str]]:
    with open(arquivo, encoding="utf-8") as f:
        linhas = list(csv.DictReader(f))
    return [l["frase"] for l in linhas], [l["intencao"] for l in linhas]


def vetorizador() -> FeatureUnion:
    # Palavras (1-2) captam "o que é", "me ensina"; caracteres (2-5) aguentam erros de digitação,
    # gírias e falta de acento ("obg", "vlw", "to pessima").
    comum = dict(lowercase=True, strip_accents="unicode", sublinear_tf=True)
    return FeatureUnion([
        ("palavras", TfidfVectorizer(analyzer="word", ngram_range=(1, 2), token_pattern=r"(?u)\b\w+\b", **comum)),
        ("caracteres", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=1, **comum)),
    ])


def candidatos() -> dict[str, Pipeline]:
    return {
        "regressao_logistica": Pipeline([("vet", vetorizador()),
                                         ("clf", LogisticRegression(C=10, max_iter=2000, class_weight="balanced"))]),
        "svm_linear_calibrado": Pipeline([("vet", vetorizador()),
                                          ("clf", CalibratedClassifierCV(LinearSVC(C=1, class_weight="balanced"), cv=3))]),
        "naive_bayes": Pipeline([("vet", vetorizador()), ("clf", ComplementNB(alpha=0.3))]),
    }


def main() -> None:
    X, y = ler(PASTA / "frases.csv")
    X_ext, y_ext = ler(PASTA / "teste_externo.csv")
    rotulos = sorted(set(y))
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEMENTE)

    print(f"Treino: {len(X)} frases · Teste externo: {len(X_ext)} frases\n")
    resultados = {}
    for nome, modelo in candidatos().items():
        pred = cross_val_predict(modelo, X, y, cv=cv)
        resultados[nome] = f1_score(y, pred, average="macro")
        print(f"  {nome:24s} F1 macro (validação cruzada) = {resultados[nome]:.3f}")

    melhor = max(resultados, key=resultados.get)
    print(f"\nEscolhido: {melhor}\n")
    modelo = candidatos()[melhor]
    pred_cv = cross_val_predict(modelo, X, y, cv=cv)
    modelo.fit(X, y)
    pred_ext = modelo.predict(X_ext)
    f1_ext = f1_score(y_ext, pred_ext, average="macro")

    print("Teste externo (frases nunca vistas):")
    print(classification_report(y_ext, pred_ext, labels=rotulos, digits=3, zero_division=0))
    erros = [(f, e, p) for f, e, p in zip(X_ext, y_ext, pred_ext) if e != p]
    for f, e, p in erros:
        print(f"  ERRO  {f!r}: esperado {e}, previsto {p}")

    joblib.dump(modelo, PASTA / "modelo.joblib")
    metricas = {
        "data": datetime.now().isoformat(timespec="seconds"),
        "modelo": melhor,
        "n_treino": len(X),
        "n_teste_externo": len(X_ext),
        "f1_macro_validacao_cruzada": {k: round(v, 4) for k, v in resultados.items()},
        "f1_macro_teste_externo": round(f1_ext, 4),
        "rotulos": rotulos,
        "matriz_confusao_teste_externo": confusion_matrix(y_ext, pred_ext, labels=rotulos).tolist(),
        "matriz_confusao_validacao_cruzada": confusion_matrix(y, pred_cv, labels=rotulos).tolist(),
        "erros_teste_externo": [{"frase": f, "esperado": e, "previsto": p} for f, e, p in erros],
    }
    (PASTA / "metricas.json").write_text(json.dumps(metricas, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nF1 macro: validação cruzada {resultados[melhor]:.3f} · teste externo {f1_ext:.3f} (meta 0,80)")
    print(f"Salvo em {PASTA / 'modelo.joblib'}")


if __name__ == "__main__":
    main()
