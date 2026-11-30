"""Testes da parte de tema (sem internet: a tradução é substituída por uma tradução fixa)."""
import time

import pytest

from servidor.contratos import TEMAS, Mensagem
from servidor.partes import tema

TRADUCOES = {
    "meu coração dispara do nada e acho que vou morrer": "my heart races out of nowhere and I think I'm going to die",
    "fui diagnosticado com bipolar e o lítio tá me dando tremor": "I was diagnosed bipolar and lithium is giving me tremors",
}


@pytest.fixture(autouse=True)
def traducao_fixa(monkeypatch):
    monkeypatch.setattr(tema, "traduzir", lambda texto: TRADUCOES.get(texto.split("\n")[-1]))


def test_formato_do_resultado():
    r = tema.classificar("meu coração dispara do nada e acho que vou morrer", [])
    assert r.tema in TEMAS
    assert set(r.probabilidades) == set(TEMAS)
    assert sum(r.probabilidades.values()) == pytest.approx(1.0, abs=1e-6)
    assert r.confianca == pytest.approx(r.probabilidades[r.tema])


def test_temas_claros():
    assert tema.classificar("meu coração dispara do nada e acho que vou morrer", []).tema == "ansiedade"
    assert tema.classificar("fui diagnosticado com bipolar e o lítio tá me dando tremor", []).tema == "bipolaridade"


def test_sem_traducao_ainda_responde():
    r = tema.classificar("uma frase que a tradução não conhece", [])
    assert r.tema in TEMAS and 0 <= r.confianca <= 1


def test_usa_as_ultimas_mensagens_da_pessoa():
    historico = [Mensagem("usuario", "primeira"), Mensagem("bot", "resposta"), Mensagem("usuario", "segunda"),
                 Mensagem("bot", "resposta"), Mensagem("usuario", "terceira")]
    assert tema.JANELA == 3
    assert tema._texto("quarta", historico) == "segunda\nterceira\nquarta"
    assert tema._texto("segunda", historico[:2]) == "primeira\nsegunda"
    assert tema._texto("única", []) == "única"


def test_rapido_sem_contar_a_traducao():
    inicio = time.perf_counter()
    for _ in range(20):
        tema.classificar("meu coração dispara do nada e acho que vou morrer", [])
    assert (time.perf_counter() - inicio) / 20 < 0.2
