from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from switch.api import create_app

ADMIN = "admin@empresa.ficticia"
ANA = "ana@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
IGOR = "gestor.juridico@empresa.ficticia"
TZ = timezone(timedelta(hours=-3))
SAME = datetime(2026, 11, 18, 12, tzinfo=TZ)


class _Gateway:
    def complete(self, model_id, messages):
        return "texto da resposta", 4, 6


def _client(tmp_path):
    app = create_app(db_path=tmp_path / "switch.db", gateway=_Gateway(), api_key="test-key")
    return TestClient(app), app.state.store


def _event(store, email, route, hour, kind="turn", reason="nenhum dos dois"):
    user = store.user_by_email(email)
    sector = store.sector_by_slug(user["sector_slug"])
    store.add_event(
        user_id=user["id"],
        sector_id=sector["id"],
        event_type=kind,
        route=route,
        route_reason=reason,
        model_id="local-qwen" if kind == "turn" else None,
        prompt_tokens=10 if kind == "turn" else 0,
        completion_tokens=5 if kind == "turn" else 0,
        cost_usd=0.006 if route == "forte" else 0,
        at=datetime(2026, 11, 18, hour, tzinfo=TZ),
    )


def test_records_are_newest_first_and_keep_a_tie_on_id(tmp_path):
    client, store = _client(tmp_path)
    _event(store, BRUNO, "simples", 10, reason="pedido curto e direto")
    store.add_event(
        user_id=store.user_by_email(BRUNO)["id"],
        sector_id=store.sector_by_slug("financeiro")["id"],
        event_type="turn",
        route="numero",
        route_reason="havia CPF na mensagem",
        model_id="local-qwen",
        prompt_tokens=3,
        completion_tokens=1,
        at=SAME,
    )
    store.add_event(
        user_id=store.user_by_email(ANA)["id"],
        sector_id=store.sector_by_slug("financeiro")["id"],
        event_type="blocked_by_limit",
        route="forte",
        route_reason="bloqueado por limite",
        at=SAME,
    )
    _event(store, IGOR, "forte", 15, reason="nenhum dos dois")
    body = client.get("/api/registros", params={"user_email": ADMIN, "month": "2026-11"}).json()
    assert [event["email"] for event in body["events"]][0] == IGOR
    tied = [event for event in body["events"] if event["created_at"].startswith("2026-11-18T12")]
    assert [event["email"] for event in tied] == [ANA, BRUNO]
    assert tied[0]["id"] > tied[1]["id"]
    assert tied[0]["event_label"] == "bloqueado por limite"
    page = client.get("/registros", params={"user_email": ADMIN, "month": "2026-11"})
    assert page.status_code == 200
    html = page.text
    assert 'id="back-uso"' in html
    assert "/uso?" in html
    assert "Quando" in html and "Quem" in html and "Custo" in html
    assert "overflow-x: auto" in html
    assert 'fetch("/api/registros?"' in html
    assert html.index("bloqueado por limite") < html.index("pedido curto e direto")


def test_filters_keep_one_kind_and_reject_junk(tmp_path):
    client, store = _client(tmp_path)
    _event(store, ANA, "forte", 11)
    _event(store, ANA, "simples", 12, reason="pedido curto e direto")
    _event(store, ANA, None, 13, kind="access_denied", reason="")
    blocked = client.get(
        "/api/registros",
        params={"user_email": ADMIN, "month": "2026-11", "event_type": "blocked_by_limit"},
    ).json()
    assert blocked["events"] == []
    store.add_event(
        user_id=store.user_by_email(ANA)["id"],
        sector_id=store.sector_by_slug("financeiro")["id"],
        event_type="blocked_by_limit",
        route="forte",
        route_reason="bloqueado por limite",
        at=datetime(2026, 11, 18, 14, tzinfo=TZ),
    )
    only_block = client.get(
        "/api/registros",
        params={"user_email": ADMIN, "month": "2026-11", "event_type": "blocked_by_limit"},
    ).json()
    assert [event["event_type"] for event in only_block["events"]] == ["blocked_by_limit"]
    only_forte = client.get(
        "/api/registros",
        params={"user_email": ADMIN, "month": "2026-11", "route": "forte"},
    ).json()
    assert only_forte["events"]
    assert {event["route"] for event in only_forte["events"]} == {"forte"}
    for bad in (
        {"month": "2026-13"},
        {"event_type": "invalido"},
        {"route": "invalida"},
    ):
        response = client.get("/api/registros", params={"user_email": ADMIN, **bad})
        assert response.status_code == 422


def test_each_profile_sees_only_its_records(tmp_path):
    client, store = _client(tmp_path)
    marker = "MARCA-REGISTRO-UNICA"
    asked = client.post(
        "/v1/chat/completions",
        headers={"Authorization": "Bearer test-key", "X-OpenWebUI-User-Email": ANA},
        json={"model": "setor-financeiro", "messages": [{"role": "user", "content": f"Qual o prazo? {marker}"}]},
    )
    assert asked.status_code == 200
    _event(store, IGOR, "simples", 16, reason="pedido curto e direto")
    admin = client.get("/api/registros", params={"user_email": ADMIN}).json()
    assert marker not in str(admin)
    assert {event["email"] for event in admin["events"]} >= {ANA, IGOR}
    assert "cost_usd" in admin["events"][0]
    gestor = client.get("/api/registros", params={"user_email": HELENA, "month": "2026-11"}).json()
    assert IGOR not in str(gestor)
    assert all(event["sector"] == "Financeiro" for event in gestor["events"])
    assert "cost_label" in gestor["events"][0]
    person = client.get("/api/registros", params={"user_email": ANA, "month": "2026-11"})
    assert person.status_code == 200
    assert "cost_usd" not in person.text
    assert "cost_label" not in person.text
    assert "US$" not in person.text
    assert all(event["email"] == ANA for event in person.json()["events"])
    page = client.get("/registros", params={"user_email": ANA, "month": "2026-11"}).text
    assert "US$" not in page
    assert "cost_usd" not in page
    assert "cost_label" not in page
    assert ">Custo<" not in page
    assert "Igor" not in page
    missing = client.get("/registros")
    assert missing.status_code == 403
    usage = client.get("/uso", params={"user_email": ADMIN})
    assert "/registros?" in usage.text
