"""Intenção da mensagem.

Modelo treinado em `modelos/intencao/` (frases em português marcadas à mão, TF-IDF de palavras e
de caracteres + regressão logística). Para retreinar: `python -m modelos.intencao.treinar`.

Regra de cautela: as intenções de `INTENCOES_SEM_TEMA` (cumprimentar, agradecer, fora_do_tema)
fazem o bot pular o tema. Errar nelas é o erro mais caro ("boa noite, hoje o dia foi difícil"
virar só um cumprimento), então elas só valem com confiança alta. Abaixo de `_LIMIAR_SEM_TEMA`,
a mensagem é tratada como "desabafar", e o bot segue procurando o tema.
"""
from pathlib import Path

import joblib

from servidor.contratos import INTENCOES, INTENCOES_SEM_TEMA, ResultadoIntencao

PROVISORIO = False
DESCRICAO = "TF-IDF (palavras + caracteres) + regressão logística, 363 frases em português"

_ARQUIVO = Path(__file__).resolve().parents[2] / "modelos" / "intencao" / "modelo.joblib"
_LIMIAR_SEM_TEMA = 0.5

# Carrega uma vez, quando o módulo é importado.
_modelo = joblib.load(_ARQUIVO)
_classes = [str(c) for c in _modelo.classes_]
assert set(_classes) <= set(INTENCOES), f"modelo tem intenções fora de INTENCOES: {set(_classes) - set(INTENCOES)}"


def classificar(mensagem: str) -> ResultadoIntencao:
    probs = _modelo.predict_proba([mensagem])[0]
    i = int(probs.argmax())
    intencao, confianca = _classes[i], float(probs[i])
    if intencao in INTENCOES_SEM_TEMA and confianca < _LIMIAR_SEM_TEMA:
        j = _classes.index("desabafar")
        return ResultadoIntencao(intencao="desabafar", confianca=float(probs[j]))
    return ResultadoIntencao(intencao=intencao, confianca=confianca)
