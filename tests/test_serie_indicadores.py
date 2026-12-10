"""R3b, S3: a série de "Indicadores" em GET /api/indicadores/serie (critérios 27 a 29, portas 6 e 9).

O relógio da suíte está parado em 30/11/2026, uma segunda-feira (`tests/conftest.py`).
"""

from datetime import date, datetime
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from switch import exemplo
from switch.api import create_app
from tests.sessao import como

ADMIN = "admin@empresa.ficticia"
ANA = "ana@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"
CARLA = "carla@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"


class _Gateway:
    def complete(self, model_id, messages):
        return "resposta", 1, 1


@pytest.fixture
def ctx(tmp_path, monkeypatch):
    monkeypatch.delenv("SWITCH_USD_BRL", raising=False)
    app = create_app(db_path=tmp_path / "switch.db", gateway=_Gateway(), api_key="k")
    return TestClient(app), app.state.store


def _turn(store, email, when, *, cost=0.0, route="forte", kind="turn"):
    user = store.user_by_email(email)
    store.add_event(
        user_id=user["id"],
        sector_id=store.sector_by_slug(user["sector_slug"])["id"],
        event_type=kind,
        route=route,
        route_reason="pedido longo",
        model_id="strong-model",
        prompt_tokens=10 if kind == "turn" else 0,
        completion_tokens=5 if kind == "turn" else 0,
        cost_usd=cost,
        at=when,
    )


def _serie(client, email=ADMIN, **params):
    response = como(client, email).get("/api/indicadores/serie", params=params)
    assert response.status_code == 200, response.text
    return response.json()


def _ponto(body, chave, serie):
    return next(c for c in body["custo"] if c["chave"] == chave and c["serie"] == serie)


def _ativas(body, chave):
    return next(a for a in body["ativas"] if a["chave"] == chave)


# ---------------------------------------------------------------- critério 27


def test_average_is_over_who_used_and_the_most_expensive_is_the_top(ctx):
    client, store = ctx
    _turn(store, ANA, datetime(2026, 11, 10, 9), cost=0.30)
    _turn(store, BRUNO, datetime(2026, 11, 11, 9), cost=0.10)
    _turn(store, CARLA, datetime(2026, 11, 12, 9), cost=0.20)
    body = _serie(client, periodo="mes")
    assert _ponto(body, "2026-11", "média de quem usou")["valor"] == pytest.approx(0.20)
    assert _ponto(body, "2026-11", "a mais cara")["valor"] == pytest.approx(0.30)
    assert _ativas(body, "2026-11")["ativas"] == 3


def test_a_person_is_one_person_however_many_turns(ctx):
    client, store = ctx
    _turn(store, ANA, datetime(2026, 11, 10, 9), cost=0.10)
    _turn(store, ANA, datetime(2026, 11, 20, 9), cost=0.20)
    body = _serie(client, periodo="mes")
    assert _ativas(body, "2026-11")["ativas"] == 1
    # o custo da pessoa no período é a soma dos turnos dela
    assert _ponto(body, "2026-11", "a mais cara")["valor"] == pytest.approx(0.30)
    assert _ponto(body, "2026-11", "média de quem usou")["valor"] == pytest.approx(0.30)


def test_period_without_turns_has_null_costs_and_zero_active(ctx):
    client, store = ctx
    _turn(store, ANA, datetime(2026, 11, 10, 9), cost=0.10)
    body = _serie(client, periodo="mes")
    assert _ponto(body, "2026-10", "média de quem usou")["valor"] is None
    assert _ponto(body, "2026-10", "a mais cara")["valor"] is None
    assert _ativas(body, "2026-10")["ativas"] == 0


def test_blocked_and_refused_events_are_not_use(ctx):
    client, store = ctx
    _turn(store, ANA, datetime(2026, 11, 10, 9), kind="blocked_by_limit")
    body = _serie(client, periodo="mes")
    assert _ativas(body, "2026-11")["ativas"] == 0
    assert body["vazio"] is True


def test_the_windows_are_the_same_as_uso(ctx):
    client, store = ctx
    _turn(store, ANA, datetime(2025, 3, 1, 9), cost=0.10)
    for periodo in ("dia", "semana", "mes", "ano"):
        uso = como(client, ADMIN).get("/api/uso/serie", params={"periodo": periodo}).json()
        ind = _serie(client, periodo=periodo)
        chaves_uso = list(dict.fromkeys(p["chave"] for p in uso["pontos"]))
        assert [a["chave"] for a in ind["ativas"]] == chaves_uso
        assert ind["janela"] == uso["janela"]
        # duas linhas de custo por período
        assert len(ind["custo"]) == 2 * len(chaves_uso)


def test_day_series_matches_the_month_card_on_the_day_it_happened(ctx):
    client, store = ctx
    _turn(store, ANA, datetime(2026, 11, 10, 9), cost=0.30)
    _turn(store, BRUNO, datetime(2026, 11, 10, 15), cost=0.10)
    body = _serie(client, periodo="dia", month="2026-11")
    assert _ativas(body, "2026-11-10")["ativas"] == 2
    assert _ativas(body, "2026-11-11")["ativas"] == 0
    card = como(client, ADMIN).get("/api/indicadores", params={"month": "2026-11"}).json()
    custo = next(c for c in card["indicadores"] if c["id"] == "custo_pessoa")
    mes = _serie(client, periodo="mes")
    assert Decimal(custo["medido_usd"]) == Decimal(str(_ponto(mes, "2026-11", "a mais cara")["valor"]))


def test_unknown_periodo_is_422(ctx):
    client, _ = ctx
    assert como(client, ADMIN).get("/api/indicadores/serie", params={"periodo": "hora"}).status_code == 422


def test_cost_comes_in_reais_with_rate(ctx, monkeypatch):
    client, store = ctx
    monkeypatch.setenv("SWITCH_USD_BRL", "5.00")
    _turn(store, ANA, datetime(2026, 11, 10, 9), cost=0.30)
    body = _serie(client, periodo="mes")
    assert body["medida_custo"] == "brl"
    ponto = _ponto(body, "2026-11", "a mais cara")
    assert ponto["valor"] == pytest.approx(1.50)
    assert ponto["valor_label"].startswith("R$ ")


# ---------------------------------------------------------------- critério 28


def test_total_is_everyone_with_chat_in_the_period(ctx):
    client, store = ctx
    card = como(client, ADMIN).get("/api/indicadores", params={"month": "2026-11"}).json()
    ativas_card = next(c for c in card["indicadores"] if c["id"] == "pessoas_ativas")
    body = _serie(client, periodo="mes")
    assert _ativas(body, "2026-11")["total"] == ativas_card["total"]
    com_chat = [u for u in store.snapshot("2026-11")["users"] if u["role"] != "admin"]
    assert _ativas(body, "2026-11")["total"] == len(com_chat)


def test_deactivated_person_counts_in_total_only_where_she_used(ctx):
    client, store = ctx
    _turn(store, ANA, datetime(2026, 10, 10, 9), cost=0.10)
    antes = _ativas(_serie(client, periodo="mes"), "2026-11")["total"]
    store.deactivate_person(ANA)
    body = _serie(client, periodo="mes")
    assert _ativas(body, "2026-11")["total"] == antes - 1
    assert _ativas(body, "2026-10")["total"] == antes


def test_goals_come_only_with_month_in_the_measured_product(ctx):
    client, store = ctx
    _turn(store, ANA, datetime(2026, 11, 10, 9), cost=0.30)
    mes = _serie(client, periodo="mes")
    card = como(client, ADMIN).get("/api/indicadores", params={"month": "2026-11"}).json()
    custo = next(c for c in card["indicadores"] if c["id"] == "custo_pessoa")
    assert mes["meta_custo"] is not None
    assert Decimal(str(mes["meta_custo"]["valor"])) == Decimal(custo["meta_usd"]).quantize(Decimal("0.000001"))
    assert mes["meta_ativas"] == 6
    for periodo in ("dia", "semana", "ano"):
        body = _serie(client, periodo=periodo)
        assert body["meta_custo"] is None and body["meta_ativas"] is None


def test_without_the_measurement_file_there_is_no_cost_goal(tmp_path, monkeypatch):
    monkeypatch.delenv("SWITCH_USD_BRL", raising=False)
    app = create_app(db_path=tmp_path / "s.db", gateway=_Gateway(), api_key="k", medicao_path=tmp_path / "nada.json")
    body = _serie(TestClient(app), periodo="mes")
    assert body["meta_custo"] is None
    assert body["meta_ativas"] == 6


def test_goals_never_come_in_the_example(tmp_path, monkeypatch):
    monkeypatch.setenv("SWITCH_EXEMPLO", "1")
    monkeypatch.setenv("SWITCH_DEMO", "1")
    monkeypatch.setenv("SWITCH_DEMO_PASSWORD", "senha-sintetica")
    monkeypatch.delenv("SWITCH_USD_BRL", raising=False)
    path = tmp_path / "exemplo.db"
    exemplo.gerar(path, date(2026, 11, 30))
    client = TestClient(create_app(db_path=path, gateway=_Gateway(), api_key="k"))
    body = _serie(client, "renata.campos@empresa.ficticia", periodo="mes")
    assert body["meta_custo"] is None and body["meta_ativas"] is None
    assert body["vazio"] is False


# ---------------------------------------------------------------- critério 29


@pytest.mark.parametrize("email", [ANA, HELENA])
def test_who_is_not_admin_gets_the_panel_403(ctx, email):
    client, _ = ctx
    serie = como(client, email).get("/api/indicadores/serie")
    painel = como(client, email).get("/api/indicadores")
    assert serie.status_code == 403
    assert serie.json() == painel.json()


def test_without_session_is_401(ctx):
    client, _ = ctx
    assert client.get("/api/indicadores/serie").status_code == 401


def test_empty_window_has_a_sentence_for_screen_readers(ctx):
    client, _ = ctx
    body = _serie(client, periodo="mes")
    assert body["vazio"] is True
    assert body["resumo_custo"].endswith("nenhum uso neste período.")
