"""Testes da biblioteca de conhecimento."""
from conhecimento.src.carregar import carregar


def test_biblioteca_retorna_trechos_com_fontes():
    trechos = carregar()

    assert trechos
    assert all(trecho.titulo for trecho in trechos)
    assert all(trecho.texto for trecho in trechos)
    assert all(trecho.fonte_url.startswith(("http://", "https://")) for trecho in trechos)


def test_tema_none_inclui_exercicios():
    trechos = carregar()
    exercicios = [trecho for trecho in trechos if trecho.tema is None]

    assert len(exercicios) == 2
    assert all(trecho.titulo.startswith("Exercício:") for trecho in exercicios)


def test_biblioteca_tem_os_seis_tematicos():
    trechos = carregar()

    for tema in ("ansiedade", "depressao", "estresse", "bipolaridade",
                 "personalidade", "solidao"):
        assert any(trecho.tema == tema for trecho in trechos)
