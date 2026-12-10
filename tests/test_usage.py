from datetime import datetime, timedelta, timezone
from decimal import Decimal

from fastapi.testclient import TestClient

import switch.store
from switch.api import create_app
from switch.pricing import cost_usd
from switch.usage import report
from tests.sessao import como

SAFETY = (
    "Quando a pergunta, o anexo ou a conversa anterior trazem um CPF ou CNPJ formatado, "
    "a resposta é dada na máquina e o texto não sai da empresa. Fora desse caso não há "
    "garantia: a pergunta pode ser respondida por um modelo de fora, mesmo que traga outro "
    "dado sensível."
)
ADMIN = "admin@empresa.ficticia"
ANA = "ana@empresa.ficticia"
GESTOR = "gestor.financeiro@empresa.ficticia"
TZ = timezone(timedelta(hours=-3))
NOV = datetime(2026, 11, 15, 12, tzinfo=TZ)
OCT = datetime(2026, 10, 15, 12, tzinfo=TZ)

SECTORS = [
    {"id": 1, "slug": "financeiro", "name": "Financeiro"},
    {"id": 2, "slug": "juridico", "name": "Jurídico"},
    {"id": 3, "slug": "rh", "name": "RH"},
]
CAST = [
    {"id": 1, "email": "ana@empresa.ficticia", "name": "Ana Lima", "role": "colaborador", "sector_id": 1},
    {"id": 2, "email": "bruno@empresa.ficticia", "name": "Bruno Dias", "role": "colaborador", "sector_id": 1},
    {"id": 3, "email": "helena@empresa.ficticia", "name": "Helena Prado", "role": "gestor", "sector_id": 1},
    {"id": 4, "email": "igor@empresa.ficticia", "name": "Igor Bastos", "role": "gestor", "sector_id": 2},
    {"id": 5, "email": "lucia@empresa.ficticia", "name": "Lúcia Mendes", "role": "gestor", "sector_id": 3},
    {"id": 6, "email": "admin@empresa.ficticia", "name": "Administrador", "role": "admin", "sector_id": None},
]


class _Gateway:
    def complete(self, model_id, messages):
        return "texto da resposta", 4, 6


def _turn(**overrides):
    event = {
        "id": 1,
        "created_at": "2026-11-15T12:00:00-03:00",
        "user_id": 1,
        "sector_id": 1,
        "event_type": "turn",
        "route": "simples",
        "route_reason": "pedido curto e direto",
        "model_id": "local-qwen",
        "prompt_tokens": 10,
        "completion_tokens": 0,
        "total_tokens": 10,
        "cost_usd": 0,
        "user_name": "Ana Lima",
        "user_email": "ana@empresa.ficticia",
        "sector_name": "Financeiro",
    }
    event.update(overrides)
    return event


def _client(tmp_path):
    app = create_app(db_path=tmp_path / "switch.db", gateway=_Gateway(), api_key="test-key")
    return TestClient(app), app.state.store


def _seed_example(store):
    ana = store.user_by_email(ANA)
    lucia = store.user_by_email("gestor.rh@empresa.ficticia")
    igor = store.user_by_email("gestor.juridico@empresa.ficticia")
    financeiro = store.sector_by_slug("financeiro")
    juridico = store.sector_by_slug("juridico")
    rh = store.sector_by_slug("rh")
    forte = float(cost_usd("strong-gemini", 500, 200))
    store.add_event(
        user_id=ana["id"],
        sector_id=financeiro["id"],
        event_type="turn",
        route="simples",
        route_reason="pedido curto e direto",
        model_id="local-qwen",
        prompt_tokens=100,
        completion_tokens=0,
        cost_usd=0,
        at=NOV.replace(hour=10),
    )
    store.add_event(
        user_id=ana["id"],
        sector_id=financeiro["id"],
        event_type="turn",
        route="forte",
        route_reason="nenhum dos dois",
        model_id="strong-gemini",
        prompt_tokens=500,
        completion_tokens=200,
        cost_usd=forte,
        at=NOV.replace(hour=11),
    )
    store.add_event(
        user_id=lucia["id"],
        sector_id=rh["id"],
        event_type="access_denied",
        prompt_tokens=9999,
        completion_tokens=1,
        cost_usd=12.5,
        at=NOV.replace(hour=12),
    )
    store.add_event(
        user_id=igor["id"],
        sector_id=juridico["id"],
        event_type="turn",
        route="simples",
        route_reason="pedido curto e direto",
        model_id="local-qwen",
        prompt_tokens=50,
        completion_tokens=0,
        cost_usd=0,
        at=OCT,
    )


def test_used_sectors_sort_by_name_and_ahead_of_empty_ones():
    events = [
        _turn(id=1, user_id=4, sector_id=2, total_tokens=10, sector_name="Jurídico"),
        _turn(id=2, user_id=5, sector_id=3, total_tokens=500, sector_name="RH"),
    ]
    body = report(SECTORS, CAST, events, month="2026-11", machine_monthly_usd=None)
    assert [sector["name"] for sector in body["sectors"]] == ["Jurídico", "RH", "Financeiro"]
    assert body["sectors"][2]["notice"] == "nenhum uso neste mês"
    assert body["sectors"][2]["tokens"] == 0
    assert body["sectors"][2]["cost_label"] == "US$ 0,00"
    assert body["sectors"][0]["notice"] is None


def test_tied_people_sort_by_name_not_by_email():
    users = [
        {"id": 1, "email": "aaa@empresa.ficticia", "name": "Duda", "role": "colaborador", "sector_id": 1},
        {"id": 2, "email": "zzz@empresa.ficticia", "name": "Caio", "role": "colaborador", "sector_id": 1},
    ]
    events = [
        _turn(id=1, user_id=1, total_tokens=100, user_name="Duda", user_email="aaa@empresa.ficticia"),
        _turn(id=2, user_id=2, total_tokens=100, user_name="Caio", user_email="zzz@empresa.ficticia"),
    ]
    tied = report(SECTORS, users, events, month="2026-11", machine_monthly_usd=None)
    assert [person["name"] for person in tied["sectors"][0]["people"]] == ["Caio", "Duda"]

    events[0]["total_tokens"] = 90
    events[1]["total_tokens"] = 40
    ranked = report(SECTORS, users, events, month="2026-11", machine_monthly_usd=None)
    assert [person["name"] for person in ranked["sectors"][0]["people"]] == ["Duda", "Caio"]


def test_each_person_turns_by_route_add_up_to_the_sector():
    events = [
        _turn(id=1, user_id=1, route="numero"),
        _turn(id=2, user_id=1, route="forte"),
        _turn(id=3, user_id=1, route="forte"),
        _turn(id=4, user_id=2, route="simples"),
        _turn(id=5, user_id=3, route="simples", user_name="Helena Prado", user_email="helena@empresa.ficticia"),
        _turn(id=6, user_id=3, route="numero", user_name="Helena Prado", user_email="helena@empresa.ficticia"),
        # R3c, critério 5: Igor está no Jurídico hoje e tem um turno gravado no Financeiro no mês.
        _turn(id=7, user_id=4, route="forte", user_name="Igor Bastos", user_email="igor@empresa.ficticia"),
    ]
    financeiro = report(SECTORS, CAST, events, month="2026-11", machine_monthly_usd=None)["sectors"][0]
    people = {person["name"]: person["turns"] for person in financeiro["people"]}
    assert people == {
        "Ana Lima": {"numero": 1, "simples": 0, "forte": 2},
        "Bruno Dias": {"numero": 0, "simples": 1, "forte": 0},
        "Helena Prado": {"numero": 1, "simples": 1, "forte": 0},
        "Igor Bastos": {"numero": 0, "simples": 0, "forte": 1},
    }
    assert financeiro["turns"] == {"numero": 2, "simples": 2, "forte": 3}
    for route in ("numero", "simples", "forte"):
        assert sum(turns[route] for turns in people.values()) == financeiro["turns"][route]


def test_admin_sees_ana_turns_and_rh_stays_empty(tmp_path):
    client, store = _client(tmp_path)
    _seed_example(store)
    response = como(client, ADMIN).get(
        "/api/uso",
        params={"month": "2026-11"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["safety"] == SAFETY
    assert body["machine_notice"] == "custo da máquina não incluído"
    assert body["machine_monthly_usd"] is None
    assert set(body["company"]) == {"tokens", "cost_usd", "cost_label", "turns"}
    assert body["company"]["tokens"] == 800
    assert body["company"]["cost_usd"] == "0.006000"
    assert body["company"]["cost_label"] == "US$ 0,006"
    assert body["company"]["turns"] == {"numero": 0, "simples": 1, "forte": 1}
    assert [sector["name"] for sector in body["sectors"]] == ["Financeiro", "Jurídico", "RH"]
    financeiro, juridico, rh = body["sectors"]
    assert financeiro["tokens"] == 800
    assert financeiro["cost_label"] == "US$ 0,006"
    assert financeiro["notice"] is None
    assert financeiro["turns"] == {"numero": 0, "simples": 1, "forte": 1}
    assert [person["name"] for person in financeiro["people"]][0] == "Ana Lima"
    assert financeiro["people"][0]["tokens"] == 800
    assert financeiro["tokens"] == sum(person["tokens"] for person in financeiro["people"])
    for sector in (juridico, rh):
        assert sector["tokens"] == 0
        assert sector["cost_label"] == "US$ 0,00"
        assert sector["notice"] == "nenhum uso neste mês"
    assert {model["model_id"] for model in body["models"]} == {"local-qwen", "strong-gemini"}
    assert body["events"][0]["event_label"] == "entrada recusada"
    assert body["events"][0]["total_tokens"] == 10000
    emails = [person["email"] for sector in body["sectors"] for person in sector["people"]]
    assert ADMIN not in emails
    leaked = {"content", "message", "text", "page_content", "question", "answer"}
    for event in body["events"]:
        assert leaked.isdisjoint(event)
    page = como(client, ADMIN).get("/uso", params={"month": "2026-11"})
    assert page.status_code == 200
    assert "text/html" in page.headers["content-type"]
    html = page.text
    assert html.count(SAFETY) == 1
    assert html.count("nenhum uso neste mês") == 2
    assert html.count("custo da máquina não incluído") == 1
    assert "A empresa não tem teto." in html
    assert html.index("Financeiro") < html.index("Jurídico") < html.index(">RH<")
    assert 'fetch("/api/uso?"' in html
    assert 'id="month"' in html and 'type="month"' in html
    assert 'value="2026-11"' in html
    for color in ("#f5f5f5", "#2d3142", "#4f5d75", "#bf4520"):
        assert color in html
    assert "Geist" in html and "Instrument Serif" in html and "Geist Mono" in html
    assert "overflow-x: auto" in html


def test_month_filter_changes_every_figure(tmp_path):
    client, store = _client(tmp_path)
    _seed_example(store)
    november = como(client, ADMIN).get("/api/uso", params={"month": "2026-11"}).json()
    october = como(client, ADMIN).get("/api/uso", params={"month": "2026-10"}).json()
    empty = como(client, ADMIN).get("/api/uso", params={"month": "2020-01"}).json()
    assert november["company"]["tokens"] == 800
    assert october["company"]["tokens"] == 50
    assert october["company"]["cost_label"] == "US$ 0,00"
    assert [sector["name"] for sector in october["sectors"]] == ["Jurídico", "Financeiro", "RH"]
    assert october["sectors"][0]["tokens"] == 50
    assert october["sectors"][1]["notice"] == "nenhum uso neste mês"
    assert october["events"][0]["sector"] == "Jurídico"
    assert "800" not in str(october["company"]["tokens"])
    assert empty["company"]["tokens"] == 0
    assert empty["company"]["cost_label"] == "US$ 0,00"
    assert empty["events"] == []
    assert empty["models"] == []
    assert [sector["notice"] for sector in empty["sectors"]] == ["nenhum uso neste mês"] * 3
    stated = como(client, ADMIN).get(
        "/api/uso",
        params={"month": "2026-11", "machine_monthly_usd": "400"},
    ).json()
    assert stated["machine_notice"] is None
    assert stated["machine_monthly_usd"] == "400.00"
    assert stated["machine_label"] == "US$ 400,00"
    assert stated["company"]["tokens"] == 800
    zero = como(client, ADMIN).get(
        "/api/uso",
        params={"month": "2026-11", "machine_monthly_usd": "0"},
    ).json()
    assert zero["machine_notice"] is None
    assert zero["machine_label"] == "US$ 0,00"
    page = como(client, ADMIN).get(
        "/uso",
        params={"month": "2026-11", "machine_monthly_usd": "400"},
    )
    assert "custo da máquina não incluído" not in page.text
    assert "Máquina no mês: US$ 400,00" in page.text
    blank = como(client, ADMIN).get("/uso", params={"month": "2020-01"})
    assert blank.text.count("nenhum uso neste mês") == 3
    assert "Nenhum registro neste mês." in blank.text


def test_unknown_viewer_cannot_read_usage(tmp_path):
    client, store = _client(tmp_path)
    _seed_example(store)
    cases = [
        {"params": {"month": "2026-11"}},
        {"params": {"user_email": "ninguem@empresa.ficticia", "month": "2026-11"}},
        {"params": {"user_email": ADMIN, "month": "2026-11"}},
        {"headers": {"X-User-Email": ADMIN}, "params": {"month": "2026-11"}},
    ]
    for path in ("/api/uso", "/uso"):
        for case in cases:
            response = client.get(path, **case)
            assert response.status_code == 401
            assert response.json()["detail"] == "Entre com seu e-mail e senha."
            assert "800" not in response.text
            assert "0,006" not in response.text
            assert SAFETY not in response.text
            assert "Financeiro" not in response.text


def test_question_text_never_reaches_usage(tmp_path):
    client, _store = _client(tmp_path)
    marker = "MARCA-USO-UNICA"
    asked = client.post(
        "/v1/chat/completions",
        headers={"Authorization": "Bearer test-key", "X-OpenWebUI-User-Email": ANA},
        json={
            "model": "setor-financeiro",
            "messages": [{"role": "user", "content": f"Qual o prazo de uma nota? {marker}"}],
        },
    )
    assert asked.status_code == 200
    usage = como(client, ADMIN).get("/api/uso")
    assert usage.status_code == 200
    assert marker not in usage.text
    assert "texto da resposta" not in usage.text
    assert "Qual o prazo" not in usage.text
    assert usage.json()["company"]["tokens"] == 10
    page = como(client, ADMIN).get("/uso")
    assert marker not in page.text
    assert "texto da resposta" not in page.text


def test_bad_month_and_machine_are_422(tmp_path):
    client, _store = _client(tmp_path)
    for month in ("2026-13", "novembro", "2026-1"):
        response = como(client, ADMIN).get("/api/uso", params={"month": month})
        assert response.status_code == 422
        assert response.json()["detail"] == "Informe o mês como AAAA-MM."
    machine = como(client, ADMIN).get(
        "/api/uso",
        params={"machine_monthly_usd": "caro"},
    )
    assert machine.status_code == 422
    assert machine.json()["detail"] == "Informe o custo da máquina em dólares."


def test_omitted_month_is_the_current_one(tmp_path):
    client, store = _client(tmp_path)
    month = switch.store.datetime.now().astimezone().strftime("%Y-%m")
    ana = store.user_by_email(ANA)
    financeiro = store.sector_by_slug("financeiro")
    store.add_event(
        user_id=ana["id"],
        sector_id=financeiro["id"],
        event_type="turn",
        route="simples",
        route_reason="pedido curto e direto",
        model_id="local-qwen",
        prompt_tokens=3,
        completion_tokens=4,
        cost_usd=0,
    )
    body = como(client, ADMIN).get("/api/uso").json()
    assert body["month"] == month
    assert body["company"]["tokens"] == 7


# Critério 29: dois setores com uso, três modelos (local-qwen a custo zero), turnos nas três rotas.
# Custo de cada turno escrito à mão pela tabela de switch/pricing.py (dólar por milhão de tokens):
# cheap-gemini 0,25 + 1,50; strong-gemini 4 + 20; local-qwen 0.
TWO_SECTORS = [
    # (email, setor, rota, modelo, entrada, saída, custo em dólar)
    (ANA, "financeiro", "numero", "local-qwen", 120, 30, 0.0),
    (ANA, "financeiro", "simples", "cheap-gemini", 401, 201, 0.000402),  # 100,25 + 301,5 = 401,75
    ("bruno@empresa.ficticia", "financeiro", "forte", "strong-gemini", 1000, 500, 0.014),
    (GESTOR, "financeiro", "simples", "local-qwen", 80, 20, 0.0),
    ("gestor.juridico@empresa.ficticia", "juridico", "forte", "strong-gemini", 2000, 350, 0.015),
    ("carla@empresa.ficticia", "juridico", "numero", "local-qwen", 60, 40, 0.0),
    ("diego@empresa.ficticia", "juridico", "simples", "cheap-gemini", 801, 601, 0.001102),  # 200,25 + 901,5
    ("diego@empresa.ficticia", "juridico", "forte", "strong-gemini", 300, 125, 0.0037),
]


def _seed_two_sectors(store):
    for hour, (email, slug, route, model, prompt, completion, cost) in enumerate(TWO_SECTORS, start=8):
        store.add_event(
            user_id=store.user_by_email(email)["id"],
            sector_id=store.sector_by_slug(slug)["id"],
            event_type="turn",
            route=route,
            route_reason="teste",
            model_id=model,
            prompt_tokens=prompt,
            completion_tokens=completion,
            cost_usd=cost,
            at=NOV.replace(hour=hour),
        )
    # Fora da soma: evento que não é turno, e turno de outro mês.
    store.add_event(
        user_id=store.user_by_email("gestor.rh@empresa.ficticia")["id"],
        sector_id=store.sector_by_slug("rh")["id"],
        event_type="access_denied",
        prompt_tokens=9999,
        completion_tokens=1,
        cost_usd=12.5,
        at=NOV.replace(hour=20),
    )
    store.add_event(
        user_id=store.user_by_email("carla@empresa.ficticia")["id"],
        sector_id=store.sector_by_slug("juridico")["id"],
        event_type="blocked_by_limit",
        route="forte",
        at=NOV.replace(hour=21),
    )
    store.add_event(
        user_id=store.user_by_email("gestor.juridico@empresa.ficticia")["id"],
        sector_id=store.sector_by_slug("juridico")["id"],
        event_type="turn",
        route="forte",
        route_reason="teste",
        model_id="strong-gemini",
        prompt_tokens=10000,
        completion_tokens=10000,
        cost_usd=0.24,
        at=OCT,
    )


def test_models_add_up_to_the_company_cost(tmp_path):
    client, store = _client(tmp_path)
    _seed_two_sectors(store)
    body = como(client, ADMIN).get("/api/uso", params={"month": "2026-11"}).json()

    assert body["company"] == {
        "tokens": 6629,
        "cost_usd": "0.034204",
        "cost_label": "US$ 0,034204",
        "turns": {"numero": 2, "simples": 3, "forte": 3},
    }
    models = {
        model["model_id"]: (model["tokens"], model["cost_usd"], model["turns"]) for model in body["models"]
    }
    assert models == {
        "cheap-gemini": (2004, "0.001504", {"numero": 0, "simples": 2, "forte": 0}),
        "local-qwen": (350, "0.000000", {"numero": 2, "simples": 1, "forte": 0}),
        "strong-gemini": (4275, "0.032700", {"numero": 0, "simples": 0, "forte": 3}),
    }
    # 0,001504 + 0 + 0,032700 = 0,034204
    assert sum(Decimal(model["cost_usd"]) for model in body["models"]) == Decimal(body["company"]["cost_usd"])
    assert sum(model["tokens"] for model in body["models"]) == body["company"]["tokens"]


def test_company_is_the_sum_of_two_used_sectors(tmp_path):
    client, store = _client(tmp_path)
    _seed_two_sectors(store)
    body = como(client, ADMIN).get("/api/uso", params={"month": "2026-11"}).json()

    sectors = {
        sector["slug"]: (sector["tokens"], sector["cost_usd"], sector["turns"]) for sector in body["sectors"]
    }
    assert sectors == {
        "financeiro": (2352, "0.014402", {"numero": 1, "simples": 2, "forte": 1}),
        "juridico": (4277, "0.019802", {"numero": 1, "simples": 1, "forte": 2}),
        "rh": (0, "0.000000", {"numero": 0, "simples": 0, "forte": 0}),
    }
    # 2352 + 4277 = 6629 tokens; 0,014402 + 0,019802 = 0,034204; turnos 1+1, 2+1, 1+2.
    assert body["company"]["tokens"] == 6629
    assert body["company"]["cost_usd"] == "0.034204"
    assert body["company"]["turns"] == {"numero": 2, "simples": 3, "forte": 3}
    assert sum(sector["tokens"] for sector in body["sectors"]) == body["company"]["tokens"]
    assert sum(Decimal(sector["cost_usd"]) for sector in body["sectors"]) == Decimal(body["company"]["cost_usd"])
    for route in ("numero", "simples", "forte"):
        assert sum(sector["turns"][route] for sector in body["sectors"]) == body["company"]["turns"][route]
