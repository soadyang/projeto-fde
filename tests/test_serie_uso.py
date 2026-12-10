"""R3b, S1: a série de "Uso" em GET /api/uso/serie (critérios 1 a 5, portas 5 e 9).

O relógio da suíte está parado em 30/11/2026, uma segunda-feira (`tests/conftest.py`).
Os eventos são gravados com hora local sem fuso, como o `switch` grava (`created_at` no relógio do processo).
"""

from datetime import datetime
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from switch.api import create_app
from tests.sessao import como

ADMIN = "admin@empresa.ficticia"
ANA = "ana@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
IGOR = "gestor.juridico@empresa.ficticia"
CARLA = "carla@empresa.ficticia"


class _Gateway:
    def complete(self, model_id, messages):
        return "resposta", 1, 1


@pytest.fixture
def ctx(tmp_path, monkeypatch):
    monkeypatch.delenv("SWITCH_USD_BRL", raising=False)
    app = create_app(db_path=tmp_path / "switch.db", gateway=_Gateway(), api_key="k")
    return TestClient(app), app.state.store


def _turn(store, email, route, when, *, tokens=(10, 5), cost=0.0, kind="turn", sector=None):
    user = store.user_by_email(email)
    slug = sector or user["sector_slug"]
    store.add_event(
        user_id=user["id"],
        sector_id=store.sector_by_slug(slug)["id"],
        event_type=kind,
        route=route,
        route_reason="pedido curto e direto",
        model_id="cheap-gemini",
        prompt_tokens=tokens[0] if kind == "turn" else 0,
        completion_tokens=tokens[1] if kind == "turn" else 0,
        cost_usd=cost,
        at=when,
    )


def _serie(client, email, **params):
    response = como(client, email).get("/api/uso/serie", params=params)
    assert response.status_code == 200, response.text
    return response.json()


def _chaves(body):
    seen = []
    for ponto in body["pontos"]:
        if ponto["chave"] not in seen:
            seen.append(ponto["chave"])
    return seen


# ---------------------------------------------------------------- critério 1: janelas


def test_day_window_has_every_day_of_the_month_and_one_point_per_route(ctx):
    client, _ = ctx
    body = _serie(client, ADMIN, periodo="dia", month="2026-11")
    assert body["periodo"] == "dia"
    assert len(_chaves(body)) == 30
    assert len(body["pontos"]) == 90
    assert _chaves(body)[0] == "2026-11-01" and _chaves(body)[-1] == "2026-11-30"
    assert body["pontos"][0]["rotulo"] == "01/11"
    assert {p["rota"] for p in body["pontos"]} == {"numero", "simples", "forte"}


def test_without_periodo_it_is_day_of_the_current_month(ctx):
    client, _ = ctx
    body = _serie(client, ADMIN)
    assert body["periodo"] == "dia"
    assert _chaves(body)[0] == "2026-11-01" and len(_chaves(body)) == 30


def test_week_window_is_twelve_weeks_monday_to_sunday_ending_this_week(ctx):
    client, _ = ctx
    body = _serie(client, ADMIN, periodo="semana")
    chaves = _chaves(body)
    assert len(chaves) == 12
    assert chaves[-1] == "2026-11-30"  # a semana corrente começa na segunda, 30/11
    assert chaves[0] == "2026-09-14"
    assert body["pontos"][-1]["rotulo"] == "30/11 a 06/12"
    assert all(datetime.fromisoformat(c).weekday() == 0 for c in chaves)


def test_month_window_is_the_same_twelve_months_the_month_selector_offers(ctx):
    client, _ = ctx
    body = _serie(client, ADMIN, periodo="mes")
    meses = como(client, ADMIN).get("/api/uso").json()["meses"]
    assert _chaves(body) == [m["valor"] for m in reversed(meses)]
    assert len(_chaves(body)) == 12


def test_year_window_with_turns_only_this_year_has_one_period(ctx):
    client, store = ctx
    _turn(store, ANA, "simples", datetime(2026, 3, 2, 10))
    body = _serie(client, ADMIN, periodo="ano")
    assert _chaves(body) == ["2026"]


def test_year_window_runs_from_the_oldest_year_with_a_turn(ctx):
    client, store = ctx
    _turn(store, ANA, "simples", datetime(2024, 6, 2, 10))
    body = _serie(client, ADMIN, periodo="ano")
    assert _chaves(body) == ["2024", "2025", "2026"]


@pytest.mark.parametrize("value", ["hora", "DIA", "semanal"])
def test_unknown_periodo_is_422(ctx, value):
    client, _ = ctx
    response = como(client, ADMIN).get("/api/uso/serie", params={"periodo": value})
    assert response.status_code == 422
    assert response.json()["detail"] == "Período desconhecido."


def test_without_session_is_401(ctx):
    client, _ = ctx
    client.cookies.clear()
    assert client.get("/api/uso/serie").status_code == 401


# ---------------------------------------------------------------- critério 2: só turnos, dia de created_at, igual a GET /api/uso


def test_only_turns_count(ctx):
    client, store = ctx
    _turn(store, ANA, "forte", datetime(2026, 11, 10, 9), tokens=(100, 50))
    _turn(store, ANA, "forte", datetime(2026, 11, 10, 10), kind="blocked_by_limit")
    _turn(store, IGOR, None, datetime(2026, 11, 10, 11), kind="access_denied")
    body = _serie(client, ADMIN, periodo="dia", month="2026-11")
    dia = [p for p in body["pontos"] if p["chave"] == "2026-11-10"]
    assert sum(p["turnos"] for p in dia) == 1
    assert sum(p["tokens"] for p in dia) == 150


def test_a_turn_belongs_to_the_day_written_in_created_at(ctx):
    client, store = ctx
    _turn(store, ANA, "simples", datetime(2026, 11, 30, 23, 59))
    _turn(store, ANA, "simples", datetime(2026, 12, 1, 0, 0))
    nov = _serie(client, ADMIN, periodo="dia", month="2026-11")
    dez = _serie(client, ADMIN, periodo="dia", month="2026-12")
    assert sum(p["turnos"] for p in nov["pontos"]) == 1
    assert [p["chave"] for p in nov["pontos"] if p["turnos"]] == ["2026-11-30"]
    assert sum(p["turnos"] for p in dez["pontos"]) == 1
    assert [p["chave"] for p in dez["pontos"] if p["turnos"]] == ["2026-12-01"]
    semana = _serie(client, ADMIN, periodo="semana")
    assert [(p["chave"], p["turnos"]) for p in semana["pontos"] if p["turnos"]] == [("2026-11-30", 2)]


def _november(store):
    _turn(store, ANA, "numero", datetime(2026, 11, 3, 9), tokens=(40, 20), cost=0.0)
    _turn(store, ANA, "simples", datetime(2026, 11, 3, 10), tokens=(30, 10), cost=0.000123)
    _turn(store, ANA, "forte", datetime(2026, 11, 17, 10), tokens=(300, 200), cost=0.004567)
    _turn(store, BRUNO, "forte", datetime(2026, 11, 20, 10), tokens=(500, 400), cost=0.009871)
    _turn(store, CARLA, "simples", datetime(2026, 11, 21, 10), tokens=(70, 30), cost=0.000222)
    _turn(store, CARLA, "forte", datetime(2026, 11, 21, 11), kind="blocked_by_limit")
    # Outro mês: não entra no dia de novembro.
    _turn(store, ANA, "forte", datetime(2026, 10, 31, 23, 0), tokens=(900, 900), cost=0.5)


def _sum(body):
    tokens = sum(p["tokens"] for p in body["pontos"])
    custo = sum(Decimal(str(p["custo"])) for p in body["pontos"])
    turns = {r: sum(p["turnos"] for p in body["pontos"] if p["rota"] == r) for r in ("numero", "simples", "forte")}
    return tokens, custo, turns


@pytest.mark.parametrize(
    "email,where",
    [(ADMIN, "company"), (HELENA, "sector"), (IGOR, "sector"), (ANA, "person"), (BRUNO, "person")],
)
def test_day_series_of_a_month_sums_to_what_uso_shows(ctx, email, where):
    client, store = ctx
    _november(store)
    body = _serie(client, email, periodo="dia", month="2026-11")
    uso = como(client, email).get("/api/uso", params={"month": "2026-11"}).json()
    total = {"company": lambda: uso["company"], "sector": lambda: uso["sectors"][0], "person": lambda: uso["person"]}[where]()
    tokens, custo, turns = _sum(body)
    assert tokens == total["tokens"]
    assert custo == Decimal(total["cost_usd"])
    assert turns == total["turns"]


# ---------------------------------------------------------------- critério 3: alcance


def test_the_collaborator_sees_only_her_own_turns(ctx):
    client, store = ctx
    _november(store)
    body = _serie(client, ANA, periodo="mes")
    assert sum(p["turnos"] for p in body["pontos"]) == 4  # três em novembro e um em outubro, todos dela
    assert all(p["tokens"] != 900 for p in body["pontos"] if p["chave"] == "2026-11")
    nov = [p for p in body["pontos"] if p["chave"] == "2026-11"]
    assert sum(p["tokens"] for p in nov) == 60 + 40 + 500


def test_the_manager_sees_only_turns_recorded_in_his_sector(ctx):
    client, store = ctx
    _november(store)
    igor = _serie(client, IGOR, periodo="dia", month="2026-11")
    assert sum(p["turnos"] for p in igor["pontos"]) == 1
    assert sum(p["tokens"] for p in igor["pontos"]) == 100
    helena = _serie(client, HELENA, periodo="dia", month="2026-11")
    assert sum(p["turnos"] for p in helena["pontos"]) == 4


# ---------------------------------------------------------------- critério 4: medida do custo


def test_cost_comes_in_dollars_without_rate(ctx):
    client, store = ctx
    _november(store)
    body = _serie(client, ADMIN, periodo="dia", month="2026-11")
    assert body["medida_custo"] == "usd"
    ponto = next(p for p in body["pontos"] if p["chave"] == "2026-11-20" and p["rota"] == "forte")
    assert ponto["custo"] == pytest.approx(0.009871)
    assert ponto["custo_label"] == "US$ 0,009871"


def test_cost_comes_in_reais_with_rate(ctx, monkeypatch):
    client, store = ctx
    _november(store)
    monkeypatch.setenv("SWITCH_USD_BRL", "5")
    body = _serie(client, ADMIN, periodo="dia", month="2026-11")
    assert body["medida_custo"] == "brl"
    ponto = next(p for p in body["pontos"] if p["chave"] == "2026-11-20" and p["rota"] == "forte")
    assert ponto["custo"] == pytest.approx(0.049355)
    assert ponto["custo_label"] == "R$ 0,049355"


# ---------------------------------------------------------------- critério 5: vazio


def test_window_without_turns_is_empty_with_zero_points(ctx):
    client, store = ctx
    _turn(store, ANA, "forte", datetime(2026, 11, 10, 9), kind="blocked_by_limit")
    body = _serie(client, ADMIN, periodo="dia", month="2026-11")
    assert body["vazio"] is True
    assert len(body["pontos"]) == 90
    assert all(p["tokens"] == 0 and p["turnos"] == 0 and p["custo"] == 0 for p in body["pontos"])


def test_window_with_one_turn_is_not_empty(ctx):
    client, store = ctx
    _turn(store, ANA, "simples", datetime(2026, 11, 10, 9))
    assert _serie(client, ADMIN, periodo="dia", month="2026-11")["vazio"] is False
    # O mesmo turno não está na janela de outubro.
    assert _serie(client, ADMIN, periodo="dia", month="2026-10")["vazio"] is True


def test_screen_reader_sentence_has_the_window_total_per_route(ctx):
    client, store = ctx
    _november(store)
    body = _serie(client, ADMIN, periodo="dia", month="2026-11")
    assert "rota número, 60 tokens" in body["resumo_tokens"]
    assert "rota forte, 1.400 tokens" in body["resumo_tokens"]
    assert body["janela"] in body["resumo_tokens"]
