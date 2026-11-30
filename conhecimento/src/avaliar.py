"""Avalia métodos de busca da biblioteca."""
import json
import random
from collections.abc import Callable
from pathlib import Path

from conhecimento.src.indice import TRECHOS, buscar_b1
from conhecimento.src.indice import buscar_b2
from servidor.contratos import Trecho


GABARITO = Path(__file__).resolve().parents[1] / "avaliacao" / "perguntas_teste.json"


def carregar_gabarito() -> list[dict]:
    return json.loads(GABARITO.read_text(encoding="utf-8"))


def buscar_b0(consulta: str, tema: str | None, k: int = 3) -> list[Trecho]:
    """Piso determinístico: escolhe trechos aleatoriamente."""
    candidatos = TRECHOS if tema is None else [t for t in TRECHOS if t.tema == tema]
    if k <= 0 or not candidatos:
        return []
    sorteio = random.Random(consulta)
    indices = list(range(len(candidatos)))
    sorteio.shuffle(indices)
    return [candidatos[indice] for indice in indices[:k]]


def recall_em(rankings: list[list[Trecho]], gabarito: list[dict], profundidade: int) -> float:
    acertos = 0
    for ranking, caso in zip(rankings, gabarito):
        titulos = {trecho.titulo for trecho in ranking[:profundidade]}
        esperados = set(caso["trecho_certo"])
        if titulos & esperados:
            acertos += 1
    return acertos / len(gabarito) if gabarito else 0.0


def mrr(rankings: list[list[Trecho]], gabarito: list[dict]) -> float:
    total = 0.0
    for ranking, caso in zip(rankings, gabarito):
        esperados = set(caso["trecho_certo"])
        for posicao, trecho in enumerate(ranking, start=1):
            if trecho.titulo in esperados:
                total += 1.0 / posicao
                break
    return total / len(gabarito) if gabarito else 0.0


def avaliar(
    metodo: Callable[[str, str | None, int], list[Trecho]],
    gabarito: list[dict] | None = None,
) -> dict[str, float]:
    casos = gabarito if gabarito is not None else carregar_gabarito()
    rankings = [
        metodo(caso["pergunta"], caso["tema"], 3)
        for caso in casos
    ]
    return {
        "Recall@1": recall_em(rankings, casos, 1),
        "Recall@3": recall_em(rankings, casos, 3),
        "MRR": mrr(rankings, casos),
    }


def tabela() -> str:
    linhas = ["metodo | Recall@1 | Recall@3 | MRR"]
    linhas.append("--- | ---: | ---: | ---:")
    metodos = {"B0": buscar_b0, "B1": buscar_b1, "B2": buscar_b2}

    for nome, metodo in metodos.items():
        metricas = avaliar(metodo)
        linhas.append(
            f"{nome} | {metricas['Recall@1']:.3f} | "
            f"{metricas['Recall@3']:.3f} | {metricas['MRR']:.3f}"
        )
    return "\n".join(linhas)


if __name__ == "__main__":
    print(tabela())
