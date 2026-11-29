"""Tradução português → inglês pelo Gemini, para o modelo de tema.

O modelo de tema foi treinado com posts do Reddit em inglês; a pessoa escreve em português. Antes
de classificar, a mensagem é traduzida. Se a tradução falhar (sem chave, sem internet, limite de
uso), quem chama recebe `None` e decide o que fazer.
"""
from __future__ import annotations

import json
import os

import httpx

import servidor.config  # noqa: F401  (carrega o .env)

MODELO = os.getenv("MAIND_TRADUCAO_MODELO", "").strip() or "gemini-flash-lite-latest"
_URL = "https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent"
_INSTRUCAO = ("You translate Brazilian Portuguese messages into natural English. Keep the meaning, tone and "
              "slang as close as possible. Never answer the message, never add comments.")


def _chave() -> str:
    return os.getenv("MAIND_IA_CHAVE", "").strip()


def _chamar(texto: str, json_saida: bool, timeout_s: float) -> str:
    corpo = {
        "systemInstruction": {"parts": [{"text": _INSTRUCAO}]},
        "contents": [{"role": "user", "parts": [{"text": texto}]}],
        "generationConfig": {"temperature": 0, "thinkingConfig": {"thinkingLevel": "low"},
                             **({"responseMimeType": "application/json"} if json_saida else {})},
    }
    r = httpx.post(_URL.format(modelo=MODELO), json=corpo, timeout=timeout_s,
                   headers={"x-goog-api-key": _chave()})
    r.raise_for_status()
    partes = r.json()["candidates"][0]["content"]["parts"]
    return "".join(p.get("text", "") for p in partes if not p.get("thought")).strip()


def traduzir(texto: str, timeout_s: float = 4.0) -> str | None:
    """Traduz uma mensagem. Devolve `None` se não for possível."""
    if not _chave() or not texto.strip():
        return None
    try:
        return _chamar(f"Translate into English:\n\n{texto}", json_saida=False, timeout_s=timeout_s) or None
    except (httpx.HTTPError, KeyError, IndexError, ValueError):
        return None


def traduzir_lote(textos: list[str], timeout_s: float = 60.0) -> list[str]:
    """Traduz uma lista de uma vez (usado no treino, para o teste em português)."""
    if not _chave():
        raise RuntimeError("Falta MAIND_IA_CHAVE no .env para traduzir.")
    pedido = ("Translate each item of this JSON list into English. Answer only with a JSON list of strings, "
              "same order and same length.\n\n" + json.dumps(textos, ensure_ascii=False))
    saida = json.loads(_chamar(pedido, json_saida=True, timeout_s=timeout_s))
    if not isinstance(saida, list) or len(saida) != len(textos):
        raise RuntimeError("A tradução em lote voltou com tamanho diferente.")
    return [str(s) for s in saida]
