"""Conversa com a IA (Gemini, do Google, pela API gratuita do Google AI Studio).

- As instruções fixas (personalidade, limites) vêm de `modelos/ia/instrucoes.md`.
- O que o servidor entendeu da mensagem (ação, tema, intenção, trechos) vai a cada turno junto
  das instruções de sistema, separado do que a pessoa escreveu.
- A resposta chega em pedaços (streaming). Demora, erro, limite de uso ou bloqueio viram
  `FalhaDaIA`, e o servidor mostra a mensagem de reserva.
- Plano B: se o modelo principal estiver sobrecarregado, sem cota ou não começar a responder em
  8 s, o mesmo pedido é refeito no modelo reserva (só se nada tiver aparecido ainda na tela).

Configuração no `.env`:
  MAIND_IA_CHAVE           chave da API do Gemini (aistudio.google.com/api-keys)
  MAIND_IA_MODELO          gemini-flash-lite-latest (padrão) | gemini-flash-latest | ...
  MAIND_IA_MODELO_RESERVA  gemini-flash-latest (padrão); vazio desliga o plano B
  MAIND_IA_ESFORCO         low (padrão) | medium | high: quanto o modelo pensa antes de responder

Sem `MAIND_IA_CHAVE`, a parte volta para as frases fixas provisórias, para o chat continuar
funcionando em quem ainda não tem chave (o painel mostra "provisória").
"""
from __future__ import annotations

import json
import logging
import os
import time
from collections.abc import Iterator
from pathlib import Path

import httpx

import servidor.config  # noqa: F401  (carrega o .env antes de ler as variáveis)
from servidor.contratos import TEMAS, FalhaDaIA, Mensagem, Orientacoes

_CHAVE = os.getenv("MAIND_IA_CHAVE", "").strip()
MODELO = os.getenv("MAIND_IA_MODELO", "").strip() or "gemini-flash-lite-latest"
MODELO_RESERVA = os.getenv("MAIND_IA_MODELO_RESERVA", "gemini-flash-latest").strip()
ESFORCO = os.getenv("MAIND_IA_ESFORCO", "").strip() or "low"

PROVISORIO = not _CHAVE
DESCRICAO = (f"{MODELO} (Google Gemini), esforço {ESFORCO}" if _CHAVE
             else "frases fixas (provisório: falta MAIND_IA_CHAVE no .env)")

INSTRUCOES = (Path(__file__).resolve().parents[2] / "modelos" / "ia" / "instrucoes.md").read_text(encoding="utf-8")

_URL = "https://generativelanguage.googleapis.com/v1beta/models/{modelo}:streamGenerateContent?alt=sse"

# O bot conversa sobre sofrimento e crise; o bloqueio padrão do Gemini barraria parte dessas
# conversas. A segurança de verdade fica nas etapas de segurança do próprio mAInd.
_FILTROS = [{"category": c, "threshold": "BLOCK_ONLY_HIGH"} for c in (
    "HARM_CATEGORY_HARASSMENT", "HARM_CATEGORY_HATE_SPEECH",
    "HARM_CATEGORY_SEXUALLY_EXPLICIT", "HARM_CATEGORY_DANGEROUS_CONTENT")]

# Erros em que vale tentar o modelo reserva (sobrecarga ou cota do modelo principal).
_TENTAR_RESERVA = {429, 500, 503}
# Quanto o principal pode demorar para começar a responder antes de passar para o reserva.
_PRAZO_INICIO_S = 8.0

_custo_ultima: float | None = None
# False quando a última resposta terminou antes da hora (sem finishReason STOP): quem chama
# descarta o pedaço final, que pode ter parado no meio de uma frase.
ultima_completa: bool = True
log = logging.getLogger("maind.ia")
modelo_ultima: str | None = None   # qual modelo respondeu de fato (principal ou reserva)


def custo_ultima_chamada() -> float | None:
    """Custo, em dólares, da última resposta gerada. Na API gratuita do Gemini é zero."""
    return _custo_ultima


def _orientacao(o: Orientacoes) -> str:
    linhas = ["Orientação do sistema para esta resposta:", f"- ação: {o.acao}"]
    if o.tema:
        linhas.append(f"- tema provável: {TEMAS.get(o.tema, o.tema)}")
    if o.intencao:
        linhas.append(f"- intenção: {o.intencao}")
    if o.trechos:
        linhas.append("- trechos da biblioteca:")
        for t in o.trechos:
            linhas.append(f'<trecho titulo="{t.titulo}">\n{t.texto}\n</trecho>')
    else:
        linhas.append("- trechos da biblioteca: nenhum")
    return "\n".join(linhas)


def _corpo(historico: list[Mensagem], o: Orientacoes) -> dict:
    msgs = [{"role": "user" if m.papel == "usuario" else "model", "parts": [{"text": m.texto}]}
            for m in historico if m.texto.strip()]
    while msgs and msgs[0]["role"] != "user":       # a conversa precisa começar pela pessoa
        msgs.pop(0)
    if not msgs:
        raise FalhaDaIA("conversa vazia")
    return {
        "systemInstruction": {"parts": [{"text": INSTRUCOES}, {"text": _orientacao(o)}]},
        "contents": msgs,
        "generationConfig": {"thinkingConfig": {"thinkingLevel": ESFORCO}},
        "safetySettings": _FILTROS,
    }


class _Recusado(Exception):
    """O modelo falhou antes de mandar qualquer texto, com um erro que vale tentar na reserva."""

    def __init__(self, codigo: int, mensagem: str):
        super().__init__(mensagem)
        self.codigo = codigo


def _erro(codigo: int, texto: str) -> FalhaDaIA:
    try:
        msg = json.loads(texto)["error"]["message"]
    except (ValueError, KeyError, TypeError):
        msg = texto[:200]
    if codigo == 400 and "API key" in msg:
        return FalhaDaIA("chave da IA inválida")
    if codigo in (401, 403):
        return FalhaDaIA("chave sem permissão para este modelo")
    if codigo == 429:
        return FalhaDaIA("limite de uso da IA atingido")
    if codigo == 503:
        return FalhaDaIA("IA sobrecarregada no momento")
    return FalhaDaIA(f"erro da IA ({codigo}): {msg}")


def _stream(cliente: httpx.Client, modelo: str, corpo: dict) -> Iterator[str]:
    global ultima_completa
    fim = None
    with cliente.stream("POST", _URL.format(modelo=modelo), json=corpo,
                        headers={"x-goog-api-key": _CHAVE}) as r:
        if r.status_code != 200:
            texto = r.read().decode("utf-8", "replace")
            if r.status_code in _TENTAR_RESERVA:
                raise _Recusado(r.status_code, texto)
            raise _erro(r.status_code, texto)
        for linha in r.iter_lines():
            if not linha.startswith("data:"):
                continue
            pedaco = json.loads(linha[5:])
            bloqueio = pedaco.get("promptFeedback", {}).get("blockReason")
            if bloqueio:
                raise FalhaDaIA(f"a IA recusou responder ({bloqueio})")
            for c in pedaco.get("candidates", []):
                for parte in c.get("content", {}).get("parts", []):
                    if parte.get("text") and not parte.get("thought"):
                        yield parte["text"]
                if c.get("finishReason") in ("SAFETY", "PROHIBITED_CONTENT", "BLOCKLIST", "SPII"):
                    raise FalhaDaIA(f"a IA recusou responder ({c['finishReason']})")
                fim = c.get("finishReason") or fim
    if fim != "STOP":
        ultima_completa = False
        log.warning("resposta da IA terminou antes da hora (finishReason=%s)", fim)


def gerar(historico: list[Mensagem], orientacoes: Orientacoes, timeout_s: float) -> Iterator[str]:
    global _custo_ultima, modelo_ultima
    global ultima_completa
    _custo_ultima = None
    modelo_ultima = None
    ultima_completa = True
    if PROVISORIO:
        yield from _gerar_provisorio(orientacoes)
        return

    corpo = _corpo(historico, orientacoes)
    modelos = [MODELO] + ([MODELO_RESERVA] if MODELO_RESERVA and MODELO_RESERVA != MODELO else [])
    inicio = time.monotonic()
    for i, modelo in enumerate(modelos):
        ultimo = i == len(modelos) - 1
        restante = timeout_s - (time.monotonic() - inicio)
        # Com reserva disponível, o principal tem um prazo curto para começar a responder.
        espera = restante if ultimo else min(_PRAZO_INICIO_S, restante / 2)
        escreveu = False
        try:
            with httpx.Client(timeout=httpx.Timeout(espera, connect=min(5.0, espera))) as cliente:
                modelo_ultima = modelo
                for pedaco in _stream(cliente, modelo, corpo):
                    escreveu = True
                    yield pedaco
            _custo_ultima = 0.0
            return
        except _Recusado as e:
            if ultimo:
                raise _erro(e.codigo, str(e)) from e
        except httpx.TimeoutException as e:
            if ultimo or escreveu:
                raise FalhaDaIA("tempo esgotado") from e
        except httpx.HTTPError as e:
            if ultimo or escreveu:
                raise FalhaDaIA("sem conexão com a IA") from e


# ---------------------------------------------------------------- sem chave: frases fixas
_FRASES = {
    "encaminhar": "Obrigado por me contar isso. Parece que você está passando por um momento pesado. "
                  "Separei um conteúdo que pode te ajudar a entender melhor o que está sentindo.",
    "pedir_detalhes": "Quero entender melhor para te ajudar. Pode me contar um pouco mais? "
                      "Por exemplo, há quanto tempo você está assim?",
    "conversa": "Estou aqui para te ouvir. Como você está se sentindo hoje?",
}


def _gerar_provisorio(orientacoes: Orientacoes) -> Iterator[str]:
    texto = _FRASES.get(orientacoes.acao, _FRASES["conversa"])
    for palavra in texto.split(" "):
        time.sleep(0.02)
        yield palavra + " "
