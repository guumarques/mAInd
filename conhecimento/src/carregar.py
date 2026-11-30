"""Carrega os trechos da biblioteca Markdown."""
from pathlib import Path
import re
import yaml

from servidor.contratos import Trecho


BIBLIOTECA = Path(__file__).resolve().parents[1] / "biblioteca"


def _secoes(arquivo: Path) -> list[tuple[dict, str]]:
    texto = arquivo.read_text(encoding="utf-8")
    secoes = []
    blocos = re.split(r"(?m)^---\s*$", texto.strip())

    for indice in range(1, len(blocos), 2):
        if indice + 1 >= len(blocos):
            break
        metadados = yaml.safe_load(blocos[indice])
        corpo = blocos[indice + 1].strip()
        if isinstance(metadados, dict):
            secoes.append((metadados, corpo))

    return secoes


def carregar() -> list[Trecho]:
    """Lê todos os arquivos da biblioteca e devolve os trechos válidos."""
    trechos = []

    for arquivo in sorted(BIBLIOTECA.glob("*.md")):
        for metadados, corpo in _secoes(arquivo):
            fonte = metadados.get("fonte_url")
            if not fonte:
                raise ValueError(
                    f"{arquivo.name}: trecho '{metadados.get('id', '(sem id)')}' "
                    "sem fonte_url."
                )

            titulo = metadados.get("titulo")
            if not titulo:
                raise ValueError(f"{arquivo.name}: trecho sem titulo.")
            if not corpo:
                raise ValueError(f"{arquivo.name}: trecho '{titulo}' sem texto.")

            trechos.append(
                Trecho(
                    titulo=titulo,
                    texto=corpo,
                    fonte_url=fonte,
                    tema=metadados.get("tema"),
                )
            )

    return trechos
