"""Simulador de retorno, S1: o custo pago por uso contra o das licenças (critérios 1 a 10)."""

import json
import sqlite3
from decimal import Decimal
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from switch.api import create_app
from tests.sessao import como

ROOT = Path(__file__).resolve().parent.parent
MEDICAO = ROOT / "medicoes" / "20261130T081633329158.json"
CASOS = ROOT / "evals" / "casos.jsonl"
ADMIN = "admin@empresa.ficticia"
GESTOR = "gestor.financeiro@empresa.ficticia"
ANA = "ana@empresa.ficticia"

AVISOS = [
    "Isto é uma simulação: os valores saem das premissas informadas e nenhum foi medido na empresa.",
    "O custo da máquina não está incluído.",
    "O custo por turno vem de um conjunto de 20 perguntas, com turno médio de 827 tokens, que não passou por PDF longo.",
]
RECUSA_PESSOAS = "Informe de 1 a 100.000 pessoas."
RECUSA_LICENCA = "Informe o preço da licença em dólar, de 0,01 a 1.000,00."
RECUSA_PERGUNTAS = "Informe de 1 a 1.000 perguntas por pessoa por dia."


class Gateway:
    def complete(self, model_id, messages):  # pragma: no cover - o simulador não chama modelo
        raise AssertionError("o simulador não chama modelo")


def _client(tmp_path, medicao_path=MEDICAO):
    app = create_app(
        db_path=tmp_path / "switch.db", gateway=Gateway(), api_key="k", medicao_path=medicao_path, evals_path=CASOS
    )
    return TestClient(app)


@pytest.fixture(autouse=True)
def _no_env(monkeypatch):
    monkeypatch.delenv("SWITCH_USD_BRL", raising=False)
    monkeypatch.delenv("SWITCH_MACHINE_MONTHLY_USD", raising=False)


@pytest.fixture
def client(tmp_path):
    return _client(tmp_path)


def _sim(client, **params):
    response = como(client, ADMIN).get("/api/simulador", params=params)
    assert response.status_code == 200, response.text
    return response.json()


def _events(client) -> int:
    with sqlite3.connect(client.app.state.store.path) as con:
        return con.execute("SELECT COUNT(*) FROM usage_events").fetchone()[0]


def _medicao_file(tmp_path, switch_usd, calls=20):
    data = json.loads(MEDICAO.read_text(encoding="utf-8"))
    data["passes"]["B"]["cost_usd"] = switch_usd
    data["passes"]["B"]["calls"] = data["passes"]["B"]["calls"][:calls]
    path = tmp_path / "medicao-teste.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


# ---------------------------------------------------------------- 1: a conta
def test_initial_scenario_result(client):
    r = _sim(client, pessoas="200", licenca_usd="20", perguntas_dia="10")["resultado"]
    assert r["turnos_pessoa_mes"] == 220
    assert r["uso_pessoa_label"] == "US$ 2,07"
    assert r["uso_total_usd"] == "413.877200"
    assert r["uso_total_label"] == "US$ 413,88"
    assert r["licencas_total_usd"] == "4000.000000"
    assert r["licencas_total_label"] == "US$ 4.000,00"
    assert r["diferenca_usd"] == "3586.122800"
    assert r["diferenca_label"] == "US$ 3.586,12"
    assert r["percentual"] == 10


def test_turn_cost_is_not_rounded_before_multiplying(client):
    r = _sim(client, pessoas="200", licenca_usd="20", perguntas_dia="10")["resultado"]
    assert r["uso_total_label"] != "US$ 413,60"


def test_usage_above_licenses_gives_negative_difference(client):
    r = _sim(client, pessoas="200", licenca_usd="20", perguntas_dia="300")["resultado"]
    assert r["uso_total_label"] == "US$ 12.416,32"
    assert r["diferenca_label"] == "-US$ 8.416,32"
    assert Decimal(r["diferenca_usd"]) < 0
    assert r["percentual"] == 310


def test_each_dollar_value_has_a_two_place_label(client):
    r = _sim(client, pessoas="100000", licenca_usd="1000", perguntas_dia="1000")["resultado"]
    for key in ("uso_pessoa", "uso_total", "licencas_total", "diferenca"):
        label = r[f"{key}_label"]
        assert label.removeprefix("-").startswith("US$ ")
        assert len(label.rsplit(",", 1)[1]) == 2, label
    assert r["licencas_total_label"] == "US$ 100.000.000,00"


def test_scenario_line_and_percent_label(client):
    r = _sim(client)["resultado"]
    assert r["cenario"] == "200 pessoas, licença de US$ 20,00, 10 perguntas por dia, 22 dias no mês, US$ 0,0094 por turno"
    assert r["percentual_label"] == "10%"
    r = _sim(client, pessoas="1", licenca_usd="0,01", perguntas_dia="1.000")["resultado"]
    assert r["cenario"] == "1 pessoa, licença de US$ 0,01, 1.000 perguntas por dia, 22 dias no mês, US$ 0,0094 por turno"
    assert r["percentual_label"] == "2.069.386%"


# ---------------------------------------------------------------- 2: o mesmo custo por turno do painel
def _turn_card(client):
    panel = como(client, ADMIN).get("/api/indicadores").json()
    return next(card for card in panel["indicadores"] if card["id"] == "custo_turno")


def test_turn_cost_matches_the_panel(client):
    premissas = _sim(client)["premissas"]
    card = _turn_card(client)
    assert premissas["custo_turno_label"] == card["medido"] == "US$ 0,0094"
    assert premissas["turno_medio_tokens"] == card["turno_medio_tokens"] == 827
    assert premissas["dias_mes"] == 22
    assert premissas["custo_turno_usd"] == "0.009406"
    assert premissas["origem"] == "conjunto de 20 perguntas pelo switch, medição de 30/11/2026"


def test_turn_cost_follows_the_file(tmp_path):
    client = _client(tmp_path, medicao_path=_medicao_file(tmp_path, 0.40))
    premissas = _sim(client)["premissas"]
    assert premissas["custo_turno_label"] == _turn_card(client)["medido"] == "US$ 0,0200"
    assert _sim(client)["resultado"]["uso_total_label"] == "US$ 880,00"


# ---------------------------------------------------------------- 3: o cenário inicial
def test_no_parameters_gives_the_initial_scenario(client):
    assert _sim(client)["entrada"] == {
        "pessoas": 200,
        "licenca_usd": "20.00",
        "licenca_label": "US$ 20,00",
        "perguntas_dia": 10,
    }


def test_missing_parameters_take_the_initial_value(client):
    entrada = _sim(client, pessoas="50")["entrada"]
    assert (entrada["pessoas"], entrada["licenca_usd"], entrada["perguntas_dia"]) == (50, "20.00", 10)
    entrada = _sim(client, licenca_usd="30", perguntas_dia="5")["entrada"]
    assert (entrada["pessoas"], entrada["licenca_usd"], entrada["perguntas_dia"]) == (200, "30.00", 5)


# ---------------------------------------------------------------- 4: os avisos
def test_three_notices_in_order(client):
    assert _sim(client)["avisos"] == AVISOS
    assert _sim(client, pessoas="1", perguntas_dia="1000")["avisos"] == AVISOS


def test_third_notice_comes_from_the_file(tmp_path):
    client = _client(tmp_path, medicao_path=_medicao_file(tmp_path, 0.40, calls=10))
    avisos = _sim(client)["avisos"]
    assert avisos[2] == (
        "O custo por turno vem de um conjunto de 10 perguntas, com turno médio de 827 tokens, "
        "que não passou por PDF longo."
    )


# ---------------------------------------------------------------- 5: leitura e recusa
@pytest.mark.parametrize("raw", ["0", "-5", "abc", "1,5", "100001", "", " ", "1.5", "1.0000", "١٠"])
def test_bad_people_is_422(client, raw):
    response = como(client, ADMIN).get("/api/simulador", params={"pessoas": raw})
    assert response.status_code == 422
    assert response.json()["detail"] == RECUSA_PESSOAS
    assert response.json()["campo"] == "pessoas"
    assert "resultado" not in response.json()


@pytest.mark.parametrize(("raw", "read"), [("1.000", 1000), ("1000", 1000), ("1", 1), ("100.000", 100000)])
def test_people_read(client, raw, read):
    assert _sim(client, pessoas=raw)["entrada"]["pessoas"] == read


@pytest.mark.parametrize("raw", ["0", "-1", "abc", "1.000", "24,905", "1001", "0,00", "1.000,00", ""])
def test_bad_license_is_422(client, raw):
    response = como(client, ADMIN).get("/api/simulador", params={"licenca_usd": raw})
    assert response.status_code == 422
    assert response.json()["detail"] == RECUSA_LICENCA
    assert response.json()["campo"] == "licenca_usd"


@pytest.mark.parametrize("raw", ["24,90", "24.90", " 24,90 "])
def test_license_reads_comma_and_dot_as_decimal(client, raw):
    entrada = _sim(client, licenca_usd=raw)["entrada"]
    assert entrada["licenca_usd"] == "24.90"
    assert entrada["licenca_label"] == "US$ 24,90"


@pytest.mark.parametrize(("raw", "read"), [("0,01", "0.01"), ("1000", "1000.00"), ("1000,00", "1000.00"), ("20", "20.00")])
def test_license_range_edges(client, raw, read):
    assert _sim(client, licenca_usd=raw)["entrada"]["licenca_usd"] == read


@pytest.mark.parametrize("raw", ["0", "2,5", "1001", "-1", "abc", ""])
def test_bad_questions_is_422(client, raw):
    response = como(client, ADMIN).get("/api/simulador", params={"perguntas_dia": raw})
    assert response.status_code == 422
    assert response.json()["detail"] == RECUSA_PERGUNTAS
    assert response.json()["campo"] == "perguntas_dia"


@pytest.mark.parametrize(("raw", "read"), [("1", 1), ("1000", 1000), ("1.000", 1000)])
def test_questions_read(client, raw, read):
    assert _sim(client, perguntas_dia=raw)["entrada"]["perguntas_dia"] == read


# ---------------------------------------------------------------- 6: quem vê, e nada é gravado
def test_only_admin_and_no_event_is_written(client):
    before = _events(client)
    for email in (ANA, GESTOR):
        response = como(client, email).get("/api/simulador")
        assert response.status_code == 403
        assert response.json()["detail"] == "Só o administrador vê o simulador."
    client.cookies.clear()
    response = client.get("/api/simulador")
    assert response.status_code == 401
    assert response.json()["detail"] == "Entre com seu e-mail e senha."
    _sim(client)
    _sim(client, pessoas="10", licenca_usd="24,90", perguntas_dia="3")
    assert como(client, ADMIN).get("/api/simulador", params={"pessoas": "0"}).status_code == 422
    assert _events(client) == before


# ---------------------------------------------------------------- 7: sem medição
def test_without_measurement_no_cost_number(tmp_path):
    client = _client(tmp_path, medicao_path=tmp_path / "nao-existe.json")
    body = _sim(client, pessoas="50", licenca_usd="24,90", perguntas_dia="3")
    assert body["premissas"] is None and body["resultado"] is None and body["empate"] is None
    assert body["nao_medido"] == "Ainda não medido."
    assert body["entrada"] == {"pessoas": 50, "licenca_usd": "24.90", "licenca_label": "US$ 24,90", "perguntas_dia": 3}
    assert body["avisos"] == AVISOS[:2]


def test_with_measurement_nao_medido_is_null(client):
    assert _sim(client)["nao_medido"] is None


# ---------------------------------------------------------------- 8: o real ao lado do dólar
def test_rate_adds_brl(client, monkeypatch):
    monkeypatch.setenv("SWITCH_USD_BRL", "5,50")
    body = _sim(client)
    assert body["resultado"]["uso_total_brl"] == "2276.324600"
    assert body["resultado"]["uso_total_brl_label"] == "R$ 2.276,32"
    assert body["resultado"]["licencas_total_brl_label"] == "R$ 22.000,00"
    assert body["entrada"]["licenca_brl_label"] == "R$ 110,00"
    assert body["premissas"]["custo_turno_brl_label"] == "R$ 0,0517"
    assert body["cotacao"]["label"] == "R$ 5,50"
    for block in ("entrada", "premissas", "resultado"):
        for key in body[block]:
            if key.endswith("_usd"):
                stem = key.removesuffix("_usd")
                assert f"{stem}_brl" in body[block] and f"{stem}_brl_label" in body[block], key


@pytest.mark.parametrize("raw", ["", "abc"])
def test_no_valid_rate_no_brl(client, monkeypatch, raw):
    monkeypatch.setenv("SWITCH_USD_BRL", raw)
    body = _sim(client)
    assert body["cotacao"] is None
    assert "_brl" not in json.dumps(body)


# ---------------------------------------------------------------- 9: a máquina fica fora
def test_machine_cost_does_not_change_the_answer(client, monkeypatch):
    without = _sim(client, pessoas="300", perguntas_dia="40")
    monkeypatch.setenv("SWITCH_MACHINE_MONTHLY_USD", "1500")
    with_machine = _sim(client, pessoas="300", perguntas_dia="40")
    assert with_machine == without
    assert "O custo da máquina não está incluído." in with_machine["avisos"]
