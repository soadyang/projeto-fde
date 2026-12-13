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


def test_at_the_break_even_the_real_sentence_says_equal(tmp_path, monkeypatch):
    monkeypatch.setenv("SWITCH_USD_BRL", COTACAO)
    body = _sim(_client(tmp_path), licenca_usd="0.21", perguntas_dia="1")
    assert body["resultado"]["situacao"] == "no ponto"
    assert body["resultado"]["frase_real"].endswith("igual à licença de R$ 1,19 (US$ 0,21).")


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
