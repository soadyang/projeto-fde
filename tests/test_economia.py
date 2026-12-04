"""Economia estimada na página de uso, S1 (critérios 1 a 10 do plano `economia-estimada`)."""

from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from switch.api import create_app
from switch.usage import format_brl, machine_from_env
from tests.sessao import como

ADMIN = "admin@empresa.ficticia"
ANA = "ana@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
IGOR = "gestor.juridico@empresa.ficticia"
TZ = timezone(timedelta(hours=-3))
WHEN = datetime(2026, 11, 18, 12, tzinfo=TZ)
MONTH = {"month": "2026-11"}
NOTICE = "custo da máquina não incluído"


class _Gateway:
    def complete(self, model_id, messages):
        return "texto", 1, 1


@pytest.fixture(autouse=True)
def _sem_variaveis(monkeypatch):
    monkeypatch.delenv("SWITCH_MACHINE_MONTHLY_USD", raising=False)
    monkeypatch.delenv("SWITCH_USD_BRL", raising=False)


def _client(tmp_path):
    app = create_app(db_path=tmp_path / "switch.db", gateway=_Gateway(), api_key="test-key")
    return TestClient(app), app.state.store


def _event(store, email, route, prompt, completion, cost=0, model_id="local-qwen", event_type="turn"):
    user = store.user_by_email(email)
    sector = store.sector_by_slug(user["sector_slug"])
    store.add_event(
        user_id=user["id"],
        sector_id=sector["id"],
        event_type=event_type,
        route=route,
        route_reason="pedido curto e direto",
        model_id=model_id,
        prompt_tokens=prompt,
        completion_tokens=completion,
        cost_usd=cost,
        at=WHEN,
    )


def _seed_ana(store):
    """Critério 1: um turno simples na máquina (500 + 200) e um de número (1000 + 500)."""
    _event(store, ANA, "simples", 500, 200)
    _event(store, ANA, "numero", 1000, 500)


def _uso(client, email, **params):
    return como(client, email).get("/api/uso", params={**MONTH, **params})


def test_admin_reads_both_routes_and_the_gross_total(tmp_path):
    client, store = _client(tmp_path)
    _seed_ana(store)
    body = _uso(client, ADMIN).json()
    assert body["estimated_numero_label"] == "US$ 0,014 estimado"
    assert body["estimated_simples_label"] == "US$ 0,006 estimado"
    assert body["estimated_gross_label"] == "US$ 0,02 estimado"
    assert body["estimated_empty"] is False


def test_strong_route_and_non_turn_events_stay_out(tmp_path):
    client, store = _client(tmp_path)
    _seed_ana(store)
    _event(store, ANA, "forte", 500, 200, cost=0.006, model_id="strong-gemini")
    _event(store, ANA, "simples", 500, 200, event_type="blocked_by_limit")
    _event(store, ANA, "numero", 1000, 500, event_type="access_denied")
    _event(store, ANA, "simples", 500, 200, event_type="attachment_rejected")
    body = _uso(client, ADMIN).json()
    assert body["estimated_gross_label"] == "US$ 0,02 estimado"
    assert body["estimated_numero_label"] == "US$ 0,014 estimado"
    assert body["estimated_simples_label"] == "US$ 0,006 estimado"


def test_only_strong_turns_leave_the_savings_empty(tmp_path):
    client, store = _client(tmp_path)
    _event(store, ANA, "forte", 500, 200, cost=0.006, model_id="strong-gemini")
    _event(store, ANA, "simples", 500, 200, event_type="blocked_by_limit")
    body = _uso(client, ADMIN).json()
    assert body["estimated_empty"] is True
    assert body["estimated_gross_label"] == "US$ 0,00 estimado"
    # Critério 11: a máquina e a frase continuam no bloco vazio.
    assert body["machine_notice"] == NOTICE


def test_manager_reads_only_the_own_sector(tmp_path):
    client, store = _client(tmp_path)
    _seed_ana(store)
    helena = _uso(client, HELENA).json()
    assert helena["estimated_gross_label"] == "US$ 0,02 estimado"
    assert helena["estimated_empty"] is False
    igor = _uso(client, IGOR).json()
    assert igor["estimated_gross_label"] == "US$ 0,00 estimado"
    assert igor["estimated_empty"] is True


@pytest.mark.parametrize("raw", [None, "", "abc", "-1", "1.000,50"])
def test_machine_not_stated_shows_the_notice_and_no_balance(tmp_path, monkeypatch, raw):
    if raw is not None:
        monkeypatch.setenv("SWITCH_MACHINE_MONTHLY_USD", raw)
    client, store = _client(tmp_path)
    _seed_ana(store)
    response = _uso(client, ADMIN)
    assert response.status_code == 200
    body = response.json()
    assert body["machine_notice"] == NOTICE
    assert body["machine_monthly_usd"] is None
    assert body["machine_label"] is None
    assert body["estimated_net_usd"] is None
    assert body["estimated_net_label"] is None


@pytest.mark.parametrize("raw", ["abc", "-1", "1.000,50", " "])
def test_invalid_machine_variable_counts_as_not_stated(raw):
    assert machine_from_env(raw) is None


def test_machine_variable_accepts_dot_and_comma():
    assert machine_from_env("100") == Decimal("100.00")
    assert machine_from_env("99,5") == Decimal("99.50")
    assert machine_from_env("0") == Decimal("0.00")
    assert machine_from_env(None) is None


def test_machine_stated_shows_machine_and_balance(tmp_path, monkeypatch):
    monkeypatch.setenv("SWITCH_MACHINE_MONTHLY_USD", "100")
    client, store = _client(tmp_path)
    _seed_ana(store)
    body = _uso(client, ADMIN).json()
    assert body["machine_label"] == "US$ 100,00"
    assert body["estimated_net_label"] == "-US$ 99,98 estimado"
    assert body["machine_notice"] is None


def test_machine_zero_leaves_the_balance_equal_to_the_gross(tmp_path, monkeypatch):
    monkeypatch.setenv("SWITCH_MACHINE_MONTHLY_USD", "0")
    client, store = _client(tmp_path)
    _seed_ana(store)
    body = _uso(client, ADMIN).json()
    assert body["machine_label"] == "US$ 0,00"
    assert body["estimated_net_label"] == body["estimated_gross_label"] == "US$ 0,02 estimado"
    assert body["machine_notice"] is None


def test_query_wins_over_the_variable_and_stays_strict(tmp_path, monkeypatch):
    monkeypatch.setenv("SWITCH_MACHINE_MONTHLY_USD", "100")
    client, store = _client(tmp_path)
    _seed_ana(store)
    body = _uso(client, ADMIN, machine_monthly_usd="50").json()
    assert body["machine_label"] == "US$ 50,00"
    assert body["estimated_net_label"] == "-US$ 49,98 estimado"
    bad = _uso(client, ADMIN, machine_monthly_usd="abc")
    assert bad.status_code == 422
    assert bad.json()["detail"] == "Informe o custo da máquina em dólares."


def test_manager_never_gets_machine_or_balance(tmp_path, monkeypatch):
    monkeypatch.setenv("SWITCH_MACHINE_MONTHLY_USD", "100")
    client, store = _client(tmp_path)
    _seed_ana(store)
    for params in ({}, {"machine_monthly_usd": "100"}):
        helena = _uso(client, HELENA, **params).json()
        assert helena["machine_monthly_usd"] is None
        assert helena["machine_label"] is None
        assert helena["estimated_net_usd"] is None
        assert helena["estimated_net_label"] is None
        assert helena["machine_notice"] == NOTICE
        assert helena["estimated_gross_label"] == "US$ 0,02 estimado"
    admin = _uso(client, ADMIN).json()
    assert admin["estimated_net_label"] == "-US$ 99,98 estimado"


def test_manager_without_variable_gets_the_notice_too(tmp_path):
    client, store = _client(tmp_path)
    _seed_ana(store)
    helena = _uso(client, HELENA).json()
    assert helena["machine_notice"] == NOTICE
    assert helena["estimated_net_usd"] is None


def test_rate_puts_reais_under_each_value_of_the_block(tmp_path, monkeypatch):
    monkeypatch.setenv("SWITCH_USD_BRL", "5,50")
    monkeypatch.setenv("SWITCH_MACHINE_MONTHLY_USD", "100")
    client, store = _client(tmp_path)
    _seed_ana(store)
    body = _uso(client, ADMIN).json()
    assert body["cotacao"]["label"] == "R$ 5,50"
    assert body["estimated_gross_brl_label"] == "R$ 0,11"
    assert body["estimated_numero_brl_label"] == "R$ 0,077"
    assert body["estimated_simples_brl_label"] == "R$ 0,033"
    assert body["machine_monthly_brl_label"] == "R$ 550,00"
    assert body["estimated_net_brl_label"] == "-R$ 549,89"


def test_without_rate_the_block_stays_in_dollars(tmp_path):
    client, store = _client(tmp_path)
    _seed_ana(store)
    body = _uso(client, ADMIN).json()
    assert body["cotacao"] is None
    assert not [key for key in body if key.endswith("_brl") or key.endswith("_brl_label")]


def test_negative_reais_keep_the_sign_before_the_symbol():
    assert format_brl(Decimal("-549.89")) == "-R$ 549,89"
    assert format_brl(Decimal("0.11")) == "R$ 0,11"


def test_collaborator_gets_no_savings_and_no_machine(tmp_path, monkeypatch):
    monkeypatch.setenv("SWITCH_MACHINE_MONTHLY_USD", "100")
    client, store = _client(tmp_path)
    _seed_ana(store)
    response = _uso(client, ANA)
    body = response.json()
    assert not [key for key in body if key.startswith(("estimated_", "machine_"))]
    assert not [key for key in body["person"] if key.startswith(("estimated_", "machine_"))]
    assert "estimado" not in response.text
    assert NOTICE not in response.text
    monkeypatch.setenv("SWITCH_USD_BRL", "5,50")
    priced = _uso(client, ANA, machine_monthly_usd="100")
    assert not [key for key in priced.json() if key.startswith(("estimated_", "machine_"))]
    assert NOTICE not in priced.text
