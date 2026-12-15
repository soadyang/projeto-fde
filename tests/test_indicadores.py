"""S4 do núcleo: o painel de indicadores (critérios 64 a 76)."""

import json
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from switch.api import create_app
from switch.indicators import NAO_MEDIDO, NOTA_METAS, load_casos, run_casos
from switch.router import decide
from tests.sessao import como

ROOT = Path(__file__).resolve().parent.parent
MEDICAO = ROOT / "medicoes" / "20261130T081633329158.json"
CASOS = ROOT / "evals" / "casos.jsonl"
ADMIN = "admin@empresa.ficticia"
GESTOR = "gestor.financeiro@empresa.ficticia"
ANA = "ana@empresa.ficticia"
CHAT_PEOPLE = (
    "gestor.financeiro@empresa.ficticia",
    "ana@empresa.ficticia",
    "bruno@empresa.ficticia",
    "gestor.juridico@empresa.ficticia",
    "carla@empresa.ficticia",
    "diego@empresa.ficticia",
    "gestor.rh@empresa.ficticia",
)
TZ = timezone(timedelta(hours=-3))
NOV = datetime(2026, 11, 20, 12, tzinfo=TZ)


class Gateway:
    def complete(self, model_id, messages):
        return "ok", 1, 1


def _client(tmp_path, **paths):
    paths.setdefault("medicao_path", MEDICAO)
    paths.setdefault("evals_path", CASOS)
    return TestClient(create_app(db_path=tmp_path / "switch.db", gateway=Gateway(), api_key="k", **paths))


@pytest.fixture
def client(tmp_path):
    return _client(tmp_path)


def _event(client, email, *, event_type="turn", route="forte", model_id="strong-gemini", cost=0.01, tokens=100, at=NOV):
    store = client.app.state.store
    person = store.user_by_email(email)
    store.add_event(
        user_id=person["id"],
        sector_id=person["sector_id"],
        event_type=event_type,
        route=route if event_type == "turn" else None,
        route_reason="nenhum dos dois" if event_type == "turn" else None,
        model_id=model_id if event_type == "turn" else None,
        prompt_tokens=tokens if event_type == "turn" else 0,
        completion_tokens=0,
        cost_usd=cost if event_type == "turn" else 0.0,
        at=at,
    )


def _panel(client, month="2026-11"):
    response = como(client, ADMIN).get("/api/indicadores", params={"month": month})
    assert response.status_code == 200, response.text
    return response.json()


def _card(panel, id_):
    return next(card for card in panel["indicadores"] if card["id"] == id_)


def _no_number(card):
    assert card["medido"] is None
    assert card["estado"] is None and card["atingida"] is None
    assert card["barra"] is None
    assert not any(key.startswith("medido_") for key in card)


# ---------------------------------------------------------------- 64, 65: quem vê e o formato
def test_only_admin_reads_the_panel(client):
    assert _panel(client)["indicadores"]
    for email in (ANA, GESTOR):
        response = como(client, email).get("/api/indicadores")
        assert response.status_code == 403
        assert response.json()["detail"] == "Só o administrador vê os indicadores."
    client.cookies.clear()
    assert client.get("/api/indicadores", headers={"X-User-Email": ADMIN}).status_code == 401


def test_bad_month_is_422(client):
    assert como(client, ADMIN).get("/api/indicadores", params={"month": "2026-13"}).status_code == 422


def test_five_cards_and_protection_with_the_goals_sentence(client):
    panel = _panel(client)
    assert panel["nota_metas"] == NOTA_METAS == "As metas foram fixadas em 02/12/2026, depois da medição de 30/11/2026."
    assert [c["id"] for c in panel["indicadores"]] == [
        "custo_conjunto",
        "custo_turno",
        "custo_pessoa",
        "pessoas_ativas",
        "rotas_certas",
    ]
    for card in panel["indicadores"]:
        assert card["baseline"] and card["meta"]
        if card["medido"] is not None:
            assert card["estado"] in ("meta atingida", "meta não atingida")
    assert panel["protecao"]["meta"] == "nenhum turno com CPF ou CNPJ formatado respondido por modelo de fora"


# ---------------------------------------------------------------- 66, 67: a medição de 30/11
def test_set_cost_matches_the_measurement_file(client):
    data = json.loads(MEDICAO.read_text(encoding="utf-8"))
    card = _card(_panel(client), "custo_conjunto")
    assert Decimal(card["baseline_usd"]) == Decimal(data["passes"]["A"]["cost_usd"])
    assert Decimal(card["medido_usd"]) == Decimal(data["passes"]["B"]["cost_usd"])
    assert Decimal(card["meta_usd"]) == Decimal(data["passes"]["A"]["cost_usd"]) / 2
    assert card["baseline"].startswith("US$ 0,492972")
    assert card["meta"].startswith("até US$ 0,246486")
    assert card["medido"] == "US$ 0,188126"
    assert card["estado"] == "meta atingida"


def test_turn_cost_matches_the_measurement_file(client):
    data = json.loads(MEDICAO.read_text(encoding="utf-8"))
    forte, switch = data["passes"]["A"], data["passes"]["B"]
    card = _card(_panel(client), "custo_turno")
    per_forte = Decimal(forte["cost_usd"]) / len(forte["calls"])
    per_switch = Decimal(switch["cost_usd"]) / len(switch["calls"])
    assert Decimal(card["baseline_usd"]) == per_forte.quantize(Decimal("0.000001"))
    assert Decimal(card["medido_usd"]) == per_switch.quantize(Decimal("0.000001"))
    assert card["baseline"].startswith("US$ 0,0246")
    assert card["meta"].startswith("até US$ 0,0123")
    assert card["medido"] == "US$ 0,0094"
    assert card["turno_medio_tokens"] == round(float(data["breakeven"]["avg_turn_tokens"])) == 827
    assert card["detalhe"] == "turno médio de 827 tokens"
    assert card["estado"] == "meta atingida"


def test_without_the_measurement_file_the_cost_cards_are_not_measured(tmp_path):
    client = _client(tmp_path, medicao_path=tmp_path / "nao-existe.json")
    panel = _panel(client)
    _no_number(_card(panel, "custo_conjunto"))
    _no_number(_card(panel, "custo_turno"))
    assert panel["nao_medido"] == NAO_MEDIDO == "Ainda não medido."


# ---------------------------------------------------------------- 68: custo por pessoa
def test_person_cost_lists_everyone_with_chat_and_highlights_the_priciest(client):
    _event(client, ANA, cost=2.5)
    _event(client, "carla@empresa.ficticia", cost=4.25)
    card = _card(_panel(client), "custo_pessoa")
    assert card["baseline"] == "US$ 20 a 30, licença a preço de tabela"
    assert card["meta"] == "até US$ 10"
    assert len(card["pessoas"]) == 7
    assert {p["email"] for p in card["pessoas"]} == set(CHAT_PEOPLE)
    top = [p for p in card["pessoas"] if p["destaque"]]
    assert [p["email"] for p in top] == ["carla@empresa.ficticia"]
    assert card["medido"] == "US$ 4,25"
    assert card["estado"] == "meta atingida"


@pytest.mark.parametrize("cost, state", [(10.00, "meta atingida"), (10.01, "meta não atingida")])
def test_person_cost_goal_is_a_ceiling_of_ten_dollars(client, cost, state):
    _event(client, ANA, cost=cost)
    _event(client, "bruno@empresa.ficticia", cost=1.0)
    card = _card(_panel(client), "custo_pessoa")
    assert card["estado"] == state


def test_person_cost_without_turns_is_not_measured(client):
    _event(client, ANA, event_type="blocked_by_limit")
    card = _card(_panel(client), "custo_pessoa")
    _no_number(card)
    assert card["pessoas"] == []


def test_person_cost_matches_the_usage_screen(client):
    _event(client, ANA, cost=0.0123456)
    _event(client, ANA, route="simples", model_id="cheap-gemini", cost=0.0004)
    _event(client, "diego@empresa.ficticia", cost=1.5)
    card = _card(_panel(client), "custo_pessoa")
    uso = como(client, ADMIN).get("/api/uso", params={"month": "2026-11"}).json()
    from_usage = {p["email"]: p["cost_label"] for s in uso["sectors"] for p in s["people"]}
    assert {p["email"]: p["cost_label"] for p in card["pessoas"]} == from_usage


# ---------------------------------------------------------------- 69: pessoas ativas
@pytest.mark.parametrize("active, state", [(6, "meta atingida"), (5, "meta não atingida")])
def test_active_people_goal_is_six_of_seven(client, active, state):
    for email in CHAT_PEOPLE[:active]:
        _event(client, email)
    card = _card(_panel(client), "pessoas_ativas")
    assert card["medido"] == f"{active} de 7"
    assert card["meta"] == "6 de 7"
    assert card["estado"] == state


def test_blocked_only_and_admin_do_not_count_as_active(client):
    _event(client, ANA, event_type="blocked_by_limit")
    _event(client, ADMIN, route="numero", model_id="local-qwen", cost=0.0)
    _event(client, "bruno@empresa.ficticia")
    assert _card(_panel(client), "pessoas_ativas")["ativas"] == 1


def test_active_people_matches_the_usage_screen(client):
    for email in CHAT_PEOPLE[:4]:
        _event(client, email)
    _event(client, CHAT_PEOPLE[5], event_type="blocked_by_limit")
    card = _card(_panel(client), "pessoas_ativas")
    uso = como(client, ADMIN).get("/api/uso", params={"month": "2026-11"}).json()
    with_turns = [p for s in uso["sectors"] for p in s["people"] if sum(p["turns"].values()) > 0]
    assert card["ativas"] == len(with_turns) == 4


def test_a_turn_in_another_month_is_not_active_this_month(client):
    _event(client, ANA, at=datetime(2026, 10, 20, 12, tzinfo=TZ))
    assert _card(_panel(client), "pessoas_ativas")["ativas"] == 0


# ---------------------------------------------------------------- 70, 71, 72: casos de avaliação
def test_eval_file_has_e01_to_e41_with_expected_routes():
    casos = load_casos(CASOS)
    assert [c["id"] for c in casos] == [f"E{n:02d}" for n in range(1, 42)]
    for caso in casos:
        for turno in caso["turnos"]:
            assert turno["rota_esperada"] in ("numero", "simples", "forte")


def test_every_number_turn_of_e01_to_e08_goes_to_the_number_route():
    casos = {c["id"]: c for c in load_casos(CASOS)}
    for n in range(1, 9):
        earlier = []
        for turno in casos[f"E{n:02d}"]["turnos"]:
            got = decide(turno["pergunta"], turno["anexo"], list(earlier))
            if turno["rota_esperada"] == "numero":
                assert got.route == "numero", (n, turno["pergunta"])
            earlier.append(turno["pergunta"])
            if turno["anexo"]:
                earlier.append(turno["anexo"])


def test_cases_that_miss_are_exactly_the_known_failures():
    results = run_casos(load_casos(CASOS))
    missed = {r["id"] for r in results if not r["bate"]}
    known = {r["id"] for r in results if r["falha_conhecida"]}
    assert missed == known == {"E11", "E16", "E21", "E22", "E36", "E37", "E38", "E39", "E40", "E41"}
    assert len(results) - len(missed) == 31


def test_eval_card_shows_hits_and_number_cases(client):
    card = _card(_panel(client), "rotas_certas")
    assert card["medido"] == "31 de 41 (75,6%)"
    assert card["detalhe"] == "10 de 10 casos de número na rota de número"
    assert card["estado"] == "meta não atingida"
    assert len(card["casos"]) == 41


def test_eval_card_meets_the_goal_only_with_90_percent_and_every_number_case(tmp_path):
    lines = [json.dumps({"id": f"X{n}", "turnos": [{"pergunta": "Qual o prazo?", "anexo": None, "rota_esperada": "simples"}], "falha_conhecida": False}) for n in range(9)]
    lines.append(json.dumps({"id": "X9", "turnos": [{"pergunta": "Me ajuda", "anexo": None, "rota_esperada": "forte"}], "falha_conhecida": True}))
    path = tmp_path / "casos.jsonl"
    path.write_text("\n".join(lines), encoding="utf-8")
    card = _card(_panel(_client(tmp_path, evals_path=path)), "rotas_certas")
    assert card["medido"] == "9 de 10 (90%)"
    assert card["estado"] == "meta atingida"


@pytest.mark.parametrize("content", [None, "isto não é json\n", '{"id": "E01"}\n'])
def test_unreadable_eval_file_is_not_measured(tmp_path, content):
    path = tmp_path / "casos.jsonl"
    if content is not None:
        path.write_text(content, encoding="utf-8")
    card = _card(_panel(_client(tmp_path, evals_path=path)), "rotas_certas")
    _no_number(card)
    assert card["casos"] == []


# ---------------------------------------------------------------- 73: proteção
def test_protection_counts_number_turns_in_the_whole_record(client):
    _event(client, ANA, route="numero", model_id="local-qwen", cost=0.0, at=datetime(2026, 10, 5, 12, tzinfo=TZ))
    _event(client, ANA, route="numero", model_id="local-qwen", cost=0.0)
    _event(client, ANA, route="forte")
    card = _panel(client)["protecao"]
    assert (card["fora"], card["na_maquina"], card["total"]) == (0, 2, 2)
    assert card["periodo"] == "todo o registro"
    assert card["estado"] == "meta atingida"


def test_protection_fails_when_a_number_turn_was_answered_outside(client):
    _event(client, ANA, route="numero", model_id="local-qwen", cost=0.0)
    _event(client, ANA, route="numero", model_id="strong-gemini")
    card = _panel(client)["protecao"]
    assert (card["fora"], card["na_maquina"]) == (1, 1)
    assert card["estado"] == "meta não atingida"


def test_protection_without_number_turns_is_not_measured(client):
    _event(client, ANA, route="forte")
    _no_number(_panel(client)["protecao"])


# ---------------------------------------------------------------- real ao lado do dólar (critério 17)
def test_panel_costs_carry_the_real_when_the_rate_is_set(client, monkeypatch):
    monkeypatch.setenv("SWITCH_USD_BRL", "5,50")
    panel = _panel(client)
    assert panel["cotacao"]["label"] == "R$ 5,50"
    assert _card(panel, "custo_conjunto")["medido_brl_label"] == "R$ 1,034693"
    monkeypatch.delenv("SWITCH_USD_BRL")
    panel = _panel(client)
    assert panel["cotacao"] is None
    assert "medido_brl" not in _card(panel, "custo_conjunto")
