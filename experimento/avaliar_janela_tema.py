"""Compara quantas mensagens da pessoa o modelo de tema deve ler (a janela).

Usa as 40 conversas do experimento e repete as regras do pipeline: pula mensagens de crise e
intenções sem tema (cumprimentar, agradecer, fora do tema); com confiança >= limiar o bot segue
com o tema, abaixo pede detalhes. Só o modelo de tema muda; a IA não é chamada. As traduções são
feitas em lote (poucas chamadas ao Gemini).

    python -m experimento.avaliar_janela_tema --janelas 2 3
"""
import argparse
import json
from pathlib import Path

from modelos.tema.traducao import traduzir_lote
from servidor.contratos import INTENCOES_SEM_TEMA, Mensagem
from servidor.partes import intencao, seguranca, tema

PASTA = Path(__file__).resolve().parent


def montar_textos(conversas: list[dict], janela: int) -> list[tuple[str, str, int, str]]:
    """(conversa, tema_esperado, turno, texto que o modelo lê) para cada mensagem que passa pelo tema."""
    itens = []
    for c in conversas:
        if not c.get("tema_esperado"):
            continue
        historico: list[Mensagem] = []
        for turno, msg in enumerate(c["mensagens"], 1):
            crise = seguranca.verificar_entrada(msg, historico).crise
            sem_tema = intencao.classificar(msg).intencao in INTENCOES_SEM_TEMA
            if not crise and not sem_tema:
                tema.JANELA = janela
                itens.append((c["id"], c["tema_esperado"], turno, tema._texto(msg, historico)))
            historico.append(Mensagem("usuario", msg))
            historico.append(Mensagem("bot", "..."))
    return itens


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--conversas", type=Path, default=PASTA / "conversas.json")
    ap.add_argument("--janelas", type=int, nargs="+", default=[2, 3])
    ap.add_argument("--limiar", type=float, default=0.5)
    args = ap.parse_args()

    conversas = json.loads(args.conversas.read_text(encoding="utf-8"))
    por_janela = {j: montar_textos(conversas, j) for j in args.janelas}

    textos = sorted({t for itens in por_janela.values() for *_, t in itens})
    traducao = {}
    for i in range(0, len(textos), 20):
        lote = textos[i:i + 20]
        traducao.update(zip(lote, traduzir_lote(lote)))

    print(f"{'janela':>6} | mensagens | segue com o tema | acerta quando segue | acerta no total")
    for j, itens in por_janela.items():
        segue = certos_segue = certos = 0
        for _, esperado, _, texto in itens:
            probs = tema._modelo.predict_proba([traducao[texto]])[0]
            k = probs.argmax()
            previsto, conf = tema._classes[k], probs[k]
            certos += previsto == esperado
            if conf >= args.limiar:
                segue += 1
                certos_segue += previsto == esperado
        n = len(itens)
        print(f"{j:>6} | {n:>9} | {segue:>3} ({segue / n:.0%})        "
              f"| {certos_segue:>3}/{segue} ({certos_segue / max(segue, 1):.0%})     "
              f"| {certos:>3}/{n} ({certos / n:.0%})")


if __name__ == "__main__":
    main()
