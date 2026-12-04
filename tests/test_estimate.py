from datetime import datetime, timedelta, timezone
from decimal import Decimal

from fastapi.testclient import TestClient

from switch.api import create_app
from switch.usage import report
from tests.sessao import como

ADMIN = "admin@empresa.ficticia"
ANA = "ana@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
IGOR = "gestor.juridico@empresa.ficticia"
TZ = timezone(timedelta(hours=-3))
WHEN = datetime(2026, 11, 18, 12, tzinfo=TZ)


class _Gateway:
    def complete(self, model_id, messages):
        return "texto", 1, 1


def _client(tmp_path):
    app = create_app(db_path=tmp_path / "switch.db", gateway=_Gateway(), api_key="test-key")
    return TestClient(app), app.state.store


def _turn(store, email, route, prompt, completion, cost=0, model_id="local-qwen", at=WHEN):
    user = store.user_by_email(email)
    sector = store.sector_by_slug(user["sector_slug"])
    store.add_event(
        user_id=user["id"],
        sector_id=sector["id"],
        event_type="turn",
        route=route,
        route_reason="pedido curto e direto",
        model_id=model_id,
        prompt_tokens=prompt,
        completion_tokens=completion,
        cost_usd=cost,
        at=at,
    )


def test_estimate_splits_simple_and_number_and_skips_the_strong_route(tmp_path):
    client, store = _client(tmp_path)
    _turn(store, ANA, "simples", 500, 200)
    _turn(store, ANA, "numero", 1000, 500)
    _turn(store, ANA, "forte", 500, 200, cost=0.006)
    body = como(client, ADMIN).get("/api/uso", params={"month": "2026-11"}).json()
    assert body["estimated_simples_label"] == "US$ 0,006 estimado"
    assert body["estimated_numero_label"] == "US$ 0,014 estimado"
    assert body["estimated_gross_label"] == "US$ 0,02 estimado"
    assert body["estimated_net_usd"] is None
    assert body["machine_notice"] == "custo da máquina não incluído"
    page = como(client, ADMIN).get("/uso", params={"month": "2026-11"}).text
    assert "Rota simples: US$ 0,006 estimado" in page
    assert "Rota de número: US$ 0,014 estimado" in page
    assert "Total bruto: US$ 0,02 estimado" in page
    visible = page.split("<script>")[0]
    assert "Saldo estimado" not in visible
    assert page.count("custo da máquina não incluído") == 1

    stated = como(client, ADMIN).get(
        "/api/uso",
        params={"month": "2026-11", "machine_monthly_usd": "100"},
    ).json()
    assert stated["estimated_net_usd"] == "-99.980000"
    assert stated["machine_label"] == "US$ 100,00"
    painted = como(client, ADMIN).get(
        "/uso",
        params={"month": "2026-11", "machine_monthly_usd": "100"},
    ).text
    assert "Saldo estimado: -US$ 99,98 estimado" in painted.split("<script>")[0]
    assert "Máquina no mês: US$ 100,00" in painted
    assert "custo da máquina não incluído" not in painted

    gestor = como(client, HELENA).get(
        "/api/uso",
        params={"month": "2026-11"},
    ).json()
    assert gestor["estimated_gross_label"] == "US$ 0,02 estimado"
    gestor_page = como(client, HELENA).get("/uso", params={"month": "2026-11"}).text
    gestor_visible = gestor_page.split("<script>")[0]
    assert "custo da máquina não incluído" in gestor_visible
    assert "Saldo estimado" not in gestor_visible
    gestor_stated = como(client, HELENA).get(
        "/uso",
        params={"month": "2026-11", "machine_monthly_usd": "100"},
    ).text.split("<script>")[0]
    # P4: o custo da máquina é da empresa; o gestor não vê máquina nem saldo.
    assert "custo da máquina não incluído" in gestor_stated
    assert "Máquina no mês" not in gestor_stated
    assert "Saldo estimado" not in gestor_stated
    other = como(client, IGOR).get(
        "/api/uso",
        params={"month": "2026-11"},
    ).json()
    assert other["estimated_gross_label"] == "US$ 0,00 estimado"
    assert other["estimated_net_usd"] is None

    person = como(client, ANA).get(
        "/api/uso",
        params={"month": "2026-11", "machine_monthly_usd": "100"},
    )
    assert "estimado" not in person.text
    assert "estimated_net_usd" not in person.json()
    # AD-030: o colaborador vê o próprio custo, e só ele.
    assert person.json()["person"]["cost_label"].startswith("US$ ")
    own = como(client, ANA).get(
        "/uso",
        params={"month": "2026-11", "machine_monthly_usd": "100"},
    ).text
    assert "estimado" not in own
    assert "US$" not in own
    assert "Saldo" not in own


def test_recorded_cost_sets_the_savings_and_models_keep_their_lines(tmp_path):
    client, store = _client(tmp_path)
    september = datetime(2026, 9, 18, 12, tzinfo=TZ)
    october = datetime(2026, 10, 18, 12, tzinfo=TZ)
    august = datetime(2026, 8, 18, 12, tzinfo=TZ)
    _turn(store, ANA, "simples", 500, 200, cost=0.000425, model_id="cheap-gemini", at=september)
    _turn(store, ANA, "forte", 1000, 500, cost=0, model_id="strong-gemini", at=september)
    _turn(store, ANA, "simples", 500, 200, at=october)
    _turn(store, ANA, "numero", 1000, 500, at=august)
    _turn(store, ANA, "simples", 500, 200, cost=0.000425, model_id="cheap-gemini")
    _turn(store, ANA, "simples", 500, 200)

    new = como(client, ADMIN).get("/api/uso", params={"month": "2026-09"}).json()
    assert new["estimated_simples_label"] == "US$ 0,005575 estimado"
    assert new["estimated_numero_label"] == "US$ 0,00 estimado"
    assert new["estimated_gross_label"] == "US$ 0,005575 estimado"
    new_page = como(client, ADMIN).get("/uso", params={"month": "2026-09"}).text
    assert "Rota simples: US$ 0,005575 estimado" in new_page

    old = como(client, ADMIN).get("/api/uso", params={"month": "2026-10"}).json()
    assert old["estimated_simples_label"] == "US$ 0,006 estimado"
    old_page = como(client, ADMIN).get("/uso", params={"month": "2026-10"}).text
    assert "Rota simples: US$ 0,006 estimado" in old_page

    number = como(client, ADMIN).get("/api/uso", params={"month": "2026-08"}).json()
    assert number["estimated_numero_label"] == "US$ 0,014 estimado"
    number_page = como(client, ADMIN).get("/uso", params={"month": "2026-08"}).text
    assert "Rota de número: US$ 0,014 estimado" in number_page

    for email in (ADMIN, HELENA):
        body = como(client, email).get("/api/uso", params={"month": "2026-11"}).json()
        models = {row["model_id"]: row for row in body["models"]}
        assert models["cheap-gemini"]["cost_usd"] == "0.000425"
        assert models["cheap-gemini"]["cost_label"] == "US$ 0,000425"
        assert models["cheap-gemini"]["turns"]["simples"] == 1
        assert models["local-qwen"]["cost_usd"] == "0.000000"
        assert models["local-qwen"]["cost_label"] == "US$ 0,00"
        assert models["local-qwen"]["turns"]["simples"] == 1
        page = como(client, email).get("/uso", params={"month": "2026-11"}).text
        assert "cheap-gemini" in page
        assert "US$ 0,000425" in page
        assert "local-qwen" in page


def test_estimate_subtracts_the_real_cost():
    event = {
        "event_type": "turn",
        "route": "simples",
        "prompt_tokens": 500,
        "completion_tokens": 200,
        "cost_usd": Decimal("0.001"),
        "total_tokens": 700,
        "user_id": 1,
        "sector_id": 1,
        "model_id": "local-qwen",
        "user_name": "Ana",
        "user_email": ANA,
        "sector_name": "Financeiro",
        "created_at": "2026-11-18T12:00:00-03:00",
        "id": 1,
    }
    body = report([], [], [event], month="2026-11", machine_monthly_usd=None)
    assert body["estimated_simples_label"] == "US$ 0,005 estimado"
    assert body["estimated_numero_label"] == "US$ 0,00 estimado"
