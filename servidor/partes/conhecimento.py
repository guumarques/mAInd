"""Biblioteca de conhecimento."""
from conhecimento.src.indice import B2_VETORES, buscar_b2
from servidor.contratos import Trecho

PROVISORIO = False
DESCRICAO = (
    "embeddings multilíngues (paraphrase-multilingual-MiniLM-L12-v2) com fallback para TF-IDF"
    if B2_VETORES is not None
    else "TF-IDF com n-gramas (1, 2) (fallback de embeddings)"
)


def buscar(consulta: str, tema: str | None, k: int = 3) -> list[Trecho]:
    """Devolve até `k` trechos úteis, do mais para o menos relevante."""
    return buscar_b2(consulta, tema, k=k)
