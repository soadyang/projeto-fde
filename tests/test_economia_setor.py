"""Economia estimada por setor e por pessoa, S2 (critérios 16, 17, 19 e 20 do plano `economia-estimada`)."""

from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from switch.api import create_app
from tests.sessao import como

ADMIN = "admin@empresa.ficticia"
ANA = "ana@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"
CARLA = "carla@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
IGOR = "gestor.juridico@empresa.ficticia"
TZ = timezone(timedelta(hours=-3))
WHEN = datetime(2026, 11, 18, 12, tzinfo=TZ)
MONTH = {"month": "2026-11"}
SECTOR_KEYS = {
    "estimated_numero_usd",
    "estimated_numero_label",
    "estimated_simples_usd",
    "estimated_simples_label",
    "estimated_gross_usd",
    "estimated_gross_label",
}
PERSON_KEYS = {"estimated_gross_usd", "estimated_gross_label"}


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


def _event(store, email, route, prompt, completion, cost=0, model_id="local-qwen", sector="own"):
    user = store.user_by_email(email)
    if sector == "own":
        sector_id = store.sector_by_slug(user["sector_slug"])["id"]
    elif sector is None:
        sector_id = None
    else:
        sector_id = store.sector_by_slug(sector)["id"]
    store.add_event(
        user_id=user["id"],
        sector_id=sector_id,
        event_type="turn",
        route=route,
        route_reason="pedido curto e direto",
        model_id=model_id,
        prompt_tokens=prompt,
        completion_tokens=completion,
        cost_usd=cost,
        at=WHEN,
    )


def _seed(store):
    """Critério 16: Ana, simples na máquina (500 + 200); Bruno, número (1000 + 500); os dois no Financeiro."""
    _event(store, ANA, "simples", 500, 200)
    _event(store, BRUNO, "numero", 1000, 500)


def _uso(client, email, **params):
    return como(client, email).get("/api/uso", params={**MONTH, **params}).json()


def _sector(body, slug):
    return next(sector for sector in body["sectors"] if sector["slug"] == slug)


def _person(sector, email):
    return next(person for person in sector["people"] if person["email"] == email)


def test_each_sector_and_person_gets_the_savings(tmp_path):
    client, store = _client(tmp_path)
    _seed(store)
    body = _uso(client, ADMIN)
    financeiro = _sector(body, "financeiro")
    assert financeiro["estimated_gross_label"] == "US$ 0,02 estimado"
    assert financeiro["estimated_numero_label"] == "US$ 0,014 estimado"
    assert financeiro["estimated_simples_label"] == "US$ 0,006 estimado"
    assert _person(financeiro, ANA)["estimated_gross_label"] == "US$ 0,006 estimado"
    assert _person(financeiro, BRUNO)["estimated_gross_label"] == "US$ 0,014 estimado"
    juridico = _sector(body, "juridico")
    assert juridico["estimated_gross_label"] == "US$ 0,00 estimado"
    assert _person(juridico, CARLA)["estimated_gross_label"] == "US$ 0,00 estimado"


def test_sector_and_person_carry_only_the_door_2_names(tmp_path):
    client, store = _client(tmp_path)
    _seed(store)
    for email in (ADMIN, HELENA):
        body = _uso(client, email)
        for sector in body["sectors"]:
            assert {key for key in sector if key.startswith("estimated_")} == SECTOR_KEYS
            for person in sector["people"]:
                assert {key for key in person if key.startswith("estimated_")} == PERSON_KEYS


def test_cheap_route_saves_the_strong_price_minus_the_recorded_cost(tmp_path):
    client, store = _client(tmp_path)
    _event(store, ANA, "simples", 500, 200, cost=0.000425, model_id="cheap-gemini")
    _event(store, ANA, "forte", 500, 200, cost=0.006, model_id="strong-gemini")
    financeiro = _sector(_uso(client, ADMIN), "financeiro")
    assert financeiro["estimated_simples_label"] == "US$ 0,005575 estimado"
    assert financeiro["estimated_numero_label"] == "US$ 0,00 estimado"
    assert financeiro["estimated_gross_label"] == "US$ 0,005575 estimado"
    assert _person(financeiro, ANA)["estimated_gross_label"] == "US$ 0,005575 estimado"


def test_sectors_add_up_to_the_company_and_people_to_their_sector(tmp_path):
    client, store = _client(tmp_path)
    _seed(store)
    _event(store, CARLA, "simples", 300, 200, cost=0.000375, model_id="cheap-gemini")
    body = _uso(client, ADMIN)
    sectors = sum(Decimal(sector["estimated_gross_usd"]) for sector in body["sectors"])
    assert sectors == Decimal(body["estimated_gross_usd"])
    for sector in body["sectors"]:
        people = sum(Decimal(person["estimated_gross_usd"]) for person in sector["people"])
        assert people == Decimal(sector["estimated_gross_usd"])


def test_turn_recorded_in_another_sector_counts_there_and_not_in_the_person_row(tmp_path):
    client, store = _client(tmp_path)
    _seed(store)
    # Ana é do Financeiro hoje; o turno foi gravado com o setor Jurídico.
    _event(store, ANA, "numero", 1000, 500, sector="juridico")
    body = _uso(client, ADMIN)
    financeiro = _sector(body, "financeiro")
    juridico = _sector(body, "juridico")
    assert juridico["estimated_gross_label"] == "US$ 0,014 estimado"
    assert financeiro["estimated_gross_label"] == "US$ 0,02 estimado"
    assert _person(financeiro, ANA)["estimated_gross_label"] == "US$ 0,006 estimado"
    # O custo da mesma linha faz o mesmo.
    assert _person(financeiro, ANA)["cost_usd"] == "0.000000"
    assert body["estimated_gross_label"] == "US$ 0,034 estimado"


def test_turn_without_sector_counts_in_the_company_only(tmp_path):
    client, store = _client(tmp_path)
    _seed(store)
    _event(store, ANA, "numero", 1000, 500, sector=None)
    body = _uso(client, ADMIN)
    assert body["estimated_gross_label"] == "US$ 0,034 estimado"
    sectors = sum(Decimal(sector["estimated_gross_usd"]) for sector in body["sectors"])
    assert sectors == Decimal("0.020000")
    assert _person(_sector(body, "financeiro"), ANA)["estimated_gross_label"] == "US$ 0,006 estimado"


def test_manager_gets_only_the_own_sector(tmp_path):
    client, store = _client(tmp_path)
    _seed(store)
    _event(store, CARLA, "numero", 1000, 500)
    helena = _uso(client, HELENA)
    assert [sector["slug"] for sector in helena["sectors"]] == ["financeiro"]
    assert helena["sectors"][0]["estimated_gross_label"] == "US$ 0,02 estimado"
    assert "US$ 0,014 estimado" in [
        person["estimated_gross_label"] for person in helena["sectors"][0]["people"]
    ]
    assert CARLA not in str(helena)
    igor = _uso(client, IGOR)
    assert [sector["slug"] for sector in igor["sectors"]] == ["juridico"]
    assert igor["sectors"][0]["estimated_gross_label"] == "US$ 0,014 estimado"


def test_manager_of_a_sector_without_use_reads_zero_and_the_empty_notice(tmp_path):
    client, store = _client(tmp_path)
    _seed(store)
    igor = _uso(client, IGOR)
    juridico = igor["sectors"][0]
    assert juridico["estimated_gross_label"] == "US$ 0,00 estimado"
    assert juridico["notice"] == "nenhum uso neste mês"


def test_rate_puts_reais_under_sector_and_person_savings(tmp_path, monkeypatch):
    monkeypatch.setenv("SWITCH_USD_BRL", "5,50")
    client, store = _client(tmp_path)
    _seed(store)
    financeiro = _sector(_uso(client, ADMIN), "financeiro")
    assert financeiro["estimated_gross_brl_label"] == "R$ 0,11"
    assert financeiro["estimated_numero_brl_label"] == "R$ 0,077"
    assert financeiro["estimated_simples_brl_label"] == "R$ 0,033"
    assert _person(financeiro, ANA)["estimated_gross_brl_label"] == "R$ 0,033"
    assert _person(financeiro, BRUNO)["estimated_gross_brl_label"] == "R$ 0,077"


def test_without_rate_sector_and_person_stay_in_dollars(tmp_path):
    client, store = _client(tmp_path)
    _seed(store)
    financeiro = _sector(_uso(client, ADMIN), "financeiro")
    assert not [key for key in financeiro if key.startswith("estimated_") and "_brl" in key]
    assert not [key for key in _person(financeiro, ANA) if "_brl" in key]


def test_collaborator_still_gets_no_savings(tmp_path, monkeypatch):
    monkeypatch.setenv("SWITCH_USD_BRL", "5,50")
    client, store = _client(tmp_path)
    _seed(store)
    response = como(client, ANA).get("/api/uso", params=MONTH)
    body = response.json()
    assert "sectors" not in body
    assert not [key for key in body["person"] if key.startswith("estimated_")]
    assert "estimated_" not in response.text
