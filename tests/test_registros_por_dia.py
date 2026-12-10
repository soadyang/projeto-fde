"""R3b, S4: os eventos por dia em GET /api/registros (critérios 33, 34 e 37, porta 7).

O relógio da suíte está parado em 30/11/2026 (`tests/conftest.py`).
"""

from collections import Counter
from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from switch.api import create_app
from tests.sessao import como

ADMIN = "admin@empresa.ficticia"
ANA = "ana@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"
CARLA = "carla@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
TIPOS = ["turn", "blocked_by_limit", "access_denied", "attachment_rejected"]
TIPOS_ADMIN = [*TIPOS, "person_swap"]


class _Gateway:
    def complete(self, model_id, messages):
        return "resposta", 1, 1


@pytest.fixture
def ctx(tmp_path, monkeypatch):
    monkeypatch.delenv("SWITCH_USD_BRL", raising=False)
    app = create_app(db_path=tmp_path / "switch.db", gateway=_Gateway(), api_key="k")
    client, store = TestClient(app), app.state.store
    _evento(store, ANA, datetime(2026, 11, 3, 9), "turn", model="strong-gemini", route="forte")
    _evento(store, ANA, datetime(2026, 11, 3, 15), "turn", model="cheap-gemini", route="simples")
    _evento(store, ANA, datetime(2026, 11, 4, 9), "blocked_by_limit", route="forte")
    _evento(store, BRUNO, datetime(2026, 11, 4, 10), "attachment_rejected")
    _evento(store, CARLA, datetime(2026, 11, 20, 11), "turn", model="local-qwen", route="numero")
    _evento(store, CARLA, datetime(2026, 11, 21, 11), "access_denied")
    _evento(store, BRUNO, datetime(2026, 10, 30, 11), "turn", model="strong-gemini", route="forte")
    return client, store


def _evento(store, email, when, kind, *, model="", route=None):
    user = store.user_by_email(email)
    store.add_event(
        user_id=user["id"],
        sector_id=store.sector_by_slug(user["sector_slug"])["id"],
        event_type=kind,
        route=route,
        route_reason="pedido longo" if kind == "turn" else "",
        model_id=model or None,
        prompt_tokens=10 if kind == "turn" else 0,
        completion_tokens=5 if kind == "turn" else 0,
        cost_usd=0.01 if kind == "turn" else 0,
        at=when,
    )


def _registros(client, email=ADMIN, **params):
    response = como(client, email).get("/api/registros", params=params)
    assert response.status_code == 200, response.text
    return response.json()


def _somas(body):
    somas = Counter()
    for item in body["por_dia"]:
        somas[item["tipo"]] += item["total"]
    return somas


def _linhas(body):
    return Counter(e["event_type"] for e in body["events"])


# ---------------------------------------------------------------- critério 33


def test_one_item_per_day_of_the_month_and_per_type(ctx):
    client, _ = ctx
    # O administrador enxerga também a troca de pessoa (critério 34); quem não é administrador, os quatro tipos.
    body = _registros(client, month="2026-11")
    assert len(body["por_dia"]) == 30 * len(TIPOS_ADMIN)
    assert body["por_dia"][0] == {"dia": "2026-11-01", "rotulo": "01/11", "tipo": "turn", "tipo_nome": "turno", "total": 0}
    assert {i["tipo"] for i in body["por_dia"]} == set(TIPOS_ADMIN)
    assert len(_registros(client, ANA, month="2026-11")["por_dia"]) == 30 * len(TIPOS)


def test_the_day_is_the_day_the_event_happened(ctx):
    client, _ = ctx
    body = _registros(client, month="2026-11")
    dia3 = {i["tipo"]: i["total"] for i in body["por_dia"] if i["dia"] == "2026-11-03"}
    assert dia3["turn"] == 2
    dia4 = {i["tipo"]: i["total"] for i in body["por_dia"] if i["dia"] == "2026-11-04"}
    assert dia4["blocked_by_limit"] == 1 and dia4["attachment_rejected"] == 1


@pytest.mark.parametrize(
    "params",
    [
        {},
        {"pessoa": "ana"},
        {"event_type": "turn"},
        {"modelo": "strong-gemini"},
        {"route": "forte"},
        {"pessoa": "carla", "event_type": "access_denied"},
    ],
)
def test_sum_per_type_equals_the_rows_of_that_type_in_the_same_response(ctx, params):
    client, _ = ctx
    body = _registros(client, month="2026-11", **params)
    somas = _somas(body)
    linhas = _linhas(body)
    for tipo in TIPOS:
        assert somas[tipo] == linhas[tipo], (params, tipo)


def test_person_filter_keeps_only_her_events(ctx):
    client, _ = ctx
    body = _registros(client, month="2026-11", pessoa="ana")
    assert _somas(body) == Counter({"turn": 2, "blocked_by_limit": 1})


def test_type_filter_puts_the_other_types_at_zero(ctx):
    client, _ = ctx
    body = _registros(client, month="2026-11", event_type="turn")
    somas = _somas(body)
    assert somas["turn"] == 3
    assert somas["blocked_by_limit"] == somas["access_denied"] == somas["attachment_rejected"] == 0


def test_model_filter_keeps_only_that_models_turns(ctx):
    client, _ = ctx
    body = _registros(client, month="2026-11", modelo="strong-gemini")
    assert _somas(body)["turn"] == 1
    assert sum(_somas(body).values()) == 1


def test_month_without_events_has_every_day_at_zero(ctx):
    client, _ = ctx
    body = _registros(client, month="2026-09")
    assert len(body["por_dia"]) == 30 * len(TIPOS_ADMIN)
    assert all(i["total"] == 0 for i in body["por_dia"])


def test_other_months_do_not_leak(ctx):
    client, _ = ctx
    body = _registros(client, month="2026-10")
    assert _somas(body)["turn"] == 1
    assert {i["dia"][:7] for i in body["por_dia"]} == {"2026-10"}


# ---------------------------------------------------------------- critério 34


def test_collaborator_sees_only_her_own_events(ctx):
    client, _ = ctx
    body = _registros(client, ANA, month="2026-11")
    assert _somas(body) == Counter({"turn": 2, "blocked_by_limit": 1})


def test_manager_sees_only_his_sector(ctx, request):
    client, store = ctx
    setor = store.user_by_email(HELENA)["sector_slug"]
    esperado = Counter()
    for email, kind in [(ANA, "turn"), (ANA, "turn"), (ANA, "blocked_by_limit"), (BRUNO, "attachment_rejected"), (CARLA, "turn"), (CARLA, "access_denied")]:
        if store.user_by_email(email)["sector_slug"] == setor:
            esperado[kind] += 1
    body = _registros(client, HELENA, month="2026-11")
    assert +_somas(body) == +esperado


def test_the_person_swap_comes_only_for_the_admin(ctx):
    # Critério 34, depois do rebase sobre a R3a: a troca é um quinto tipo, só para o administrador.
    client, store = ctx
    admin, ana = store.user_by_email(ADMIN), store.user_by_email(ANA)
    store.record_swap(admin["id"], ana["id"])
    store.record_swap(admin["id"], admin["id"])
    body = _registros(client, ADMIN, month="2026-11")
    assert {i["tipo"] for i in body["por_dia"]} == {*TIPOS, "person_swap"}
    trocas = [i for i in body["por_dia"] if i["tipo"] == "person_swap" and i["total"]]
    assert [(i["dia"], i["tipo_nome"], i["total"]) for i in trocas] == [("2026-11-30", "troca de pessoa", 2)]
    assert _somas(body)["person_swap"] == _linhas(body)["person_swap"] == 2
    for email in (HELENA, ANA):
        assert {i["tipo"] for i in _registros(client, email, month="2026-11")["por_dia"]} == set(TIPOS)


def test_the_swap_filter_leaves_only_swaps_in_the_chart(ctx):
    client, store = ctx
    admin, ana = store.user_by_email(ADMIN), store.user_by_email(ANA)
    store.record_swap(admin["id"], ana["id"])
    body = _registros(client, ADMIN, month="2026-11", event_type="person_swap")
    assert +_somas(body) == Counter({"person_swap": 1})


# ---------------------------------------------------------------- critério 37


def test_items_carry_no_conversation_text(ctx):
    client, _ = ctx
    body = _registros(client, month="2026-11")
    assert all(set(i) == {"dia", "rotulo", "tipo", "tipo_nome", "total"} for i in body["por_dia"])
