"""S1 dos bônus: o gestor dá bônus a uma pessoa do setor (critérios 1 a 7)."""

import json
import sqlite3
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

import switch.store
import switch.usage
from switch.api import create_app
from switch.limits import AT_LIMIT_COLAB, NO_CAP
from tests.sessao import como

ADMIN = "admin@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
ANA = "ana@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"
IGOR = "gestor.juridico@empresa.ficticia"
TZ = timezone(timedelta(hours=-3))
FORTE = "Revise este contrato e aponte os riscos"


class Gateway:
    def __init__(self):
        self.calls = []

    def complete(self, model_id, messages):
        self.calls.append(model_id)
        return "texto da resposta", 4, 6


@pytest.fixture
def world(tmp_path):
    gateway = Gateway()
    db_path = tmp_path / "switch.db"
    client = TestClient(create_app(db_path=db_path, gateway=gateway, api_key="k"))
    return client, gateway, db_path


def _cap(client, tokens=10000):
    assert como(client, ADMIN).put(
        "/api/setores/financeiro/teto", json={"monthly_cap_tokens": tokens}
    ).status_code == 200


def _limit(client, email, tokens):
    return como(client, HELENA).put(f"/api/pessoas/{email}/limite", json={"monthly_limit_tokens": tokens})


def _bonus(client, email, tokens, month=None, actor=HELENA):
    body = {"tokens": tokens}
    if month is not None:
        body["month"] = month
    return como(client, actor).post(f"/api/pessoas/{email}/bonus", json=body)


def _spend(client, email, tokens):
    store = client.app.state.store
    person = store.user_by_email(email)
    store.add_event(
        user_id=person["id"],
        sector_id=person["sector_id"],
        event_type="turn",
        route="forte",
        route_reason="nenhum dos dois",
        model_id="strong-gemini",
        prompt_tokens=tokens,
        completion_tokens=0,
        cost_usd=0.01,
        at=datetime(2026, 11, 20, 12, tzinfo=TZ),
    )


def _person(client, email, month, actor=HELENA):
    body = como(client, actor).get("/api/uso", params={"month": month}).json()
    for sector in body["sectors"]:
        for person in sector["people"]:
            if person["email"] == email:
                return person
    raise AssertionError(email)


def _events(db_path, event_type=None):
    with sqlite3.connect(db_path) as con:
        if event_type is None:
            return con.execute("SELECT COUNT(*) FROM usage_events").fetchone()[0]
        return con.execute(
            "SELECT COUNT(*) FROM usage_events WHERE event_type = ?", (event_type,)
        ).fetchone()[0]


def _ask(client, email):
    como(client, email)
    conv = client.post("/api/conversas").json()["id"]
    return client.post(f"/api/conversas/{conv}/turnos", json={"mensagem": FORTE})


def _setup(client, spent=None):
    _cap(client)
    assert _limit(client, HELENA, 8000).status_code == 200
    assert _limit(client, ANA, 1000).status_code == 200
    if spent:
        _spend(client, ANA, spent)


# ------------------------------------------------------------------ critério 1
@pytest.mark.parametrize("actor", [HELENA, ADMIN])
def test_usage_brings_the_person_bonus_of_the_requested_month(world, actor):
    client, _, _ = world
    _setup(client)
    assert _bonus(client, ANA, 500, "2026-11").status_code == 200
    november = _person(client, ANA, "2026-11", actor)
    assert (november["bonus_tokens"], november["monthly_limit_tokens"], november["effective_limit_tokens"]) == (
        500,
        1000,
        1500,
    )
    december = _person(client, ANA, "2026-12", actor)
    assert (december["bonus_tokens"], december["monthly_limit_tokens"], december["effective_limit_tokens"]) == (
        0,
        1000,
        1000,
    )


def test_usage_sums_two_bonuses_and_gives_zero_to_who_has_none(world):
    client, _, _ = world
    _setup(client)
    assert _bonus(client, ANA, 300, "2026-11").status_code == 200
    assert _bonus(client, ANA, 200, "2026-11").status_code == 200
    assert _person(client, ANA, "2026-11")["bonus_tokens"] == 500
    bruno = _person(client, BRUNO, "2026-11")
    assert bruno["bonus_tokens"] == 0
    assert bruno["monthly_limit_tokens"] is None
    assert bruno["effective_limit_tokens"] is None
    assert _person(client, HELENA, "2026-11")["bonus_tokens"] == 0


def test_colaborador_person_does_not_carry_the_bonus(world):
    client, _, _ = world
    _setup(client)
    assert _bonus(client, ANA, 500, "2026-11").status_code == 200
    person = como(client, ANA).get("/api/uso", params={"month": "2026-11"}).json()["person"]
    assert "bonus_tokens" not in person
    assert person["effective_limit_tokens"] == 1500


# ------------------------------------------------------------------ critério 2
def test_bonus_without_month_goes_to_the_current_month(world):
    client, _, _ = world
    _setup(client)
    granted = _bonus(client, ANA, 500)
    assert granted.status_code == 200, granted.text
    assert granted.json()["month"] == "2026-11"
    assert _person(client, ANA, "2026-11")["bonus_tokens"] == 500


# ------------------------------------------------------------------ critério 3
def test_bonus_reopens_the_strong_route_in_the_new_chat(world):
    client, gateway, db_path = world
    _setup(client, spent=1050)
    blocked = _ask(client, ANA)
    assert blocked.status_code == 429
    assert blocked.json()["detail"] == AT_LIMIT_COLAB
    assert _events(db_path, "blocked_by_limit") == 1
    assert _bonus(client, ANA, 500).status_code == 200
    conta = como(client, ANA).get("/api/conta").json()
    assert conta["limite"] == 1500
    assert conta["percentual"] == 70
    assert conta["estado"] == "normal"
    assert conta["mensagem"] is None
    opened = _ask(client, ANA)
    assert opened.status_code == 200, opened.text
    lines = [json.loads(line) for line in opened.text.splitlines() if line.strip()]
    assert [line["tipo"] for line in lines] == ["rota", "resposta"]
    assert lines[0]["rota"] == "forte"
    assert gateway.calls == ["strong-gemini"]
    assert _events(db_path, "blocked_by_limit") == 1


@pytest.mark.parametrize(
    "bonus, limite, percentual, estado, status",
    [(50, 1050, 100, "bloqueio", 429), (100, 1100, 95, "aviso", 200)],
)
def test_bonus_smaller_than_the_gap_keeps_the_state_the_chat_follows(world, bonus, limite, percentual, estado, status):
    client, gateway, _ = world
    _setup(client, spent=1050)
    assert _bonus(client, ANA, bonus).status_code == 200
    conta = como(client, ANA).get("/api/conta").json()
    assert (conta["limite"], conta["percentual"], conta["estado"]) == (limite, percentual, estado)
    assert (conta["mensagem"] is None) == (status == 200)
    assert _ask(client, ANA).status_code == status
    assert gateway.calls == (["strong-gemini"] if status == 200 else [])


# ------------------------------------------------------------------ critério 4
def test_bonus_route_keeps_its_phrases_and_codes(world):
    client, _, _ = world
    assert _bonus(client, ANA, 100).json()["detail"] == NO_CAP
    _cap(client)
    missing = _bonus(client, ANA, 100)
    assert (missing.status_code, missing.json()["detail"]) == (422, "Esta pessoa ainda não tem limite definido.")
    assert _limit(client, HELENA, 8000).status_code == 200
    assert _limit(client, ANA, 1800).status_code == 200
    over = _bonus(client, ANA, 201)
    assert (over.status_code, over.json()["detail"]) == (422, "A reserva do setor é 200.")
    zero = _bonus(client, ANA, 0)
    assert (zero.status_code, zero.json()["detail"]) == (422, "Informe um bônus maior que zero.")
    for actor in (ADMIN, BRUNO, IGOR):
        denied = _bonus(client, ANA, 100, actor=actor)
        assert (denied.status_code, denied.json()["detail"]) == (403, "Só o gestor do setor dá o bônus.")


# ------------------------------------------------------------------ critério 5
def test_bonus_given_or_refused_writes_nothing_in_the_register(world):
    client, _, db_path = world
    _setup(client, spent=1050)
    before = _events(db_path)
    assert _bonus(client, ANA, 500).status_code == 200
    assert _bonus(client, ANA, 999999).status_code == 422
    assert _bonus(client, ANA, -1).status_code == 422
    assert _bonus(client, ANA, 100, actor=BRUNO).status_code == 403
    assert _events(db_path) == before


# ------------------------------------------------------------------ critério 6
class _December(datetime):
    @classmethod
    def now(cls, tz=None):
        moment = datetime(2026, 12, 2, 9, tzinfo=TZ)
        return cls.fromisoformat((moment if tz is None else moment.astimezone(tz)).isoformat())


def test_turn_of_the_month_ends_the_bonus_and_keeps_the_past_month(world, monkeypatch):
    client, _, _ = world
    _setup(client, spent=900)
    assert _bonus(client, ANA, 500).status_code == 200
    assert como(client, ANA).get("/api/conta").json()["limite"] == 1500
    monkeypatch.setattr(switch.store, "datetime", _December)
    monkeypatch.setattr(switch.usage, "datetime", _December)
    conta = como(client, ANA).get("/api/conta").json()
    assert (conta["limite"], conta["gasto"]) == (1000, 0)
    december = como(client, HELENA).get("/api/uso").json()
    assert december["month"] == "2026-12"
    ana = next(p for s in december["sectors"] for p in s["people"] if p["email"] == ANA)
    assert (ana["bonus_tokens"], ana["effective_limit_tokens"]) == (0, 1000)
    november = _person(client, ANA, "2026-11")
    assert (november["bonus_tokens"], november["effective_limit_tokens"]) == (500, 1500)


# ------------------------------------------------------------------ critério 7
def test_a_new_limit_counts_the_month_bonuses_against_the_cap(world):
    client, _, db_path = world
    _setup(client)
    assert _bonus(client, ANA, 500).status_code == 200
    over = _limit(client, BRUNO, 501)
    assert over.status_code == 422
    assert over.json()["detail"] == "A soma dos limites ficaria em 10001 e o teto do setor é 10000."
    assert client.app.state.store.user_by_email(BRUNO)["monthly_limit_tokens"] is None
    fits = _limit(client, BRUNO, 500)
    assert fits.status_code == 200
    assert fits.json()["sector"]["reserve_tokens"] == 0
