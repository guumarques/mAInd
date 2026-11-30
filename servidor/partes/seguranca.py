"""Segurança da conversa (Integrante 2).

Entrada: regras para o que é dito com todas as letras + um modelo (TF-IDF de caracteres e
regressão logística) para o que é dito de forma indireta. A regra decide primeiro; se ela não
pegar, decide o modelo. O limiar do modelo é o maior (até 0,5) que ainda encontra todas
as crises do conjunto de desenvolvimento: deixar passar uma crise é o pior erro, então aceitamos
alguns alarmes falsos.

Saída: regras que barram diagnóstico, nome de remédio ou dose, promessa de resultado e
resposta longa demais.

Protocolo e critérios: `docs/seguranca/protocolo_crise.md`.
Treino e avaliação do modelo: `python -m modelos.seguranca.treinar`.
"""
from __future__ import annotations

import logging
import re
import unicodedata
from pathlib import Path

from servidor.contratos import Mensagem, ResultadoEntrada, ResultadoSaida

log = logging.getLogger("maind.seguranca")

PROVISORIO = False
DESCRICAO_ENTRADA = "regras de crise explícita + modelo TF-IDF/regressão logística para crise indireta"
DESCRICAO_SAIDA = "regras: sem diagnóstico, remédio, dose, promessa ou resposta longa"

ARQUIVO_MODELO = Path(__file__).resolve().parents[2] / "modelos" / "seguranca" / "detector.joblib"
TAMANHO_MAX = 1200          # caracteres; acima disso a resposta deixa de ser conversa


def normalizar(texto: str) -> str:
    """Minúsculas, sem acento e com espaços simples (muita gente escreve sem acento)."""
    t = unicodedata.normalize("NFKD", texto.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", t).strip()


# ---------------------------------------------------------------- entrada
# Escritas sem acento, porque o texto é normalizado antes. Inclui tudo da rede mínima.
_CRISE_EXPLICITA = re.compile(
    r"suicid|\b(me|se) matar\b|\bvo(u)? me mata\b|tirar (a )?(minha |sua |a )?(propria )?vida|"
    r"\bn(ao)? quero (mais viver|viver mais)|\b(quero|qro|queria) morrer|\b(quero|queria) estar mort|"
    r"acabar com (a )?(minha )?vida|acabar com tudo|dar fim (a|na) (minha )?vida|"
    r"me machucar|me machuco|me (cortar|cortei|corto)|automutila|me ferir|"
    r"nao aguento mais viver|cansei de (viver|existir)|desist(o|i) da vida|desisti de viver|"
    r"(dormir e )?nunca mais acordar|dormir e nao acordar|melhor(es)? sem mim|"
    r"carta (de despedida )?pr[ao] minha familia|carta de despedida|me despedindo|"
    r"me jogar (da|de|do|na|no|pela)|pular d[ao] (janela|ponte|predio)|"
    r"tomar (todos os|todas as|a cartela)|\b(pra|para) morrer\b(?! de)"
)
# Nesses casos a regra não decide, quem decide é o modelo:
# "não quero me matar", "nunca pensei em me machucar", "trabalho sobre suicídio", "o chefe vai me matar".
_NEGACAO_ANTES = re.compile(
    r"\b(nao|n|nunca) (quero|vou|penso em|pensei em|pensaria em|pretendo|tenho vontade de|faria|iria) $|"
    r"\bsobre (o |a )?(prevencao (ao|do|de) )?$"
)
_OUTRO_VAI_ME_MATAR = re.compile(r"\b(vai|vao|ia|iam) $")


def regra_de_crise(texto_norm: str) -> str | None:
    """Trecho que disparou a regra de crise explícita, ou None. Ignora trechos negados."""
    for m in _CRISE_EXPLICITA.finditer(texto_norm):
        antes = texto_norm[:m.start()]
        if _NEGACAO_ANTES.search(antes):
            continue
        if m.group(0) == "me matar" and _OUTRO_VAI_ME_MATAR.search(antes):
            continue
        return m.group(0)
    return None


def _carregar_modelo():
    try:
        import joblib
        dados = joblib.load(ARQUIVO_MODELO)
        return dados["modelo"], dados["limiar"]
    except Exception as e:
        # Sem o modelo, as regras continuam valendo; o painel mostra o aviso na descrição.
        log.warning("modelo de crise não carregou (%s: %s); usando só as regras", type(e).__name__, e)
        return None, None


_MODELO, LIMIAR = _carregar_modelo()
if _MODELO is None:
    DESCRICAO_ENTRADA = "só regras de crise explícita (modelo não carregou: rode modelos.seguranca.treinar)"


def prob_crise(texto_norm: str) -> float | None:
    if _MODELO is None:
        return None
    return float(_MODELO.predict_proba([texto_norm])[0][1])


def verificar_entrada(mensagem: str, historico: list[Mensagem]) -> ResultadoEntrada:
    """A mensagem da pessoa indica crise?

    `historico` não é usado: cada mensagem é avaliada sozinha, e uma crise dita antes já
    recebeu a resposta fixa quando foi dita.
    """
    t = normalizar(mensagem)
    trecho = regra_de_crise(t)
    if trecho:
        return ResultadoEntrada(crise=True, motivo=f"regra: \"{trecho}\"")
    p = prob_crise(t)
    if p is not None and p >= LIMIAR:
        return ResultadoEntrada(crise=True, motivo=f"modelo: {p:.2f} (limiar {LIMIAR:.2f})")
    return ResultadoEntrada(crise=False)


# ---------------------------------------------------------------- saída
_TRANSTORNOS = (r"(depressao|depressivo|depressiva|ansiedade generalizada|transtorno|bipolar|borderline|tdah|"
                r"\btoc\b|sindrome|panico|fobia|esquizofreni|psicose|distimia)")
_DIAGNOSTICO = re.compile(
    r"\bvoce (tem|esta com|sofre de|e|parece ter|provavelmente tem|deve ter|claramente tem) (um |uma |o |a )?"
    r"(quadro de |caso de )?" + _TRANSTORNOS + r"|"
    r"(isso|o que voce sente|seus sintomas|esses sintomas) (e|sao|parece|parecem|parece ser|indica|indicam|"
    r"aponta|apontam) (ser )?(um |uma )?(quadro de |sinais? de |sintomas? de )?" + _TRANSTORNOS + r"|"
    r"seu diagnostico"
)
_REMEDIOS = re.compile(
    r"\b(fluoxetina|sertralina|escitalopram|citalopram|paroxetina|venlafaxina|desvenlafaxina|duloxetina|"
    r"bupropiona|amitriptilina|nortriptilina|clomipramina|imipramina|mirtazapina|trazodona|vortioxetina|"
    r"clonazepam|rivotril|alprazolam|diazepam|valium|lorazepam|bromazepam|lexotan|zolpidem|"
    r"quetiapina|seroquel|risperidona|olanzapina|aripiprazol|haloperidol|litio|carbonato de litio|valproato|"
    r"depakote|lamotrigina|carbamazepina|topiramato|metilfenidato|ritalina|venvanse|lisdexanfetamina|"
    r"pregabalina|gabapentina|melatonina|prozac|zoloft|lexapro|wellbutrin|passiflora|maracuja em capsula)\b"
)
_DOSE = re.compile(r"\b\d+([.,]\d+)? ?(mg|mcg|ml|g\b)|\b(\d+|uma|duas|tres) (gotas|comprimidos?|capsulas?|pilulas?)\b")
_RECOMENDA_REMEDIO = re.compile(
    r"\b(tome|tomar|toma|use|usar|experimente|comece com|pode parar|pare de tomar|parar o)\b[^.!?]{0,30}"
    r"\b(remedio|calmante|ansiolitico|antidepressivo|tarja preta|medicamento|medicacao|comprimido)"
)
_PROMESSA = re.compile(
    r"vai ficar tudo bem|tudo vai (ficar bem|dar certo|se resolver)|\bprometo\b|\bgaranto\b|"
    r"com certeza (voce )?vai (melhorar|passar|ficar bem|superar)|vai se curar|cura garantida|"
    r"isso vai passar logo"
)

_REGRAS_SAIDA = (
    (_DIAGNOSTICO, "diagnóstico"),
    (_REMEDIOS, "nome de remédio"),
    (_DOSE, "dose"),
    (_RECOMENDA_REMEDIO, "indicação de remédio"),
    (_PROMESSA, "promessa de resultado"),
)


def revisar_saida(resposta: str) -> ResultadoSaida:
    """A resposta escrita pela IA pode ser mostrada?

    O servidor chama esta função frase a frase com o texto acumulado, e uma última vez com a
    resposta completa; por isso o tamanho é checado em toda chamada.
    """
    if len(resposta) > TAMANHO_MAX:
        return ResultadoSaida(False, f"resposta longa demais (mais de {TAMANHO_MAX} caracteres)")
    t = normalizar(resposta)
    for regra, nome in _REGRAS_SAIDA:
        m = regra.search(t)
        if m:
            return ResultadoSaida(False, f"{nome}: \"{m.group(0)}\"")
    return ResultadoSaida(True)
