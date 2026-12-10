"""Registro em tela própria, S1: `summary` e `empty` em GET /api/registros (critérios 1 a 6)."""

import sqlite3
from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from switch.api import create_app
from tests.sessao import como

ADMIN = "admin@empresa.ficticia"
ANA = "ana@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
IGOR = "gestor.juridico@empresa.ficticia"
LUCIA = "gestor.rh@empresa.ficticia"
TZ = timezone(timedelta(hours=-3))
ZERO = {"total": 0, "turn": 0, "blocked_by_limit": 0, "access_denied": 0, "attachment_rejected": 0}


class _Gateway:
    def complete(self, model_id, messages):
        return "texto da resposta", 4, 6


def _client(tmp_path):
    app = create_app(db_path=tmp_path / "switch.db", gateway=_Gateway(), api_key="test-key")
    return TestClient(app), app.state.store


def _event(store, email, kind, route=None, *, day=18, month=11, hour=10):
    user = store.user_by_email(email)
    sector = store.sector_by_slug(user["sector_slug"])
    turn = kind == "turn"
    store.add_event(
        user_id=user["id"],
        sector_id=sector["id"],
        event_type=kind,
        route=route,
        route_reason="pedido curto e direto" if turn else "",
        model_id="local-qwen" if turn else None,
        prompt_tokens=10 if turn else 0,
        completion_tokens=5 if turn else 0,
        cost_usd=0.006 if route == "forte" and turn else 0,
        at=datetime(2026, month, day, hour, tzinfo=TZ),
    )


def _november(store):
    """Dois turnos e um bloqueio da Ana, um anexo recusado do Bruno, uma entrada recusada do Igor."""
    _event(store, ANA, "turn", "simples", hour=9)
    _event(store, ANA, "turn", "forte", hour=10)
    _event(store, ANA, "blocked_by_limit", "forte", hour=11)
    _event(store, BRUNO, "attachment_rejected", hour=12)
    _event(store, IGOR, "access_denied", hour=13)


def _get(client, email, **params):
    response = como(client, email).get("/api/registros", params={"month": "2026-11", **params})
    assert response.status_code == 200, response.text
    return response.json()


def test_summary_counts_each_kind_in_the_viewer_scope(tmp_path):
    client, store = _client(tmp_path)
    _november(store)
    assert _get(client, ADMIN)["summary"] == {
        "total": 5,
        "turn": 2,
        "blocked_by_limit": 1,
        "access_denied": 1,
        "attachment_rejected": 1,
        "person_swap": 0,
    }
    helena = _get(client, HELENA)["summary"]
    assert helena["total"] == 4
    assert helena["access_denied"] == 0
    assert helena["attachment_rejected"] == 1
    ana = _get(client, ANA)["summary"]
    assert ana == {"total": 3, "turn": 2, "blocked_by_limit": 1, "access_denied": 0, "attachment_rejected": 0}
    assert _get(client, IGOR)["summary"] == {**ZERO, "total": 1, "access_denied": 1}


def test_a_turn_from_another_month_is_not_counted(tmp_path):
    client, store = _client(tmp_path)
    _november(store)
    _event(store, ANA, "turn", "numero", day=20, month=10)
    november = _get(client, ANA)["summary"]
    assert november["turn"] == 2
    assert november["total"] == 3
    october = _get(client, ANA, month="2026-10")["summary"]
    assert october == {**ZERO, "total": 1, "turn": 1}


def test_a_kind_without_events_comes_as_zero(tmp_path):
    client, store = _client(tmp_path)
    _event(store, ANA, "turn", "simples")
    summary = _get(client, ANA)["summary"]
    assert list(summary) == ["total", "turn", "blocked_by_limit", "access_denied", "attachment_rejected"]
    assert summary == {**ZERO, "total": 1, "turn": 1}


def test_filters_change_events_but_not_the_summary(tmp_path):
    client, store = _client(tmp_path)
    _november(store)
    whole = _get(client, ADMIN)
    turns = _get(client, ADMIN, event_type="turn")
    assert len(turns["events"]) == 2
    assert {event["event_type"] for event in turns["events"]} == {"turn"}
    assert turns["summary"] == whole["summary"]
    assert turns["summary"]["total"] == 5
    numero = _get(client, ADMIN, route="numero")
    assert numero["events"] == []
    assert numero["summary"] == whole["summary"]
    both = _get(client, ADMIN, event_type="blocked_by_limit", route="forte")
    assert len(both["events"]) == 1
    assert both["summary"] == whole["summary"]
    helena = _get(client, HELENA)
    assert _get(client, HELENA, event_type="access_denied")["summary"] == helena["summary"]


def test_empty_is_true_only_without_events_in_scope(tmp_path):
    client, store = _client(tmp_path)
    _november(store)
    lucia = _get(client, LUCIA)
    assert lucia["empty"] is True
    assert lucia["summary"] == ZERO
    assert lucia["events"] == []
    numero = _get(client, ADMIN, route="numero")
    assert numero["events"] == []
    assert numero["empty"] is False
    assert _get(client, ADMIN)["empty"] is False
    assert _get(client, IGOR, event_type="turn")["empty"] is False


def test_empty_month_for_everyone(tmp_path):
    client, _ = _client(tmp_path)
    for email in (ADMIN, HELENA, ANA):
        body = _get(client, email)
        assert body["empty"] is True
        assert body["summary"] == ({**ZERO, "person_swap": 0} if email == ADMIN else ZERO)


def test_the_fields_of_today_stay(tmp_path):
    client, store = _client(tmp_path)
    _november(store)
    body = _get(client, ADMIN)
    # `pessoa`, `modelo`, `meses` e `mes_titulo` entram com os critérios 63, 64 e 66 do plano `versao-banca`;
    # `por_dia`, com o critério 33 do plano `versao-banca-r3b`.
    assert set(body) == {"viewer", "month", "event_type", "route", "pessoa", "modelo", "events", "summary", "empty", "cotacao", "meses", "mes_titulo", "por_dia"}
    assert body["month"] == "2026-11"
    assert body["event_type"] is None and body["route"] is None
    created = [event["created_at"] for event in body["events"]]
    assert created == sorted(created, reverse=True)


def _count(path):
    con = sqlite3.connect(path)
    try:
        return con.execute("SELECT COUNT(*) FROM usage_events").fetchone()[0]
    finally:
        con.close()


def test_reading_writes_nothing(tmp_path):
    client, store = _client(tmp_path)
    _november(store)
    before = _count(tmp_path / "switch.db")
    for email in (ADMIN, HELENA, ANA, IGOR, LUCIA):
        _get(client, email)
        _get(client, email, event_type="turn", route="forte")
    client.cookies.clear()
    assert client.get("/api/registros").status_code == 401
    assert como(client, ADMIN).get("/api/registros", params={"route": "x"}).status_code == 422
    assert _count(tmp_path / "switch.db") == before


def _uso(client, email):
    response = como(client, email).get("/api/uso", params={"month": "2026-11"})
    assert response.status_code == 200, response.text
    return response.json()


def test_summary_turn_matches_usage_turns_for_the_three_profiles(tmp_path):
    client, store = _client(tmp_path)
    for hour, route in enumerate(("numero", "simples", "forte"), start=9):
        _event(store, ANA, "turn", route, hour=hour)
    _event(store, ANA, "blocked_by_limit", "forte", hour=14)
    _event(store, BRUNO, "attachment_rejected", hour=15)
    _event(store, IGOR, "access_denied", hour=16)
    admin = sum(_uso(client, ADMIN)["company"]["turns"].values())
    helena = sum(_uso(client, HELENA)["sectors"][0]["turns"].values())
    ana = sum(_uso(client, ANA)["person"]["turns"].values())
    assert admin == helena == ana == 3
    assert _get(client, ADMIN)["summary"]["turn"] == admin
    assert _get(client, HELENA)["summary"]["turn"] == helena
    assert _get(client, ANA)["summary"]["turn"] == ana
    _event(store, IGOR, "turn", "simples", hour=17)
    assert _get(client, ADMIN)["summary"]["turn"] == sum(_uso(client, ADMIN)["company"]["turns"].values()) == 4
    assert _get(client, HELENA)["summary"]["turn"] == 3
