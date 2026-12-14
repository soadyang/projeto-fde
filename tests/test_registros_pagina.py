"""Plano `pontos-abertos-20261214`, S1: `GET /api/registros` com `page` (critérios 1 a 8; porta 1).

Dois bancos: um temporário, com eventos semeados e trocas de pessoa, para as regras finas; e a cópia
do banco de exemplo gerado com a data da suíte (30/11/2026), para o volume de um mês inteiro.
"""

from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from switch import usage
from switch.api import create_app
from switch.store import Store
from tests.sessao import como

ADMIN = "admin@empresa.ficticia"
ANA = "ana@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
IGOR = "gestor.juridico@empresa.ficticia"
TZ = timezone(timedelta(hours=-3))
EX_ADMIN = "renata.campos@empresa.ficticia"
EX_GESTOR = "otavio.reis@empresa.ficticia"
EX_COLAB = "larissa.duarte@empresa.ficticia"
INVALIDA = {"detail": "Página inválida."}


class _Gateway:
    def complete(self, model_id, messages):  # pragma: no cover - nada aqui chama modelo
        raise AssertionError("o registro não chama modelo")


@pytest.fixture
def semeado(tmp_path, monkeypatch):
    """70 eventos de novembro em três pessoas e três setores, mais três trocas da administradora."""
    monkeypatch.delenv("SWITCH_USD_BRL", raising=False)
    app = create_app(db_path=tmp_path / "switch.db", gateway=_Gateway(), api_key="k")
    store = app.state.store
    rotas = ("numero", "simples", "forte")
    for n in range(70):
        email = (ANA, BRUNO, IGOR)[n % 3]
        user = store.user_by_email(email)
        sector = store.sector_by_slug(user["sector_slug"])
        kind = "blocked_by_limit" if n % 11 == 5 else "turn"
        route = rotas[n % 3]
        store.add_event(
            user_id=user["id"],
            sector_id=sector["id"],
            event_type=kind,
            route=route,
            route_reason="pedido curto e direto" if kind == "turn" else "",
            model_id="local-qwen" if kind == "turn" else None,
            prompt_tokens=10 + n if kind == "turn" else 0,
            completion_tokens=5 if kind == "turn" else 0,
            cost_usd=0.001 * (n + 1) if kind == "turn" and route == "forte" else 0,
            at=datetime(2026, 11, 1 + n % 28, 8 + n % 10, n % 60, tzinfo=TZ),
        )
    admin = store.user_by_email(ADMIN)
    for email in (ANA, BRUNO, HELENA):
        store.record_swap(admin["id"], store.user_by_email(email)["id"])
    return TestClient(app)


def _get(client, email, **params):
    return como(client, email).get("/api/registros", params={"month": "2026-11", **params})


def _ok(client, email, **params):
    response = _get(client, email, **params)
    assert response.status_code == 200, response.text
    return response.json()


def _todas(client, email, **params):
    """As páginas de 1 até a primeira vazia, uma depois da outra."""
    linhas, n = [], 1
    while True:
        assert n <= 20, "a página depois da última tem de vir vazia"
        body = _ok(client, email, page=n, **params)
        if not body["events"]:
            return linhas, body
        linhas += body["events"]
        n += 1


# ---------------------------------------------------------------- critério 1


def test_a_page_is_20_rows_in_todays_order_with_page_size_and_total(semeado):
    inteiro = _ok(semeado, ADMIN)
    assert len(inteiro["events"]) == 73  # 70 eventos e 3 trocas
    primeira = _ok(semeado, ADMIN, page=1)
    assert [e["id"] for e in primeira["events"]] == [e["id"] for e in inteiro["events"][:20]]
    assert (primeira["page"], primeira["page_size"], primeira["total"]) == (1, 20, 73)
    assert primeira["total"] == primeira["summary"]["total"]
    ultima = _ok(semeado, ADMIN, page=4)
    assert [e["id"] for e in ultima["events"]] == [e["id"] for e in inteiro["events"][60:]]
    assert len(ultima["events"]) == 13 and ultima["page"] == 4
    depois = _ok(semeado, ADMIN, page=5)
    assert depois["events"] == [] and depois["total"] == 73 and depois["page"] == 5


def test_the_pages_one_after_the_other_are_the_list_without_page_with_the_swaps_in_place(semeado):
    inteiro = _ok(semeado, ADMIN)
    linhas, _ = _todas(semeado, ADMIN)
    assert [e["id"] for e in linhas] == [e["id"] for e in inteiro["events"]]
    trocas = [e["id"] for e in linhas if str(e["id"]).startswith("troca-")]
    assert len(trocas) == 3


# ---------------------------------------------------------------- critério 2


def test_without_page_the_body_has_no_new_key(semeado):
    body = _ok(semeado, ADMIN)
    assert not {"page", "page_size", "total", "totais"} & set(body)


# ---------------------------------------------------------------- critério 3


@pytest.mark.parametrize("page", ["0", "-1", "abc", "1.5", "", " 1", "1e2"])
def test_page_that_is_not_an_integer_from_1_is_422(semeado, page):
    response = _get(semeado, ADMIN, page=page)
    assert response.status_code == 422
    assert response.json() == INVALIDA


def test_page_1_is_200(semeado):
    assert _get(semeado, ADMIN, page="1").status_code == 200


# ---------------------------------------------------------------- critério 4


def test_total_counts_after_the_cuts_and_por_dia_is_of_the_whole_filtered_list(semeado):
    inteiro = _ok(semeado, ADMIN)
    fortes = [e for e in inteiro["events"] if e["route"] == "forte"]
    assert len(fortes) > 20
    body = _ok(semeado, ADMIN, route="forte", page=2)
    assert all(e["route"] == "forte" for e in body["events"])
    assert [e["id"] for e in body["events"]] == [e["id"] for e in fortes[20:40]]
    assert body["total"] == len(fortes)
    assert body["summary"] == inteiro["summary"] and body["empty"] is False
    assert sum(p["total"] for p in body["por_dia"]) == body["total"]
    assert body["por_dia"] == _ok(semeado, ADMIN, route="forte")["por_dia"]


def test_total_follows_type_model_and_person(semeado):
    for params in ({"event_type": "blocked_by_limit"}, {"modelo": "local-qwen"}, {"pessoa": "ana"}):
        sem = _ok(semeado, ADMIN, **params)
        com = _ok(semeado, ADMIN, page=1, **params)
        assert com["total"] == len(sem["events"]), params
        assert com["summary"] == sem["summary"], params


# ---------------------------------------------------------------- critério 5


def _turnos(body):
    return sum(body["totais"]["turns"].values())


def test_totais_have_the_shape_of_company_and_sum_the_turns_of_summary(semeado):
    body = _ok(semeado, ADMIN, page=1)
    totais = body["totais"]
    assert set(totais) == {"tokens", "cost_usd", "cost_label", "turns"}
    assert set(totais["turns"]) == {"numero", "simples", "forte"}
    assert _turnos(body) == body["summary"]["turn"]
    inteiro = _ok(semeado, ADMIN)
    turnos = [e for e in inteiro["events"] if e["event_type"] == "turn"]
    assert totais["tokens"] == sum(e["total_tokens"] for e in turnos)
    assert Decimal(totais["cost_usd"]) == sum(Decimal(e["cost_usd"]) for e in turnos)
    assert totais["cost_label"] == usage.format_usd(Decimal(totais["cost_usd"]))


def test_type_route_and_model_do_not_change_totais_but_the_person_does(semeado):
    base = _ok(semeado, ADMIN, page=1)["totais"]
    assert _ok(semeado, ADMIN, page=1, route="forte")["totais"] == base
    assert _ok(semeado, ADMIN, page=1, event_type="blocked_by_limit")["totais"] == base
    assert _ok(semeado, ADMIN, page=1, modelo="strong-gemini")["totais"] == base
    ana = _ok(semeado, ADMIN, page=1, pessoa="ana")
    ana_turnos = [e for e in _ok(semeado, ADMIN, pessoa="ana")["events"] if e["event_type"] == "turn"]
    assert _turnos(ana) == len(ana_turnos) == ana["summary"]["turn"]
    assert _turnos(ana) < _turnos({"totais": base})


def test_totais_of_the_colaborador_are_only_hers(semeado):
    body = _ok(semeado, ANA, page=1)
    proprios = [e for e in _ok(semeado, ANA)["events"] if e["event_type"] == "turn"]
    assert _turnos(body) == len(proprios) == body["summary"]["turn"]
    assert Decimal(body["totais"]["cost_usd"]) == sum(Decimal(e["cost_usd"]) for e in proprios)


def test_totais_carry_the_real_when_there_is_a_rate(semeado, monkeypatch):
    monkeypatch.setenv("SWITCH_USD_BRL", "5.00")
    totais = _ok(semeado, ADMIN, page=1)["totais"]
    assert Decimal(totais["cost_brl"]) == Decimal(totais["cost_usd"]) * 5
    assert totais["cost_brl_label"].startswith("R$")


# ---------------------------------------------------------------- critério 7


@pytest.mark.parametrize("email", [HELENA, ANA])
def test_the_pages_of_gestor_and_colaborador_stay_in_their_reach_without_swaps(semeado, email):
    inteiro = _ok(semeado, email)
    linhas, ultima = _todas(semeado, email)
    assert [e["id"] for e in linhas] == [e["id"] for e in inteiro["events"]]
    assert ultima["total"] == len(inteiro["events"])
    assert not any(e["event_type"] == "person_swap" for e in linhas)
    if email == ANA:
        assert {e["email"] for e in linhas} == {ANA}
    else:
        assert {e["sector"] for e in linhas} <= {"Financeiro"}


# ---------------------------------------------------------------- critérios 1, 4, 6 e 8 no banco de exemplo


@pytest.fixture
def cliente(exemplo_copia, monkeypatch):
    monkeypatch.setenv("SWITCH_EXEMPLO", "1")
    monkeypatch.delenv("SWITCH_USD_BRL", raising=False)
    return TestClient(create_app(db_path=exemplo_copia, gateway=None, api_key="k"))


def test_a_whole_month_of_the_example_in_pages(cliente):
    body = _ok(cliente, EX_ADMIN, page=1)
    assert len(body["events"]) == 20 and body["total"] == body["summary"]["total"] > 1000
    ultima_n = -(-body["total"] // 20)
    ultima = _ok(cliente, EX_ADMIN, page=ultima_n)
    assert len(ultima["events"]) == body["total"] - (ultima_n - 1) * 20
    depois = _ok(cliente, EX_ADMIN, page=ultima_n + 1)
    assert depois["events"] == [] and depois["total"] == body["total"]


def test_route_forte_page_2_of_the_example(cliente):
    body = _ok(cliente, EX_ADMIN, route="forte", page=2)
    assert len(body["events"]) == 20 and all(e["route"] == "forte" for e in body["events"])
    assert sum(p["total"] for p in body["por_dia"] if p["tipo"] == "turn") == body["totais"]["turns"]["forte"]
    assert sum(p["total"] for p in body["por_dia"]) == body["total"]
    sem = _ok(cliente, EX_ADMIN, page=1)
    assert body["summary"] == sem["summary"] and body["totais"] == sem["totais"]


@pytest.mark.parametrize("mes", ["2026-11", "2026-10", "2025-12"])
def test_usage_records_with_page_and_indicators_agree(cliente, mes):
    admin = como(cliente, EX_ADMIN)
    uso = admin.get("/api/uso", params={"month": mes}).json()
    registros = admin.get("/api/registros", params={"month": mes, "page": 1}).json()
    indicadores = admin.get("/api/indicadores", params={"month": mes}).json()
    custo_pessoa = next(c for c in indicadores["indicadores"] if c["id"] == "custo_pessoa")
    custo_indicadores = sum(Decimal(p["cost_usd"]) for p in custo_pessoa["pessoas"])
    assert Decimal(registros["totais"]["cost_usd"]) == Decimal(uso["company"]["cost_usd"]) == custo_indicadores
    assert registros["totais"]["turns"] == uso["company"]["turns"]


def test_the_cost_of_all_pages_is_totais(exemplo_copia):
    """O caso forte do critério 6, na camada da regra: as ~300 páginas de outubro, cortadas como a rota corta."""
    store = Store(exemplo_copia)
    viewer = store.user_by_email(EX_ADMIN)
    assert viewer["role"] == "admin"
    snap = usage.scope_snapshot(store.snapshot("2026-10"), viewer)
    payload = usage.report(snap["sectors"], snap["users"], snap["events"], month="2026-10", machine_monthly_usd=None)
    shown = usage.present_registros(payload, viewer, None, None, page=1)
    soma, n = Decimal("0"), 1
    while pagina := usage.pagina_registros(shown["events"], n):
        soma += sum(Decimal(e["cost_usd"]) for e in pagina if e["event_type"] == "turn")
        n += 1
    assert n - 1 == -(-shown["total"] // usage.PAGE_SIZE)
    assert soma == Decimal(shown["totais"]["cost_usd"]) > 0


def test_page_1_of_a_whole_month_is_under_100_kb(cliente):
    response = _get(cliente, EX_ADMIN, month="2026-10", page=1)
    assert response.status_code == 200
    assert len(response.content) < 100_000, len(response.content)
    inteiro = _get(cliente, EX_ADMIN, month="2026-10")
    assert len(inteiro.content) > 1_000_000


@pytest.mark.parametrize("email", [EX_GESTOR, EX_COLAB])
def test_the_example_pages_of_gestor_and_colaborador_stay_in_reach(cliente, email):
    body = _ok(cliente, email, page=1)
    assert body["events"]
    assert not any(e["event_type"] == "person_swap" for e in body["events"])
    if email == EX_COLAB:
        assert {e["email"] for e in body["events"]} == {EX_COLAB}
        assert sum(body["totais"]["turns"].values()) == body["summary"]["turn"]
    else:
        assert {e["sector"] for e in body["events"]} == {"Financeiro"}
