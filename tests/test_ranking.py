"""R3b, S5: o ranking por rota e motivo em GET /api/uso/ranking (critérios 38 a 41, porta 8).

O relógio da suíte está parado em 30/11/2026 (`tests/conftest.py`).
"""

from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from switch.api import create_app
from switch.avatar import avatar
from tests.sessao import como

ADMIN = "admin@empresa.ficticia"
ANA = "ana@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"
CARLA = "carla@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
CPF_MSG = "havia CPF na mensagem"
CURTO = "pedido curto e direto"


class _Gateway:
    def complete(self, model_id, messages):
        return "resposta", 1, 1


@pytest.fixture
def ctx(tmp_path, monkeypatch):
    monkeypatch.delenv("SWITCH_USD_BRL", raising=False)
    app = create_app(db_path=tmp_path / "switch.db", gateway=_Gateway(), api_key="k")
    return TestClient(app), app.state.store


def _turnos(store, email, n, *, route="simples", reason=CURTO, day=10, kind="turn"):
    user = store.user_by_email(email)
    for i in range(n):
        store.add_event(
            user_id=user["id"],
            sector_id=store.sector_by_slug(user["sector_slug"])["id"],
            event_type=kind,
            route=route,
            route_reason=reason,
            model_id="cheap-gemini",
            prompt_tokens=10 if kind == "turn" else 0,
            completion_tokens=5 if kind == "turn" else 0,
            cost_usd=0.0,
            at=datetime(2026, 11, day, 9, i),
        )


def _ranking(client, email=ADMIN, **params):
    response = como(client, email).get("/api/uso/ranking", params=params)
    assert response.status_code == 200, response.text
    return response.json()


def _emails(body):
    return [l["pessoa"]["email"] for l in body["linhas"]]


# ---------------------------------------------------------------- critério 38


def test_only_turns_count_and_one_line_per_person_with_a_turn(ctx):
    client, store = ctx
    _turnos(store, ANA, 2)
    _turnos(store, BRUNO, 3, kind="blocked_by_limit", route="forte")
    body = _ranking(client)
    assert _emails(body) == [ANA]
    assert body["linhas"][0]["total"] == 2


def test_month_filter(ctx):
    client, store = ctx
    _turnos(store, ANA, 2)
    assert _ranking(client, month="2026-10")["vazio"] is True
    assert _ranking(client, month="2026-11")["vazio"] is False


def test_bad_month_is_422(ctx):
    client, _ = ctx
    assert como(client, ADMIN).get("/api/uso/ranking", params={"month": "novembro"}).status_code == 422


def test_without_session_is_401(ctx):
    client, _ = ctx
    assert client.get("/api/uso/ranking").status_code == 401


def test_body_has_the_month_selector_fields(ctx):
    client, _ = ctx
    body = _ranking(client, month="2026-11")
    assert set(body) == {"vazio", "linhas", "meses", "mes_titulo"}
    assert body["mes_titulo"] == "Novembro de 2026, mês corrente"
    assert body["vazio"] is True and body["linhas"] == []


# ---------------------------------------------------------------- critério 39


def test_order_by_total_then_name_and_tied_people_get_consecutive_positions(ctx):
    client, store = ctx
    _turnos(store, ANA, 5)
    _turnos(store, BRUNO, 5)
    _turnos(store, CARLA, 9)
    body = _ranking(client)
    assert _emails(body) == [CARLA, ANA, BRUNO]
    assert [l["posicao"] for l in body["linhas"]] == [1, 2, 3]


def test_tie_with_the_same_name_falls_back_to_email():
    from switch.ranking import build

    eventos = [
        {"event_type": "turn", "route": "simples", "route_reason": CURTO, "user_id": 2, "user_name": "Ana", "user_email": "b@x", "created_at": "2026-11-10T09:00:00"},
        {"event_type": "turn", "route": "simples", "route_reason": CURTO, "user_id": 1, "user_name": "Ana", "user_email": "a@x", "created_at": "2026-11-10T09:00:00"},
    ]
    body = build(eventos, colaborador=False)
    assert [l["pessoa"]["email"] for l in body["linhas"]] == ["a@x", "b@x"]


# ---------------------------------------------------------------- critério 40


def test_reasons_with_route_and_total_add_up_to_the_total(ctx):
    client, store = ctx
    _turnos(store, ANA, 3, route="numero", reason=CPF_MSG)
    _turnos(store, ANA, 2, route="simples", reason=CURTO, day=11)
    linha = _ranking(client)["linhas"][0]
    assert linha["total"] == 5
    assert linha["rotas"] == {"numero": 3, "simples": 2, "forte": 0}
    assert linha["motivos"] == [
        {"motivo": CPF_MSG, "rota": "numero", "rota_nome": "número", "total": 3},
        {"motivo": CURTO, "rota": "simples", "rota_nome": "simples", "total": 2},
    ]
    assert sum(m["total"] for m in linha["motivos"]) == linha["total"]


def test_no_conversation_text_in_a_line(ctx):
    client, store = ctx
    _turnos(store, ANA, 1)
    linha = _ranking(client)["linhas"][0]
    assert set(linha) == {"posicao", "pessoa", "setor", "total", "rotas", "motivos"}
    assert set(linha["pessoa"]) == {"nome", "email", "avatar"}
    assert all(set(m) == {"motivo", "rota", "rota_nome", "total"} for m in linha["motivos"])


# ---------------------------------------------------------------- critério 41


def test_collaborator_gets_only_her_line_without_position(ctx):
    client, store = ctx
    _turnos(store, ANA, 2)
    _turnos(store, BRUNO, 5)
    body = _ranking(client, ANA)
    assert _emails(body) == [ANA]
    assert body["linhas"][0]["posicao"] is None


def test_manager_gets_the_people_with_turns_in_his_sector(ctx):
    client, store = ctx
    setor = store.user_by_email(HELENA)["sector_slug"]
    pessoas = {ANA: 2, BRUNO: 3, CARLA: 4}
    for email, n in pessoas.items():
        _turnos(store, email, n)
    esperado = [e for e in (CARLA, BRUNO, ANA) if store.user_by_email(e)["sector_slug"] == setor]
    fora = [e for e in pessoas if store.user_by_email(e)["sector_slug"] != setor]
    assert esperado and fora, "o elenco precisa de gente dentro e fora do setor da gestora"
    body = _ranking(client, HELENA)
    assert _emails(body) == esperado
    assert [l["posicao"] for l in body["linhas"]] == list(range(1, len(esperado) + 1))


def test_manager_counts_only_the_turns_recorded_in_his_sector(ctx):
    client, store = ctx
    gestora = store.user_by_email(HELENA)
    de_fora = next(e for e in (ANA, BRUNO, CARLA) if store.user_by_email(e)["sector_slug"] != gestora["sector_slug"])
    user = store.user_by_email(de_fora)
    # Um turno gravado no setor da gestora (a pessoa estava lá) e dois no setor dela de hoje.
    store.add_event(
        user_id=user["id"], sector_id=store.sector_by_slug(gestora["sector_slug"])["id"], event_type="turn", route="simples",
        route_reason=CURTO, model_id="cheap-gemini", prompt_tokens=1, completion_tokens=1, cost_usd=0.0, at=datetime(2026, 11, 5, 9),
    )
    _turnos(store, de_fora, 2)
    linha = next(l for l in _ranking(client, HELENA)["linhas"] if l["pessoa"]["email"] == de_fora)
    assert linha["total"] == 1
    assert next(l for l in _ranking(client)["linhas"] if l["pessoa"]["email"] == de_fora)["total"] == 3


def test_admin_gets_the_company(ctx):
    client, store = ctx
    for email in (ANA, BRUNO, CARLA, HELENA):
        _turnos(store, email, 1)
    assert sorted(_emails(_ranking(client))) == sorted([ANA, BRUNO, CARLA, HELENA])


# ---------------------------------------------------------------- critério 42, depois do rebase sobre a R3a


def test_each_line_carries_the_avatar_of_the_person(ctx):
    client, store = ctx
    _turnos(store, ANA, 1)
    ana = store.user_by_email(ANA)
    store.set_avatar_color(ana["id"], "ardosia")
    _turnos(store, BRUNO, 1)
    linhas = {l["pessoa"]["email"]: l["pessoa"]["avatar"] for l in _ranking(client)["linhas"]}
    assert linhas[ANA] == avatar(ANA, "ardosia")
    assert linhas[BRUNO] == avatar(BRUNO, None)
    assert set(linhas[ANA]) == {"semente", "cor", "imagem"}
