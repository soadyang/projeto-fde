"""Plano `pontos-abertos-20261214`, S3: `GET /api/uso` com `events=0` e as três rotas de um mês inteiro em até 2 s (critérios 28 e 30; porta 2)."""

import time
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from switch.api import create_app
from tests.sessao import como

ADMIN = "admin@empresa.ficticia"
ANA = "ana@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
TZ = timezone(timedelta(hours=-3))
EX_ADMIN = "renata.campos@empresa.ficticia"
INVALIDO = {"detail": "Valor inválido para events."}


class _Gateway:
    def complete(self, model_id, messages):  # pragma: no cover - nada aqui chama modelo
        raise AssertionError("o uso não chama modelo")


@pytest.fixture
def semeado(tmp_path, monkeypatch):
    monkeypatch.setenv("SWITCH_USD_BRL", "5.00")
    app = create_app(db_path=tmp_path / "switch.db", gateway=_Gateway(), api_key="k")
    store = app.state.store
    for n, email in enumerate((ANA, BRUNO, ANA, HELENA, BRUNO)):
        user = store.user_by_email(email)
        sector = store.sector_by_slug(user["sector_slug"])
        store.add_event(
            user_id=user["id"],
            sector_id=sector["id"],
            event_type="turn",
            route=("simples", "forte")[n % 2],
            route_reason="pedido curto e direto",
            model_id="local-qwen",
            prompt_tokens=10 + n,
            completion_tokens=5,
            cost_usd=0.002 * n,
            at=datetime(2026, 11, 3 + n, 10, tzinfo=TZ),
        )
    return TestClient(app)


def _uso(client, email, **params):
    return como(client, email).get("/api/uso", params={"month": "2026-11", **params})


@pytest.mark.parametrize("email", [ADMIN, HELENA, ANA])
def test_events_0_is_the_same_body_without_the_events_key(semeado, email):
    hoje = _uso(semeado, email).json()
    assert hoje["events"]
    sem = _uso(semeado, email, events="0")
    assert sem.status_code == 200
    esperado = {k: v for k, v in hoje.items() if k != "events"}
    assert sem.json() == esperado


@pytest.mark.parametrize("email", [ADMIN, HELENA, ANA])
def test_events_1_and_no_parameter_are_todays_body(semeado, email):
    assert _uso(semeado, email, events="1").json() == _uso(semeado, email).json()


@pytest.mark.parametrize("email", [ADMIN, HELENA, ANA])
@pytest.mark.parametrize("valor", ["2", "abc", "", "00", "-1", "true"])
def test_another_value_of_events_is_422(semeado, email, valor):
    response = _uso(semeado, email, events=valor)
    assert response.status_code == 422
    assert response.json() == INVALIDO


def test_without_session_is_still_401(semeado):
    semeado.cookies.clear()
    assert semeado.get("/api/uso", params={"events": "0"}).status_code == 401


# ---------------------------------------------------------------- no banco de exemplo


@pytest.fixture
def cliente(exemplo_copia, monkeypatch):
    monkeypatch.setenv("SWITCH_EXEMPLO", "1")
    monkeypatch.delenv("SWITCH_USD_BRL", raising=False)
    return TestClient(create_app(db_path=exemplo_copia, gateway=None, api_key="k"))


def test_a_whole_month_of_usage_without_events_is_under_100_kb(cliente):
    sem = como(cliente, EX_ADMIN).get("/api/uso", params={"month": "2026-10", "events": "0"})
    assert sem.status_code == 200
    assert len(sem.content) < 100_000, len(sem.content)
    com = como(cliente, EX_ADMIN).get("/api/uso", params={"month": "2026-10"})
    assert len(com.content) > 1_000_000


@pytest.mark.parametrize(
    "rota, params",
    [
        ("/api/registros", {"month": "2026-10", "page": "1"}),
        ("/api/uso", {"month": "2026-10", "events": "0"}),
        ("/api/indicadores", {"month": "2026-10"}),
    ],
)
def test_the_three_screens_of_a_whole_month_answer_in_under_2_seconds(cliente, rota, params):
    admin = como(cliente, EX_ADMIN)
    inicio = time.perf_counter()
    response = admin.get(rota, params=params)
    segundos = time.perf_counter() - inicio
    assert response.status_code == 200
    assert segundos < 2, segundos
