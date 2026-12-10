"""S1 da tela de modelos: os três modelos, a rota e o preço de cada um (critérios 1 a 9)."""

import json
import re
import sqlite3
from decimal import Decimal
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import switch.pricing
from switch.api import create_app
from switch.pricing import RATES, cost_usd
from switch.router import CHEAP_MODEL, LOCAL_MODEL, STRONG_MODEL, decide
from tests.sessao import como

ANA = "ana@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
ADMIN = "admin@empresa.ficticia"
NO_SESSION = "Entre com seu e-mail e senha."
ONLY_ADMIN = "Só o administrador vê os modelos."
ROTAS = ["numero", "simples", "forte"]
# CPF inventado, só no formato.
CPF = "123.456.789-09"
GATEWAY_CONFIG = Path(__file__).resolve().parent.parent / "litellm" / "config.yaml"


class SpyGateway:
    def __init__(self):
        self.calls = []

    def complete(self, model_id, messages):
        self.calls.append(model_id)
        return "texto da resposta", 4, 6


@pytest.fixture(autouse=True)
def sem_cotacao(monkeypatch):
    monkeypatch.delenv("SWITCH_USD_BRL", raising=False)


@pytest.fixture
def world(tmp_path):
    gateway = SpyGateway()
    db_path = tmp_path / "switch.db"
    client = TestClient(create_app(db_path=db_path, gateway=gateway, api_key="k"))
    return client, gateway, db_path


def _count(db_path) -> int:
    con = sqlite3.connect(db_path)
    try:
        return con.execute("SELECT COUNT(*) FROM usage_events").fetchone()[0]
    finally:
        con.close()


def _body(world) -> dict:
    client, _, _ = world
    response = como(client, ADMIN).get("/api/modelos")
    assert response.status_code == 200, response.text
    return response.json()


def _modelo(body, rota) -> dict:
    return next(modelo for modelo in body["modelos"] if modelo["rota"] == rota)


def _keys(payload):
    if isinstance(payload, dict):
        for key, value in payload.items():
            yield key
            yield from _keys(value)
    elif isinstance(payload, list):
        for item in payload:
            yield from _keys(item)


def _gateway_models() -> dict:
    """`model_name` -> `model` de `litellm/config.yaml`, lido como texto (o repositório não tem PyYAML)."""
    found = {}
    name = None
    for line in GATEWAY_CONFIG.read_text(encoding="utf-8").splitlines():
        match = re.match(r"\s*-\s*model_name:\s*(\S+)", line)
        if match:
            name = match.group(1)
            continue
        match = re.match(r"\s*model:\s*(\S+)", line)
        if match and name:
            found[name] = match.group(1)
            name = None
    return found


# Critério 1


def test_admin_gets_three_models_in_route_order(world):
    body = _body(world)
    assert set(body) == {"modelos", "unidade", "nota", "aviso_maquina", "cotacao", "controles"}
    assert [modelo["rota"] for modelo in body["modelos"]] == ROTAS
    campos = {
        "id", "papel", "modelo", "rota", "rota_nome", "onde", "responde",
        "gasta_limite", "limite", "preco", "sem_custo", "vigencia",
    }
    for modelo in body["modelos"]:
        assert set(modelo) == campos


def test_body_is_the_same_in_two_calls_and_after_usage(world):
    client, _, _ = world
    first = _body(world)
    # Um turno de outra pessoa no meio não muda nada: a resposta não lê o banco.
    _, gateway, db_path = world
    before = _count(db_path)
    sent = como(client, ANA).post("/api/conversas")
    assert sent.status_code == 201, sent.text
    turn = client.post(f"/api/conversas/{sent.json()['id']}/turnos", json={"mensagem": "Bom dia."})
    assert turn.status_code == 200, turn.text
    assert _count(db_path) == before + 1
    assert gateway.calls == [CHEAP_MODEL]
    second = _body(world)
    assert first == second
    text = json.dumps(second, ensure_ascii=False)
    for nome in ("Ana", "Helena", "Financeiro", "Administrador"):
        assert nome not in text
    chaves = set(_keys(second))
    for campo in ("tokens", "prompt_tokens", "completion_tokens", "total_tokens", "turnos", "cost_usd", "month"):
        assert campo not in chaves


def test_body_does_not_depend_on_the_month(world, monkeypatch):
    import switch.store
    import switch.usage
    from tests.conftest import _FrozenDatetime, FROZEN_NOW

    first = _body(world)

    class _OtherMonth(_FrozenDatetime):
        @classmethod
        def now(cls, tz=None):
            return cls.fromisoformat(FROZEN_NOW.replace(month=3).isoformat())

    monkeypatch.setattr(switch.store, "datetime", _OtherMonth)
    monkeypatch.setattr(switch.usage, "datetime", _OtherMonth)
    assert _body(world) == first


# Critério 2


def test_no_session_is_401_and_writes_nothing(world):
    client, _, db_path = world
    before = _count(db_path)
    client.cookies.clear()
    response = client.get("/api/modelos")
    assert response.status_code == 401
    assert response.json() == {"detail": NO_SESSION}
    assert _count(db_path) == before


@pytest.mark.parametrize("email", [HELENA, ANA])
def test_manager_and_collaborator_get_403_without_event(world, email):
    client, _, db_path = world
    before = _count(db_path)
    response = como(client, email).get("/api/modelos")
    assert response.status_code == 403
    assert response.json() == {"detail": ONLY_ADMIN}
    assert _count(db_path) == before


def test_admin_200_writes_nothing(world):
    _, gateway, db_path = world
    before = _count(db_path)
    _body(world)
    _body(world)
    assert _count(db_path) == before
    assert gateway.calls == []


# Critério 3


def test_one_model_per_alias_with_the_route_decide_gives(world):
    body = _body(world)
    ids = {modelo["id"] for modelo in body["modelos"]}
    assert ids == set(RATES) == {LOCAL_MODEL, CHEAP_MODEL, STRONG_MODEL}
    assert len(body["modelos"]) == 3
    assert decide(f"Meu CPF é {CPF}.", None, []).model_id == _modelo(body, "numero")["id"]
    assert decide("Bom dia.", None, []).model_id == _modelo(body, "simples")["id"]
    assert decide("a" * 201, None, []).model_id == _modelo(body, "forte")["id"]


# Critério 4


def test_price_is_the_one_cost_usd_applies(world):
    body = _body(world)
    for rota in ("simples", "forte"):
        modelo = _modelo(body, rota)
        preco = modelo["preco"]
        assert Decimal(preco["entrada_usd"]) == cost_usd(modelo["id"], 1_000_000, 0)
        assert Decimal(preco["saida_usd"]) == cost_usd(modelo["id"], 0, 1_000_000)
    forte = _modelo(body, "forte")["preco"]
    assert (forte["entrada_usd"], forte["entrada_label"]) == ("4.000000", "US$ 4,00")
    assert (forte["saida_usd"], forte["saida_label"]) == ("20.000000", "US$ 20,00")
    barato = _modelo(body, "simples")["preco"]
    assert (barato["entrada_usd"], barato["entrada_label"]) == ("0.250000", "US$ 0,25")
    assert (barato["saida_usd"], barato["saida_label"]) == ("1.500000", "US$ 1,50")


def test_price_follows_rates(world, monkeypatch):
    monkeypatch.setitem(switch.pricing.RATES, STRONG_MODEL, (Decimal("5"), Decimal("25")))
    forte = _modelo(_body(world), "forte")["preco"]
    assert (forte["entrada_usd"], forte["entrada_label"]) == ("5.000000", "US$ 5,00")
    assert (forte["saida_usd"], forte["saida_label"]) == ("25.000000", "US$ 25,00")


# Critério 5


def test_local_has_no_price_and_says_no_cost(world):
    body = _body(world)
    local = _modelo(body, "numero")
    assert local["preco"] is None
    assert local["sem_custo"] == "Sem custo por uso"
    assert _modelo(body, "simples")["sem_custo"] is None
    assert _modelo(body, "forte")["sem_custo"] is None
    assert body["aviso_maquina"] == "custo da máquina não incluído"
    text = json.dumps(body, ensure_ascii=False)
    assert "US$ 0,00" not in text
    assert "R$ 0,00" not in text


def test_local_with_a_price_shows_it(world, monkeypatch):
    monkeypatch.setitem(switch.pricing.RATES, LOCAL_MODEL, (Decimal("0.10"), Decimal("0")))
    local = _modelo(_body(world), "numero")
    assert local["preco"] is not None
    assert local["preco"]["entrada_label"] == "US$ 0,10"
    assert local["sem_custo"] is None


def test_local_with_free_input_and_paid_output_shows_the_price(world, monkeypatch):
    monkeypatch.setitem(switch.pricing.RATES, LOCAL_MODEL, (Decimal("0"), Decimal("0.10")))
    local = _modelo(_body(world), "numero")
    assert local["preco"] is not None
    assert local["preco"]["saida_label"] == "US$ 0,10"
    assert local["sem_custo"] is None


def test_local_no_price_in_reais_either(world, monkeypatch):
    monkeypatch.setenv("SWITCH_USD_BRL", "5.50")
    text = json.dumps(_body(world), ensure_ascii=False)
    assert "R$ 0,00" not in text
    assert "US$ 0,00" not in text


# Critério 6


def test_role_and_gateway_model(world):
    body = _body(world)
    assert [modelo["papel"] for modelo in body["modelos"]] == ["Modelo local", "Modelo barato", "Modelo forte"]
    config = _gateway_models()
    assert set(config) == {modelo["id"] for modelo in body["modelos"]}
    for modelo in body["modelos"]:
        assert modelo["modelo"]
        assert config[modelo["id"]].endswith("/" + modelo["modelo"]), (config[modelo["id"]], modelo["modelo"])


# Critério 7


def test_route_fields_match_como_funciona(world):
    client, _, _ = world
    body = _body(world)
    jornada = como(client, ADMIN).get("/api/como-funciona").json()
    rotas = {rota["id"]: rota for rota in jornada["rotas"]}
    for modelo in body["modelos"]:
        rota = rotas[modelo["rota"]]
        assert modelo["rota_nome"] == rota["nome"]
        assert modelo["onde"] == rota["onde"]
        assert modelo["gasta_limite"] == rota["gasta_limite"]
        assert modelo["limite"] == rota["limite"]
    assert (_modelo(body, "numero")["onde"], _modelo(body, "numero")["gasta_limite"]) == ("maquina", False)
    assert (_modelo(body, "simples")["onde"], _modelo(body, "simples")["gasta_limite"]) == ("fora", False)
    assert (_modelo(body, "forte")["onde"], _modelo(body, "forte")["gasta_limite"]) == ("fora", True)


def test_responde_agrees_with_onde(world):
    for modelo in _body(world)["modelos"]:
        if modelo["onde"] == "maquina":
            assert "na máquina" in modelo["responde"]
            assert "de fora" not in modelo["responde"]
        else:
            assert "de fora" in modelo["responde"]
            assert "na máquina" not in modelo["responde"]


# Critério 8


def test_unit_note_and_validity(world):
    body = _body(world)
    assert body["unidade"] == "por 1 milhão de tokens"
    nota = body["nota"]
    assert "preço de tabela" in nota.lower()
    assert "custo de cada turno" in nota
    assert "instalação" in nota
    assert "não consulta o fornecedor" in nota
    assert "só de leitura" in nota
    assert _modelo(body, "forte")["vigencia"] == "01/12/2026"
    assert _modelo(body, "numero")["vigencia"] is None
    assert _modelo(body, "simples")["vigencia"] is None


# Critério 9


def test_with_rate_prices_get_reais(world, monkeypatch):
    monkeypatch.setenv("SWITCH_USD_BRL", "5.50")
    body = _body(world)
    forte = _modelo(body, "forte")["preco"]
    assert forte["entrada_brl_label"] == "R$ 22,00"
    assert forte["saida_brl_label"] == "R$ 110,00"
    assert forte["entrada_brl"] == "22.000000"
    assert forte["saida_brl"] == "110.000000"
    barato = _modelo(body, "simples")["preco"]
    assert barato["entrada_brl_label"] == "R$ 1,375"
    assert barato["saida_brl_label"] == "R$ 8,25"
    assert body["cotacao"]["label"] == "R$ 5,50"
    assert Decimal(body["cotacao"]["usd_brl"]) == Decimal("5.50")
    local = _modelo(body, "numero")
    assert local["preco"] is None
    assert not any(key.endswith("_brl") or key.endswith("_brl_label") for key in local)


@pytest.mark.parametrize("raw", ["", "abc", "0", None])
def test_without_a_valid_rate_only_dollars(world, monkeypatch, raw):
    if raw is not None:
        monkeypatch.setenv("SWITCH_USD_BRL", raw)
    body = _body(world)
    assert body["cotacao"] is None
    assert "_brl" not in json.dumps(body)
