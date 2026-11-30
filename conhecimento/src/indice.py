"""Índices e métodos de busca da biblioteca."""
import hashlib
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
B2_ERRO = None


def _assinatura_corpus() -> str:
    conteudo = "\n".join(CORPUS).encode("utf-8")
    return hashlib.sha256(conteudo).hexdigest()


def _carregar_b2():
    global B2_MODELO, B2_VETORES, B2_ERRO

    if B2_VETORES is not None:
        return True
    if B2_ERRO is not None:
        return False

    assinatura = _assinatura_corpus()
    try:
        from sentence_transformers import SentenceTransformer

        if B2_CACHE.exists():
            cache = np.load(B2_CACHE, allow_pickle=False)
            cache_assinatura = str(cache["assinatura"].item())
            cache_vetores = cache["vetores"]
            cache.close()
            if cache_assinatura == assinatura and cache_vetores.shape[0] == len(TRECHOS):
                B2_VETORES = cache_vetores
                B2_MODELO = SentenceTransformer(B2_MODELO_NOME)
                return True

        B2_MODELO = SentenceTransformer(B2_MODELO_NOME)
        B2_VETORES = B2_MODELO.encode(
            CORPUS,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        np.savez(
            B2_CACHE,
            assinatura=assinatura,
            vetores=B2_VETORES,
        )
        return True
    except Exception as erro:
        B2_ERRO = erro
        return False


def buscar_b2(consulta: str, tema: str | None, k: int = 3) -> list[Trecho]:
    """Busca por significado com embeddings; usa B1 se o modelo falhar."""
    global B2_ERRO
    if k <= 0:
        return []
    if not _carregar_b2():
        return buscar_b1(consulta, tema, k)
    if not consulta or not consulta.strip():
        return buscar_b1(consulta, tema, k)

    indices = _indices_por_tema(tema)
    if not indices:
        return []

    try:
        consulta_vetor = B2_MODELO.encode(
            [consulta],
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        vetores = B2_VETORES[indices]
        pontuacoes = cosine_similarity(consulta_vetor, vetores).ravel()
        ordem = np.argsort(-pontuacoes)
        return [TRECHOS[indices[posicao]] for posicao in ordem[:k]]
    except Exception as erro:
        B2_ERRO = erro
        return buscar_b1(consulta, tema, k)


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


_carregar_b2()
