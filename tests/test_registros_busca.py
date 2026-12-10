"""S11 da versão da banca: o registro com busca por pessoa, filtro de modelo e mês (critérios 63, 64 e 66)."""

from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from switch.api import create_app
from switch.meses import mes_label, mes_titulo, meses_recentes
from switch.router import CHEAP_MODEL, LOCAL_MODEL, STRONG_MODEL
from switch.usage import MODELOS, parse_month
from tests.sessao import como

ADMIN = "admin@empresa.ficticia"
ANA = "ana@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"
CARLA = "carla@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
TZ = timezone(timedelta(hours=-3))


class _Gateway:
    def complete(self, model_id, messages):
        return "texto da resposta", 4, 6


@pytest.fixture
def world(tmp_path):
    app = create_app(db_path=tmp_path / "switch.db", gateway=_Gateway(), api_key="test-key")
    client, store = TestClient(app), app.state.store

    def event(email, kind, model=None, hour=10):
        user = store.user_by_email(email)
        sector = store.sector_by_slug(user["sector_slug"])
        turn = kind == "turn"
        store.add_event(
            user_id=user["id"],
            sector_id=sector["id"],
            event_type=kind,
            route={LOCAL_MODEL: "numero", CHEAP_MODEL: "simples", STRONG_MODEL: "forte"}.get(model) if turn else None,
            route_reason="pedido curto e direto" if turn else "",
            model_id=model if turn else None,
            prompt_tokens=10 if turn else 0,
            completion_tokens=5 if turn else 0,
            cost_usd=0,
            at=datetime(2026, 11, 18, hour, tzinfo=TZ),
        )

    # Novembro: dois turnos e um bloqueio da Ana, um turno do Bruno, um turno da Carla (Jurídico).
    event(ANA, "turn", CHEAP_MODEL, 9)
    event(ANA, "turn", STRONG_MODEL, 10)
    event(ANA, "blocked_by_limit", hour=11)
    event(BRUNO, "turn", LOCAL_MODEL, 12)
    event(CARLA, "turn", STRONG_MODEL, 13)
    return client


def _get(client, email, status=200, **params):
    response = como(client, email).get("/api/registros", params={"month": "2026-11", **params})
    assert response.status_code == status, response.text
    return response.json()


def _emails(body):
    return sorted({event["email"] for event in body["events"]})


# ------------------------------------------------------------------ critério 63


def test_search_by_person_keeps_who_has_the_text_ignoring_case(world):
    body = _get(world, ADMIN, pessoa="ANA")
    assert _emails(body) == [ANA]
    assert len(body["events"]) == 3
    assert _emails(_get(world, ADMIN, pessoa="dias")) == [BRUNO]
    assert _emails(_get(world, ADMIN, pessoa="bruno@")) == [BRUNO]


def test_the_counts_count_the_same_cut_as_the_list(world):
    body = _get(world, ADMIN, pessoa="ana")
    assert body["summary"] == {"total": 3, "turn": 2, "blocked_by_limit": 1, "access_denied": 0, "attachment_rejected": 0, "person_swap": 0}
    assert _get(world, ADMIN)["summary"]["total"] == 5


def test_search_stays_inside_the_scope_of_who_asks(world):
    assert _get(world, HELENA, pessoa="carla")["events"] == []
    assert _get(world, ANA, pessoa="bruno")["events"] == []
    assert _emails(_get(world, ANA, pessoa="ana")) == [ANA]


def test_a_search_with_no_match_is_not_the_empty_month(world):
    body = _get(world, ADMIN, pessoa="ninguém")
    assert body["events"] == [] and body["summary"]["total"] == 0
    assert body["empty"] is False
    assert body["pessoa"] == "ninguém"


# ------------------------------------------------------------------ critério 64


def test_the_model_filter_keeps_only_that_alias(world):
    body = _get(world, ADMIN, modelo=STRONG_MODEL)
    assert {event["model_id"] for event in body["events"]} == {STRONG_MODEL}
    assert len(body["events"]) == 2
    assert body["modelo"] == STRONG_MODEL
    assert body["summary"]["total"] == 5


def test_model_and_person_combine(world):
    body = _get(world, ADMIN, modelo=STRONG_MODEL, pessoa="ana")
    assert [(event["email"], event["model_id"]) for event in body["events"]] == [(ANA, STRONG_MODEL)]


@pytest.mark.parametrize("modelo", ["gpt", "STRONG-GEMINI", "strong", "local-qwen "])
def test_an_unknown_model_is_422(world, modelo):
    assert _get(world, ADMIN, status=422, modelo=modelo) == {"detail": "Modelo desconhecido."}


def test_the_aliases_are_the_routers():
    assert MODELOS == (LOCAL_MODEL, CHEAP_MODEL, STRONG_MODEL)


# ------------------------------------------------------------------ critério 66


def test_month_label_and_title():
    assert mes_label("2026-12") == "Dezembro de 2026"
    assert mes_label("2026-03") == "Março de 2026"
    assert mes_titulo("2026-12", "2026-12") == "Dezembro de 2026, mês corrente"
    assert mes_titulo("2026-11", "2026-12") == "Novembro de 2026"


def test_recent_months_go_back_twelve_across_the_year():
    meses = meses_recentes("2026-02")
    assert len(meses) == 12
    assert meses[0] == {"valor": "2026-02", "label": "Fevereiro de 2026"}
    assert [m["valor"] for m in meses[:3]] == ["2026-02", "2026-01", "2025-12"]
    assert meses[-1]["valor"] == "2025-03"


def test_registros_and_uso_bring_the_months_and_the_title_of_the_asked_month(world):
    atual = parse_month(None)
    for path in ("/api/registros", "/api/uso"):
        corrente = como(world, ADMIN).get(path).json()
        assert corrente["mes_titulo"] == mes_titulo(atual, atual)
        assert corrente["meses"] == meses_recentes(atual)
        novembro = como(world, ADMIN).get(path, params={"month": "2026-11"}).json()
        assert novembro["mes_titulo"] == ("Novembro de 2026" if atual != "2026-11" else "Novembro de 2026, mês corrente")


def test_a_month_without_events_is_the_empty_of_today(world):
    body = _get(world, ADMIN, month="2026-10")
    assert body["empty"] is True and body["events"] == []
