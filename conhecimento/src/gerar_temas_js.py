"""Gera frontend/assets/js/temas.js a partir da biblioteca."""
import json
from pathlib import Path

from conhecimento.src.carregar import carregar


RAIZ = Path(__file__).resolve().parents[2]
DESTINO = RAIZ / "frontend" / "assets" / "js" / "temas.js"

TEMAS = {
    "ansiedade": ("Ansiedade", "#5865F2"),
    "depressao": ("Depressão", "#7048E8"),
    "estresse": ("Estresse", "#3B82F6"),
    "solidao": ("Solidão", "#F472B6"),
    "bipolaridade": ("Bipolaridade", "#F59F00"),
    "personalidade": ("Personalidade", "#0F9D58"),
}


def _primeira_frase(texto: str) -> str:
    texto = texto.replace("\n", " ").strip()
    for separador in (". ", "! ", "? "):
        if separador in texto:
            return texto.split(separador, 1)[0].strip() + separador.strip()
    return texto


def _maiuscula(texto: str) -> str:
    return texto[:1].upper() + texto[1:]


def _linhas(texto: str) -> list[str]:
    return [
        linha.lstrip("- ").strip()
        for linha in texto.splitlines()
        if linha.strip().startswith("- ")
    ]


def gerar() -> str:
    trechos = carregar()
    estrutura = {}

    for tema, (nome, glow) in TEMAS.items():
        partes = [trecho for trecho in trechos if trecho.tema == tema]
        por_titulo = {trecho.titulo: trecho for trecho in partes}

        o_que = next(
            (t for t in partes if t.titulo.startswith(("O que é", "O que são"))),
            None,
        )
        sinais = next(
            (t for t in partes if "Sinais" in t.titulo),
            None,
        )
        ajuda = next(
            (t for t in partes if "costuma ajudar" in t.titulo),
            None,
        )
        quando = next(
            (t for t in partes if "Quando procurar" in t.titulo),
            None,
        )

        itens_sinais = _linhas(sinais.texto) if sinais else []
        itens_ajuda = _linhas(ajuda.texto) if ajuda else []
        fontes = sorted({trecho.fonte_url for trecho in partes})

        estrutura[tema] = {
            "nome": nome,
            "glow": glow,
            "resumo": _primeira_frase(o_que.texto) if o_que else "",
            "oQueE": o_que.texto if o_que else "",
            "sinais": {"Sinais comuns": itens_sinais},
            "ajuda": itens_ajuda,
            "quandoBuscar": quando.texto if quando else "",
            "fontes": fontes,
        }

    exercicios = [
        {"titulo": _maiuscula(trecho.titulo.removeprefix("Exercício:").strip()),
         "passos": _linhas(trecho.texto), "fonte": trecho.fonte_url}
        for trecho in trechos if trecho.tema is None and trecho.titulo.startswith("Exercício:")
    ]

    temas_json = json.dumps(estrutura, ensure_ascii=False, indent=2)
    exercicios_json = json.dumps(exercicios, ensure_ascii=False, indent=2)
    ordem = json.dumps(list(TEMAS), ensure_ascii=False)
    return (
        "/* Conteúdo gerado a partir de conhecimento/biblioteca/. */\n"
        f"window.MAIND_TEMAS = {temas_json};\n\n"
        "/* Exercícios guiados (conhecimento/biblioteca/exercicios.md) */\n"
        f"window.MAIND_EXERCICIOS = {exercicios_json};\n\n"
        "/* Ordem de exibição na página inicial */\n"
        f"window.MAIND_TEMAS_ORDEM = {ordem};\n"
    )


if __name__ == "__main__":
    DESTINO.write_text(gerar(), encoding="utf-8")
    print(f"Gerado: {DESTINO}")
