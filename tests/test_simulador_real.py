"""Validação externa, S5: o real em todo texto do Simulador e no custo por turno (critérios 20, 21 e 23; AD-058, AD-081).

Medição sintética do repositório, banco temporário.
"""

import pytest

from tests.sessao import como
from tests.test_simulador import ADMIN, _client

COTACAO = "5.6696"
FRASE_REAL = (
    "Neste cenário o pago por uso custa R$ 11,73 (US$ 2,07) por pessoa no mês, "
    "abaixo da licença de R$ 113,39 (US$ 20,00)."
)
CENARIO_REAL = (
    "200 pessoas, licença de R$ 113,39 (US$ 20,00), 10 perguntas por dia, 22 dias no mês, "
    "R$ 0,0533 (US$ 0,0094) por turno"
)
LICENCA_REAL = "R$ 113,39 (US$ 20,00)"


@pytest.fixture(autouse=True)
def _env(monkeypatch):
    monkeypatch.delenv("SWITCH_USD_BRL", raising=False)
    monkeypatch.delenv("SWITCH_MACHINE_MONTHLY_USD", raising=False)


def _sim(client, **params):
    response = como(client, ADMIN).get("/api/simulador", params=params)
    assert response.status_code == 200, response.text
    return response.json()


def test_with_the_rate_the_three_texts_come_in_real_first(tmp_path, monkeypatch):
    monkeypatch.setenv("SWITCH_USD_BRL", COTACAO)
    body = _sim(_client(tmp_path))
    assert body["resultado"]["frase_real"] == FRASE_REAL
    assert body["resultado"]["cenario_real"] == CENARIO_REAL
    assert body["entrada"]["licenca_real"] == LICENCA_REAL


def test_with_the_rate_the_dollar_texts_stay_as_they_were(tmp_path, monkeypatch):
    sem = _sim(_client(tmp_path / "a"))
    monkeypatch.setenv("SWITCH_USD_BRL", COTACAO)
    com = _sim(_client(tmp_path / "b"))
    for chave in ("frase", "cenario"):
        assert com["resultado"][chave] == sem["resultado"][chave]
    assert com["entrada"]["licenca_label"] == sem["entrada"]["licenca_label"] == "US$ 20,00"


def test_with_the_rate_equal_dollars_but_lower_reais_says_below(tmp_path, monkeypatch):
    # Pendências antes da tag, critério 6: com a cotação, o "igual" é decidido nos centavos de real.
    monkeypatch.setenv("SWITCH_USD_BRL", COTACAO)
    body = _sim(_client(tmp_path), licenca_usd="0.21", perguntas_dia="1")
    assert body["resultado"]["situacao"] == "abaixo"
    assert body["resultado"]["frase_real"] == (
        "Neste cenário o pago por uso custa R$ 1,17 (US$ 0,21) por pessoa no mês, "
        "abaixo da licença de R$ 1,19 (US$ 0,21)."
    )


def test_with_the_rate_equal_reais_says_equal(tmp_path, monkeypatch):
    # Critérios 1 e 2: o caso forte, R$ 3,52 dos dois lados.
    monkeypatch.setenv("SWITCH_USD_BRL", COTACAO)
    body = _sim(_client(tmp_path), licenca_usd="0.62", perguntas_dia="3")
    assert body["resultado"]["situacao"] == "no ponto"
    assert body["resultado"]["frase_real"] == (
        "Neste cenário o pago por uso custa R$ 3,52 (US$ 0,62) por pessoa no mês, "
        "igual à licença de R$ 3,52 (US$ 0,62)."
    )


def test_with_the_rate_higher_reais_says_above(tmp_path, monkeypatch):
    # Critério 1: R$ 1,17 contra R$ 1,13.
    monkeypatch.setenv("SWITCH_USD_BRL", COTACAO)
    body = _sim(_client(tmp_path), licenca_usd="0.20", perguntas_dia="1")
    assert body["resultado"]["situacao"] == "acima"
    assert body["resultado"]["frase_real"].endswith(
        "por pessoa no mês, acima da licença de R$ 1,13 (US$ 0,20)."
    )


def test_with_the_rate_the_initial_scenario_stays_below(tmp_path, monkeypatch):
    # Critérios 1 e 4.
    monkeypatch.setenv("SWITCH_USD_BRL", COTACAO)
    body = _sim(_client(tmp_path))
    assert body["resultado"]["situacao"] == "abaixo"
    assert body["resultado"]["frase_real"] == FRASE_REAL


def test_with_the_rate_the_dollar_sentence_keeps_the_dollar_decision(tmp_path, monkeypatch):
    # Critério 3: a `frase` em dólar é a mesma da resposta sem cotação, mesmo com `situacao` em real.
    sem = _sim(_client(tmp_path / "a"), licenca_usd="0.21", perguntas_dia="1")
    monkeypatch.setenv("SWITCH_USD_BRL", COTACAO)
    com = _sim(_client(tmp_path / "b"), licenca_usd="0.21", perguntas_dia="1")
    assert com["resultado"]["frase"] == sem["resultado"]["frase"] == (
        "Neste cenário o pago por uso custa US$ 0,21 por pessoa no mês, igual à licença de US$ 0,21."
    )
    assert com["resultado"]["situacao"] == "abaixo"


def test_without_the_rate_the_dollar_cents_decide(tmp_path):
    # Critério 5: sem cotação, os centavos de dólar como hoje.
    body = _sim(_client(tmp_path), licenca_usd="0.21", perguntas_dia="1")
    assert body["resultado"]["situacao"] == "no ponto"
    assert "frase_real" not in body["resultado"]


def test_without_the_rate_the_three_keys_do_not_come(tmp_path):
    body = _sim(_client(tmp_path))
    assert "frase_real" not in body["resultado"]
    assert "cenario_real" not in body["resultado"]
    assert "licenca_real" not in body["entrada"]
    assert body["resultado"]["frase"].endswith("abaixo da licença de US$ 20,00.")


def test_the_turn_cost_in_real_has_four_places_and_the_set_cost_keeps_six(tmp_path, monkeypatch):
    monkeypatch.setenv("SWITCH_USD_BRL", COTACAO)
    response = como(_client(tmp_path), ADMIN).get("/api/indicadores", params={"month": "2026-11"})
    assert response.status_code == 200, response.text
    cards = {card["id"]: card for card in response.json()["indicadores"]}
    assert cards["custo_turno"]["medido_brl_label"] == "R$ 0,0533"
    assert len(cards["custo_conjunto"]["medido_brl_label"].rpartition(",")[2]) == 6
