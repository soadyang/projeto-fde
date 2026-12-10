"""Achados da banca, S1: a baseline e a meta dos cartões de custo em real (critérios 1 a 3)."""

import pytest

from tests.test_indicadores import _card, _client, _panel

CUSTO = ("custo_conjunto", "custo_turno", "custo_pessoa")
OUTROS = ("pessoas_ativas", "rotas_certas")


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.delenv("SWITCH_USD_BRL", raising=False)
    return _client(tmp_path)


# ---------------------------------------------------------------- 1: com cotação, real primeiro
@pytest.mark.parametrize(
    "id_, baseline, meta",
    [
        (
            "custo_conjunto",
            "R$ 2,711346 (US$ 0,492972), o conjunto todo no modelo forte",
            "até R$ 1,355673 (US$ 0,246486), a metade do baseline",
        ),
        (
            "custo_turno",
            "R$ 0,1353 (US$ 0,0246), a média do conjunto no modelo forte",
            "até R$ 0,0677 (US$ 0,0123), a metade",
        ),
        (
            "custo_pessoa",
            "R$ 110 a 165 (US$ 20 a 30), licença a preço de tabela",
            "até R$ 55 (US$ 10)",
        ),
    ],
)
def test_cost_cards_write_real_then_dollar_when_the_rate_is_set(client, monkeypatch, id_, baseline, meta):
    monkeypatch.setenv("SWITCH_USD_BRL", "5,50")
    card = _card(_panel(client), id_)
    assert card["baseline"] == baseline
    assert card["meta"] == meta


def test_real_follows_the_rate_and_keeps_the_dollar_places(client, monkeypatch):
    monkeypatch.setenv("SWITCH_USD_BRL", "5.6696")
    panel = _panel(client)
    # 0,492972 x 5,6696 = 2,79495405... -> seis casas; 0,0246 x 5,6696 = 0,13947... -> quatro casas
    assert _card(panel, "custo_conjunto")["baseline"].startswith("R$ 2,794954 (US$ 0,492972)")
    assert _card(panel, "custo_turno")["baseline"].startswith("R$ 0,1395 (US$ 0,0246)")
    # 20 x 5,6696 = 113,392 e 30 x 5,6696 = 170,088 -> inteiros, como o dólar
    assert _card(panel, "custo_pessoa")["baseline"].startswith("R$ 113 a 170 (US$ 20 a 30)")
    assert _card(panel, "custo_pessoa")["meta"] == "até R$ 57 (US$ 10)"


# ---------------------------------------------------------------- 2: sem cotação, só dólar
@pytest.mark.parametrize("valor", [None, "", "abc"])
def test_without_a_rate_the_cost_cards_stay_in_dollars(client, monkeypatch, valor):
    if valor is not None:
        monkeypatch.setenv("SWITCH_USD_BRL", valor)
    panel = _panel(client)
    assert _card(panel, "custo_conjunto")["baseline"] == "US$ 0,492972, o conjunto todo no modelo forte"
    assert _card(panel, "custo_conjunto")["meta"] == "até US$ 0,246486, a metade do baseline"
    assert _card(panel, "custo_turno")["baseline"] == "US$ 0,0246, a média do conjunto no modelo forte"
    assert _card(panel, "custo_pessoa")["meta"] == "até US$ 10"
    for id_ in CUSTO:
        assert "R$" not in _card(panel, id_)["baseline"] + _card(panel, id_)["meta"]


# ---------------------------------------------------------------- 3: os outros cartões não mudam
def test_cards_that_are_not_cost_keep_their_text_with_or_without_rate(client, monkeypatch):
    sem = _panel(client)
    monkeypatch.setenv("SWITCH_USD_BRL", "5,50")
    com = _panel(client)
    for id_ in OUTROS:
        assert (_card(com, id_)["baseline"], _card(com, id_)["meta"]) == (_card(sem, id_)["baseline"], _card(sem, id_)["meta"])
        assert "R$" not in _card(com, id_)["baseline"] + _card(com, id_)["meta"]
    assert com["protecao"]["baseline"] == sem["protecao"]["baseline"]
    assert com["protecao"]["meta"] == sem["protecao"]["meta"]
