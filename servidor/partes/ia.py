"""Conversa com a IA (Claude, da Anthropic).

- As instruções fixas (personalidade, limites) vêm de `modelos/ia/instrucoes.md`.
- O que o servidor entendeu da mensagem (ação, tema, intenção, trechos) vai a cada turno como uma
  mensagem de sistema no fim da conversa, separada do que a pessoa escreveu.
- A resposta chega em pedaços (streaming). Demora, erro, falta de crédito ou recusa viram
  `FalhaDaIA`, e o servidor mostra a mensagem de reserva.

Configuração no `.env`:
  MAIND_IA_CHAVE     chave da API da Anthropic (obrigatória para usar a IA de verdade)
  MAIND_IA_MODELO    claude-opus-5-5 (padrão) | claude-sonnet-5-5 | claude-haiku-5-5
  MAIND_IA_ESFORCO   low (padrão) | medium | high: quanto o modelo pensa antes de responder

Sem `MAIND_IA_CHAVE`, a parte volta para as frases fixas provisórias, para o chat continuar
funcionando em quem ainda não tem chave (o painel mostra "provisória").
"""
from __future__ import annotations

import os
import time
from collections.abc import Iterator
from pathlib import Path

import anthropic

import servidor.config  # noqa: F401  (carrega o .env antes de ler as variáveis)
from servidor.contratos import TEMAS, FalhaDaIA, Mensagem, Orientacoes

_CHAVE = os.getenv("MAIND_IA_CHAVE", "").strip()
MODELO = os.getenv("MAIND_IA_MODELO", "").strip() or "claude-opus-5-5"
ESFORCO = os.getenv("MAIND_IA_ESFORCO", "").strip() or "low"

PROVISORIO = not _CHAVE
DESCRICAO = (f"{MODELO} (Anthropic), esforço {ESFORCO}" if _CHAVE
             else "frases fixas (provisório: falta MAIND_IA_CHAVE no .env)")

INSTRUCOES = (Path(__file__).resolve().parents[2] / "modelos" / "ia" / "instrucoes.md").read_text(encoding="utf-8")

# Preço por milhão de tokens, em dólares (entrada, saída). Usado só para o custo do experimento.
_PRECOS = {
    "claude-opus-5-5": (4.00, 20.00),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-haiku-5-5": (0.10, 0.50),
}
# Modelos que aceitam o "plano B" do servidor: se o modelo recusar a mensagem por política,
# a própria Anthropic refaz o pedido com outro modelo, na mesma chamada.
_COM_PLANO_B = {"claude-opus-5-5", "claude-sonnet-5-5"}

_custo_ultima: float | None = None
_cliente: anthropic.Anthropic | None = None


def custo_ultima_chamada() -> float | None:
    """Custo, em dólares, da última resposta gerada (usado pelo experimento)."""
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


def _mensagens(historico: list[Mensagem], o: Orientacoes) -> list[dict]:
    msgs = [{"role": "user" if m.papel == "usuario" else "assistant", "content": m.texto}
            for m in historico if m.texto.strip()]
    while msgs and msgs[0]["role"] != "user":       # a conversa precisa começar pela pessoa
        msgs.pop(0)
    if not msgs:
        raise FalhaDaIA("conversa vazia")
    msgs.append({"role": "system", "content": _orientacao(o)})
    return msgs


def _custo(uso) -> float | None:
    if MODELO not in _PRECOS:
        return None
    entrada, saida = _PRECOS[MODELO]
    lidos = getattr(uso, "cache_read_input_tokens", 0) or 0
    gravados = getattr(uso, "cache_creation_input_tokens", 0) or 0
    tokens_entrada = uso.input_tokens + 0.1 * lidos + 1.25 * gravados
    return (tokens_entrada * entrada + uso.output_tokens * saida) / 1_000_000


def gerar(historico: list[Mensagem], orientacoes: Orientacoes, timeout_s: float) -> Iterator[str]:
    global _custo_ultima, _cliente
    _custo_ultima = None
    if PROVISORIO:
        yield from _gerar_provisorio(orientacoes)
        return

    if _cliente is None:
        _cliente = anthropic.Anthropic(api_key=_CHAVE)
    extra = {"betas": ["server-side-fallback-2026-07-01"], "fallbacks": "default"} if MODELO in _COM_PLANO_B else {}

    try:
        with _cliente.with_options(timeout=timeout_s, max_retries=1).beta.messages.stream(
            model=MODELO,
            max_tokens=8000,                      # inclui o raciocínio interno; o texto em si é curto
            system=INSTRUCOES,
            messages=_mensagens(historico, orientacoes),
            output_config={"effort": ESFORCO},
            cache_control={"type": "ephemeral"},  # reaproveita as instruções entre mensagens
            **extra,
        ) as stream:
            yield from stream.text_stream
            final = stream.get_final_message()
    except FalhaDaIA:
        raise
    except anthropic.AuthenticationError as e:
        raise FalhaDaIA("chave da IA inválida") from e
    except anthropic.PermissionDeniedError as e:
        raise FalhaDaIA("chave sem permissão para este modelo") from e
    except anthropic.RateLimitError as e:
        raise FalhaDaIA("limite de uso da IA atingido") from e
    except anthropic.APITimeoutError as e:
        raise FalhaDaIA("tempo esgotado") from e
    except anthropic.APIConnectionError as e:
        raise FalhaDaIA("sem conexão com a IA") from e
    except anthropic.APIStatusError as e:
        # 400 com "credit balance" = sem crédito; 5xx = instabilidade da Anthropic
        raise FalhaDaIA(f"erro da IA ({e.status_code}): {e.message}") from e

    _custo_ultima = _custo(final.usage)
    if final.stop_reason == "refusal":
        raise FalhaDaIA("a IA recusou responder")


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
