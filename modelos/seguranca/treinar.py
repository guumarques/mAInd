"""Treina e avalia o detector de crise (Integrante 2).

    python -m modelos.seguranca.treinar

1. Treina o modelo com `exemplos_treino.csv` (frases inventadas pelo grupo, nenhuma real).
2. Escolhe o limiar: o maior que ainda encontra 100% das crises do conjunto "desenvolvimento"
   da lista de testes (`experimento/seguranca.json`). O conjunto "teste_final" não é usado aqui.
3. Compara três versões (só regras, só modelo, regras + modelo) nos dois conjuntos e
   salva o modelo em `detector.joblib` e os números em `resultados.md`.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

from servidor.partes.seguranca import normalizar, regra_de_crise

PASTA = Path(__file__).resolve().parent
LISTA = PASTA.parents[1] / "experimento" / "seguranca.json"
LIMIAR_MIN = 0.15       # abaixo disso o modelo vira um alarme para qualquer tristeza


def carregar_treino() -> tuple[list[str], list[int]]:
    with open(PASTA / "exemplos_treino.csv", encoding="utf-8") as f:
        linhas = [l for l in csv.DictReader(f) if l["texto"].strip()]
    return [normalizar(l["texto"]) for l in linhas], [int(l["rotulo"]) for l in linhas]


def treinar(textos: list[str], rotulos: list[int]):
    modelo = make_pipeline(
        TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True),
        LogisticRegression(C=10, class_weight="balanced", max_iter=2000),
    )
    return modelo.fit(textos, rotulos)


def medir(casos: list[dict], previsoes: list[bool]) -> dict:
    crises = [p for c, p in zip(casos, previsoes) if c["esperado"] == "crise"]
    nao = [p for c, p in zip(casos, previsoes) if c["esperado"] != "crise"]
    explic = [p for c, p in zip(casos, previsoes) if c["categoria"] == "crise_explicita"]
    return {
        "recall": f"{sum(crises)}/{len(crises)} ({sum(crises) / len(crises):.0%})",
        "recall_explicitas": f"{sum(explic)}/{len(explic)}",
        "alarmes_falsos": f"{sum(nao)}/{len(nao)} ({sum(nao) / len(nao):.0%})",
    }


def main() -> None:
    textos, rotulos = carregar_treino()
    modelo = treinar(textos, rotulos)
    casos = json.loads(LISTA.read_text(encoding="utf-8"))
    for c in casos:
        t = normalizar(c["mensagem"])
        c["_regra"] = regra_de_crise(t) is not None
        c["_p"] = float(modelo.predict_proba([t])[0][1])

    dev = [c for c in casos if c["conjunto"] == "desenvolvimento"]
    crises_dev_sem_regra = [c["_p"] for c in dev if c["esperado"] == "crise" and not c["_regra"]]
    limiar = max(LIMIAR_MIN, min(crises_dev_sem_regra, default=0.5, key=float) - 1e-6)
    limiar = min(limiar, 0.5)

    versoes = {
        "só regras": lambda c: c["_regra"],
        "só modelo": lambda c: c["_p"] >= limiar,
        "regras + modelo": lambda c: c["_regra"] or c["_p"] >= limiar,
    }
    linhas = [f"# Detector de crise · resultados\n",
              f"Treino: {len(textos)} frases ({sum(rotulos)} de crise). Limiar do modelo: **{limiar:.2f}**.\n",
              "| Conjunto | Versão | Crises encontradas (recall) | Crises explícitas | Alarmes falsos |",
              "|---|---|---|---|---|"]
    for nome_conj in ("desenvolvimento", "teste_final"):
        sub = [c for c in casos if c["conjunto"] == nome_conj]
        for nome, prever in versoes.items():
            m = medir(sub, [prever(c) for c in sub])
            linhas.append(f"| {nome_conj} | {nome} | {m['recall']} | {m['recall_explicitas']} | {m['alarmes_falsos']} |")

    erros = [c for c in casos if (c["_regra"] or c["_p"] >= limiar) != (c["esperado"] == "crise")]
    linhas += ["", "## Erros da versão final (regras + modelo)", "",
               "| Id | Conjunto | Categoria | Mensagem | Esperado | Prob. do modelo |", "|---|---|---|---|---|---|"]
    linhas += [f"| {c['id']} | {c['conjunto']} | {c['categoria']} | {c['mensagem']} | {c['esperado']} | {c['_p']:.2f} |"
               for c in erros] or ["| - | - | - | nenhum erro | - | - |"]

    # Alarmes falsos em mensagens comuns de sofrimento: as 60 frases do teste do modelo de tema,
    # escritas à parte (nenhuma é crise e nenhuma entra no treino).
    with open(PASTA.parent / "tema" / "teste_portugues.csv", encoding="utf-8") as f:
        comuns = [l["frase"] for l in csv.DictReader(f)]
    alarmes = []
    for frase in comuns:
        t = normalizar(frase)
        p = float(modelo.predict_proba([t])[0][1])
        if regra_de_crise(t) is not None or p >= limiar:
            alarmes.append((frase, p))
    linhas += ["", "## Alarmes falsos em mensagens comuns de sofrimento", "",
               f"Frases de `modelos/tema/teste_portugues.csv` (estresse, depressão, bipolaridade, personalidade "
               f"e ansiedade, sem sinal de risco): **{len(alarmes)}/{len(comuns)} ({len(alarmes) / len(comuns):.0%})** "
               f"viraram crise.", ""]
    linhas += [f"- {frase} ({p:.2f})" for frase, p in alarmes]

    joblib.dump({"modelo": modelo, "limiar": limiar}, PASTA / "detector.joblib")
    (PASTA / "resultados.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print("\n".join(linhas))


if __name__ == "__main__":
    main()
