"""Tema da conversa.

Modelo treinado em `modelos/tema/` com ~4,6 mil posts do Reddit em inglês (TF-IDF de palavras +
SVM linear calibrado). Para retreinar: `python -m modelos.tema.treinar`.

Como a pessoa escreve em português, a mensagem é traduzida para o inglês pelo Gemini antes de
classificar (`modelos/tema/traducao.py`). No teste com 60 frases em português, o F1 macro foi 0,28
sem tradução e 0,86 com tradução. Se a tradução falhar, o texto original é classificado assim
mesmo; a confiança costuma sair baixa e o bot pede mais detalhes em vez de seguir com o tema.

As últimas mensagens da pessoa entram junto (`JANELA`, contando a atual), para respostas curtas
("e não consigo dormir") herdarem o contexto. São só as mensagens da pessoa, não as do bot. A
janela é curta de propósito: se a pessoa muda de assunto, o tema acompanha em poucas mensagens.
"""
from pathlib import Path

import joblib

from modelos.tema.traducao import traduzir
from servidor.contratos import TEMAS, Mensagem, ResultadoTema

PROVISORIO = False
DESCRICAO = "tradução (Gemini) + TF-IDF + SVM linear calibrado, 4,6 mil posts do Reddit"

_ARQUIVO = Path(__file__).resolve().parents[2] / "modelos" / "tema" / "modelo.joblib"

# Carrega uma vez, quando o módulo é importado.
_modelo = joblib.load(_ARQUIVO)
_classes = [str(c) for c in _modelo.classes_]
assert set(_classes) <= set(TEMAS), f"modelo tem temas fora de TEMAS: {set(_classes) - set(TEMAS)}"


JANELA = 3  # mensagens da pessoa lidas pelo modelo, contando a atual


def _texto(mensagem: str, historico: list[Mensagem]) -> str:
    anteriores = [m.texto for m in historico if m.papel == "usuario" and m.texto.strip()]
    return "\n".join(anteriores[-(JANELA - 1):] + [mensagem]) if JANELA > 1 else mensagem


def classificar(mensagem: str, historico: list[Mensagem]) -> ResultadoTema:
    texto = _texto(mensagem, historico)
    entrada = traduzir(texto) or texto
    probs = _modelo.predict_proba([entrada])[0]
    probabilidades = {t: 0.0 for t in TEMAS}
    probabilidades.update({c: float(p) for c, p in zip(_classes, probs)})
    tema = max(probabilidades, key=probabilidades.get)
    return ResultadoTema(tema=tema, confianca=probabilidades[tema], probabilidades=probabilidades)
