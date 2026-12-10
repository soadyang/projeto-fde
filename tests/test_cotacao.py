from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from switch.api import create_app
from tests.sessao import como

ANA = "ana@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
ADMIN = "admin@empresa.ficticia"
WHEN = datetime(2026, 11, 18, 12, tzinfo=timezone(timedelta(hours=-3)))


class _Gateway:
    def complete(self, model_id, messages):
        return "texto da resposta", 4, 6


def _client(tmp_path, web_dir=None):
    app = create_app(
        db_path=tmp_path / "switch.db", gateway=_Gateway(), api_key="test-key", web_dir=web_dir
    )
    return TestClient(app), app.state.store


def _turn(store, email, cost, prompt=600, completion=227, route="forte", model="strong-gemini"):
    user = store.user_by_email(email)
    store.add_event(
        user_id=user["id"],
        sector_id=user["sector_id"],
        event_type="turn",
        route=route,
        route_reason="nenhum dos dois",
        model_id=model,
        prompt_tokens=prompt,
        completion_tokens=completion,
        cost_usd=cost,
        at=WHEN,
    )


@pytest.mark.parametrize("raw", ["5,50", "5.50", " 5,5 "])
def test_rate_adds_reais_next_to_every_dollar_cost(tmp_path, monkeypatch, raw):
    monkeypatch.setenv("SWITCH_USD_BRL", raw)
    client, store = _client(tmp_path)
    _turn(store, ANA, 0.0094)
    body = como(client, ADMIN).get("/api/uso", params={"month": "2026-11"}).json()
    assert body["cotacao"]["label"] == "R$ 5,50"
    assert body["company"]["cost_label"] == "US$ 0,0094"
    assert body["company"]["cost_brl"] == "0.051700"
    assert body["company"]["cost_brl_label"] == "R$ 0,0517"
    ana = next(p for s in body["sectors"] for p in s["people"] if p["email"] == ANA)
    assert ana["cost_brl_label"] == "R$ 0,0517"
    assert body["models"][0]["cost_brl_label"] == "R$ 0,0517"
    assert body["events"][0]["cost_brl_label"] == "R$ 0,0517"
    assert all("cost_brl_label" in sector for sector in body["sectors"])
    records = como(client, ANA).get("/api/registros", params={"month": "2026-11"}).json()
    assert records["cotacao"]["label"] == "R$ 5,50"
    assert records["events"][0]["cost_brl_label"] == "R$ 0,0517"
    own = como(client, ANA).get("/api/uso", params={"month": "2026-11"}).json()
    assert own["person"]["cost_label"] == "US$ 0,0094"
    assert own["person"]["cost_brl_label"] == "R$ 0,0517"


@pytest.mark.parametrize("raw", [None, "", "abc", "0", "-5", "5,5.0", "nan", "inf"])
def test_without_a_valid_rate_only_dollars(tmp_path, monkeypatch, raw):
    if raw is None:
        monkeypatch.delenv("SWITCH_USD_BRL", raising=False)
    else:
        monkeypatch.setenv("SWITCH_USD_BRL", raw)
    client, store = _client(tmp_path)
    _turn(store, ANA, 0.0094)
    response = como(client, ADMIN).get("/api/uso", params={"month": "2026-11"})
    body = response.json()
    assert body["cotacao"] is None
    assert body["company"]["cost_label"] == "US$ 0,0094"
    assert "_brl" not in response.text
    assert "R$" not in response.text
    records = como(client, ANA).get("/api/registros", params={"month": "2026-11"})
    assert records.json()["cotacao"] is None
    assert "_brl" not in records.text


def test_collaborator_sees_own_cost_and_nobody_elses(tmp_path, monkeypatch):
    monkeypatch.setenv("SWITCH_USD_BRL", "5,50")
    client, store = _client(tmp_path)
    _turn(store, ANA, 0.0094)
    _turn(store, ANA, 0.0, prompt=50, completion=10, route="numero", model="local-qwen")
    _turn(store, BRUNO, 0.5, prompt=7777, completion=3333)
    _turn(store, HELENA, 0.25, prompt=4444, completion=1111)
    response = como(client, ANA).get("/api/uso", params={"month": "2026-11"})
    body = response.json()
    person = body["person"]
    assert person["email"] == ANA
    assert person["tokens"] == 887
    assert person["cost_label"] == "US$ 0,0094"
    assert person["turns"] == {"numero": 1, "simples": 0, "forte": 1}
    assert person["spent_strong_tokens"] == 827
    # `meses` e `mes_titulo` entram com o critério 66 do plano `versao-banca`.
    assert set(body) == {"viewer", "month", "safety", "person", "events", "cotacao", "meses", "mes_titulo"}
    assert all(event["email"] == ANA for event in body["events"])
    for leak in ("US$ 0,50", "US$ 0,25", "11110", "5555", "Bruno", "Helena", "company", "sectors"):
        assert leak not in response.text


def test_gestor_sees_only_the_sector(tmp_path):
    client, store = _client(tmp_path)
    _turn(store, ANA, 0.0094)
    _turn(store, "carla@empresa.ficticia", 0.75)
    body = como(client, HELENA).get("/api/uso", params={"month": "2026-11"}).json()
    assert "company" not in body
    assert [sector["slug"] for sector in body["sectors"]] == ["financeiro"]
    assert body["sectors"][0]["cost_label"] == "US$ 0,0094"
    assert "Carla" not in str(body)


def test_built_front_is_served_at_the_root(tmp_path):
    web = tmp_path / "dist"
    (web / "assets").mkdir(parents=True)
    (web / "index.html").write_text("<!doctype html><title>Chat</title><div id=root></div>", encoding="utf-8")
    (web / "assets" / "app.js").write_text("console.log(1)", encoding="utf-8")
    client, _store = _client(tmp_path, web_dir=web)
    root = client.get("/")
    assert root.status_code == 200
    assert "<div id=root>" in root.text
    assert root.headers["cache-control"] == "no-cache"
    assert client.get("/index.html").headers["cache-control"] == "no-cache"
    assert client.get("/assets/app.js").status_code == 200
    assert "cache-control" not in client.get("/assets/app.js").headers
    # As rotas do switch continuam por cima do front.
    assert client.get("/api/sessao").status_code == 401
    assert client.get("/uso").status_code == 401
    assert como(client, ADMIN).get("/uso").status_code == 200
    assert como(client, ADMIN).get("/registros").status_code == 200


def test_without_a_built_front_the_root_is_404(tmp_path):
    client, _store = _client(tmp_path, web_dir=tmp_path / "nada")
    assert client.get("/").status_code == 404
