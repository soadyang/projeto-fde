from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

import switch.store
from switch.api import create_app
from switch.limits import AT_LIMIT_COLAB, NO_CAP

ADMIN = "admin@empresa.ficticia"
ANA = "ana@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
IGOR = "gestor.juridico@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"
TZ = timezone(timedelta(hours=-3))


class Tokens:
    def __init__(self, prompt=1, completion=0):
        self.prompt = prompt
        self.completion = completion
        self.calls = []

    def complete(self, model_id, messages):
        self.calls.append(model_id)
        return "texto da resposta", self.prompt, self.completion


def _client(tmp_path, gateway=None):
    app = create_app(db_path=tmp_path / "switch.db", gateway=gateway or Tokens(), api_key="test-key")
    return TestClient(app), app.state.store


def _cap(client, tokens=10000):
    assert client.put(
        "/api/setores/financeiro/teto",
        params={"user_email": ADMIN},
        json={"monthly_cap_tokens": tokens},
    ).status_code == 200


def _limit(client, email, tokens, actor=HELENA):
    return client.put(
        f"/api/pessoas/{email}/limite",
        params={"user_email": actor},
        json={"monthly_limit_tokens": tokens},
    )


def _bonus(client, email, tokens, month, actor=HELENA):
    return client.post(
        f"/api/pessoas/{email}/bonus",
        params={"user_email": actor},
        json={"tokens": tokens, "month": month},
    )


def _seed(store, email, tokens, when):
    user = store.user_by_email(email)
    sector = store.sector_by_slug("financeiro")
    store.add_event(
        user_id=user["id"],
        sector_id=sector["id"],
        event_type="turn",
        route="forte",
        route_reason="nenhum dos dois",
        model_id="strong-gemini",
        prompt_tokens=tokens,
        completion_tokens=0,
        at=when,
    )


def test_person_bonus_comes_from_the_reserve_and_reopens_the_route(tmp_path):
    now = switch.store.datetime.now().astimezone()
    month = now.strftime("%Y-%m")
    gateway = Tokens()
    client, store = _client(tmp_path, gateway)
    _cap(client)
    assert _limit(client, ANA, 1000).status_code == 200
    assert _limit(client, HELENA, 8000).status_code == 200
    _seed(store, ANA, 1050, now)
    blocked = client.post(
        "/v1/chat/completions",
        headers={"Authorization": "Bearer test-key", "X-OpenWebUI-User-Email": ANA},
        json={"model": "setor-financeiro", "messages": [{"role": "user", "content": "Revise este contrato"}]},
    )
    assert blocked.status_code == 429
    assert blocked.json()["detail"] == AT_LIMIT_COLAB
    granted = _bonus(client, ANA, 500, month)
    assert granted.status_code == 200
    body = granted.json()
    assert body["effective_limit_tokens"] == 1500
    assert body["sector"]["reserve_tokens"] == 500
    page = client.get("/uso", params={"user_email": HELENA, "month": month}).text
    assert "reserva 500" in page
    assert "1050 / 1500 (70%)" in page
    opened = client.post(
        "/v1/chat/completions",
        headers={"Authorization": "Bearer test-key", "X-OpenWebUI-User-Email": ANA},
        json={"model": "setor-financeiro", "messages": [{"role": "user", "content": "Revise este contrato de novo"}]},
    )
    assert opened.status_code == 200
    assert gateway.calls == ["strong-gemini"]


def test_bonus_is_refused_without_reserve_or_a_base_limit(tmp_path):
    client, store = _client(tmp_path)
    month = "2026-11"
    bare = _bonus(client, ANA, 100, month)
    assert bare.status_code == 422
    assert NO_CAP in bare.json()["detail"]
    _cap(client)
    missing = _bonus(client, ANA, 100, month)
    assert missing.status_code == 422
    assert "limite" in missing.json()["detail"]
    assert _limit(client, ANA, 10000).status_code == 200
    zero = _bonus(client, ANA, 100, month)
    assert zero.status_code == 422
    assert "0" in zero.json()["detail"]
    assert _limit(client, ANA, 9800).status_code == 200
    over = _bonus(client, ANA, 201, month)
    assert over.status_code == 422
    assert "200" in over.json()["detail"]
    assert store.user_by_email(ANA)["monthly_limit_tokens"] == 9800
    con_count = client.get("/api/uso", params={"user_email": HELENA, "month": month}).json()
    assert con_count["sectors"][0]["reserve_tokens"] == 200
    for actor in (ADMIN, BRUNO, IGOR):
        denied = _bonus(client, ANA, 100, month, actor=actor)
        assert denied.status_code == 403
    nonsense = client.post(
        f"/api/pessoas/{ANA}/bonus",
        params={"user_email": HELENA},
        json={"tokens": 0, "month": month},
    )
    assert nonsense.status_code == 422


def test_admin_raises_the_month_cap_and_bonuses_expire(tmp_path):
    client, _store = _client(tmp_path)
    no_cap = client.post(
        "/api/setores/financeiro/bonus",
        params={"user_email": ADMIN},
        json={"tokens": 2000, "month": "2026-11"},
    )
    assert no_cap.status_code == 422
    _cap(client)
    assert _limit(client, ANA, 1000).status_code == 200
    assert _limit(client, HELENA, 9000).status_code == 200
    denied = client.post(
        "/api/setores/financeiro/bonus",
        params={"user_email": HELENA},
        json={"tokens": 2000, "month": "2026-11"},
    )
    assert denied.status_code == 403
    raised = client.post(
        "/api/setores/financeiro/bonus",
        params={"user_email": ADMIN},
        json={"tokens": 2000, "month": "2026-11"},
    )
    assert raised.status_code == 200
    assert raised.json()["effective_cap_tokens"] == 12000
    assert raised.json()["reserve_tokens"] == 2000
    admin_page = client.get("/uso", params={"user_email": ADMIN, "month": "2026-11"}).text
    assert "Teto 12000 · distribuído 10000 · reserva 2000" in admin_page
    granted = _bonus(client, ANA, 500, "2026-11")
    assert granted.status_code == 200
    assert granted.json()["effective_limit_tokens"] == 1500
    november = client.get("/api/uso", params={"user_email": HELENA, "month": "2026-11"}).json()
    assert november["sectors"][0]["effective_cap_tokens"] == 12000
    ana = next(person for person in november["sectors"][0]["people"] if person["email"] == ANA)
    assert ana["effective_limit_tokens"] == 1500
    december = client.get("/api/uso", params={"user_email": ANA, "month": "2026-12"}).json()
    assert december["person"]["spent_strong_tokens"] == 0
    assert december["person"]["effective_limit_tokens"] == 1000
    gestor = client.get("/api/uso", params={"user_email": HELENA, "month": "2026-12"}).json()
    assert gestor["sectors"][0]["effective_cap_tokens"] == 10000
    assert gestor["sectors"][0]["monthly_cap_tokens"] == 10000
