"""Índices e métodos de busca da biblioteca."""
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from conhecimento.src.carregar import carregar
from servidor.contratos import Trecho


TRECHOS = carregar()
CORPUS = [f"{trecho.titulo}. {trecho.texto}" for trecho in TRECHOS]
B1_VETORIZADOR = TfidfVectorizer(
    lowercase=True,
    ngram_range=(1, 2),
    sublinear_tf=True,
)
B1_MATRIZ = B1_VETORIZADOR.fit_transform(CORPUS)

B2_MODELO = None
B2_VETORES = None
B2_MODELO_NOME = "paraphrase-multilingual-MiniLM-L12-v2"
B2_CACHE = Path(__file__).resolve().parent / ".cache_embeddings.npz"


def _indices_por_tema(tema: str | None) -> list[int]:
    if tema is None:
        return list(range(len(TRECHOS)))
    return [indice for indice, trecho in enumerate(TRECHOS) if trecho.tema == tema]


def buscar_b1(consulta: str, tema: str | None, k: int = 3) -> list[Trecho]:
    """Busca por palavras com TF-IDF."""
    if k <= 0:
        return []

    indices = _indices_por_tema(tema)
    if not indices:
        return []

    if not consulta or not consulta.strip():
        return [TRECHOS[indice] for indice in indices[:k]]

    consulta_vetor = B1_VETORIZADOR.transform([consulta])
    matriz = B1_MATRIZ[indices]
    pontuacoes = cosine_similarity(consulta_vetor, matriz).ravel()
    ordem = np.argsort(-pontuacoes)
    return [TRECHOS[indices[posicao]] for posicao in ordem[:k]]
