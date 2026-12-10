"""S3 do núcleo: o limite na rota forte visto do chat e da tela "Limites" (critérios 48 a 62)."""

import json
import sqlite3
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

import switch.store
from switch.api import create_app
from switch.limits import (
    AT_LIMIT_COLAB,
    AT_LIMIT_GESTOR,
    COLAB_NO_LIMIT,
    GESTOR_NO_LIMIT,
    NO_CAP,
    WARNING,
)
from tests.sessao import como

ANA = "ana@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"
GESTOR = "gestor.financeiro@empresa.ficticia"
ADMIN = "admin@empresa.ficticia"
TZ = timezone(timedelta(hours=-3))
FORTE = "Revise este contrato e aponte os riscos"


class Gateway:
    def __init__(self, prompt=4, completion=6):
        self.prompt = prompt
        self.completion = completion
        self.calls = []

    def complete(self, model_id, messages):
        self.calls.append(model_id)
        return "texto da resposta", self.prompt, self.completion


@pytest.fixture
def world(tmp_path):
    gateway = Gateway()
    db_path = tmp_path / "switch.db"
    client = TestClient(create_app(db_path=db_path, gateway=gateway, api_key="k"))
    return client, gateway, db_path


def _cap(client, tokens, slug="financeiro"):
    return como(client, ADMIN).put(f"/api/setores/{slug}/teto", json={"monthly_cap_tokens": tokens})


def _limit(client, email, tokens):
    return como(client, GESTOR).put(f"/api/pessoas/{email}/limite", json={"monthly_limit_tokens": tokens})


def _spend(client, email, tokens, *, at=None, route="forte", prompt=None):
    """Grava um turno já respondido, como o chat grava, sem passar pelo modelo."""
    store = client.app.state.store
    person = store.user_by_email(email)
    entrada = tokens if prompt is None else prompt
    store.add_event(
        user_id=person["id"],
        sector_id=person["sector_id"],
        event_type="turn",
        route=route,
        route_reason="nenhum dos dois",
        model_id="strong-gemini" if route == "forte" else "local-qwen",
        prompt_tokens=entrada,
        completion_tokens=tokens - entrada,
        cost_usd=0.0123456 if route == "forte" else 0.0,
        at=at or datetime(2026, 11, 20, 12, tzinfo=TZ),
    )


def _conta(client, email):
    response = como(client, email).get("/api/conta")
    assert response.status_code == 200, response.text
    return response.json()


def _ask(client, mensagem):
    conv = client.post("/api/conversas").json()["id"]
    return conv, client.post(f"/api/conversas/{conv}/turnos", json={"mensagem": mensagem})


def _lines(response):
    assert response.status_code == 200, response.text
    return [json.loads(line) for line in response.text.splitlines() if line.strip()]


# ------------------------------------------------------------------ critérios 48 e 51
@pytest.mark.parametrize(
    "gasto, percentual, estado, aviso",
    [
        (250, 25, "normal", None),
        (799, 79, "normal", None),
        (800, 80, "aviso", WARNING),
        (999, 99, "aviso", WARNING),
        (1000, 100, "bloqueio", WARNING),
        (1300, 130, "bloqueio", WARNING),
    ],
)
def test_bar_follows_the_strong_spend_against_the_limit(world, gasto, percentual, estado, aviso):
    client, _, _ = world
    assert _cap(client, 10000).status_code == 200
    assert _limit(client, ANA, 1000).status_code == 200
    _spend(client, ANA, gasto)
    conta = _conta(client, ANA)
    assert conta["limite"] == 1000
    assert conta["gasto"] == gasto
    assert conta["percentual"] == percentual
    assert conta["estado"] == estado
    assert conta["aviso"] == aviso
    assert conta["texto"] == f"{gasto:,} / 1,000 tokens ({percentual}%)".replace(",", ".")
    assert conta["mensagem"] == (AT_LIMIT_COLAB if estado == "bloqueio" else None)


def test_warning_at_999_still_lets_the_strong_route_answer(world):
    client, gateway, _ = world
    _cap(client, 10000)
    _limit(client, ANA, 1000)
    _spend(client, ANA, 999)
    como(client, ANA)
    _conv, response = _ask(client, FORTE)
    rota, resposta = _lines(response)
    assert rota["rota"] == "forte"
    assert gateway.calls == ["strong-gemini"]
    assert resposta["conta"]["estado"] == "bloqueio"
    assert resposta["conta"]["gasto"] == 1009


# ------------------------------------------------------------------ critérios 49 e 50
@pytest.mark.parametrize("email", [ANA, GESTOR])
def test_account_matches_usage_for_the_same_person_and_month(world, email):
    client, _, _ = world
    _cap(client, 10000)
    _limit(client, email, 4000)
    _spend(client, email, 1500, prompt=1000)
    _spend(client, email, 300, prompt=200, route="numero")
    _spend(client, BRUNO if email == ANA else ANA, 700)
    conta = _conta(client, email)
    uso = como(client, email).get("/api/uso").json()
    if email == ANA:
        row = uso["person"]
    else:
        row = next(p for p in uso["sectors"][0]["people"] if p["email"] == email)
    assert conta["gasto"] == row["spent_strong_tokens"] == 1500
    mes = conta["mes"]
    assert (mes["prompt_tokens"], mes["completion_tokens"]) == (1200, 600)
    assert mes["tokens"] == row["tokens"] == 1800
    assert mes["cost_usd"] == row["cost_usd"] == "0.012346"
    assert mes["cost_label"] == row["cost_label"]


def test_account_carries_the_real_with_the_stated_rate(world, monkeypatch):
    client, _, _ = world
    monkeypatch.setenv("SWITCH_USD_BRL", "5,50")
    _spend(client, ANA, 1500)
    conta = _conta(client, ANA)
    assert conta["cotacao"] == {"usd_brl": "5.50", "label": "R$ 5,50"}
    expected = (Decimal(conta["mes"]["cost_usd"]) * Decimal("5.50")).quantize(Decimal("0.000001"))
    assert conta["mes"]["cost_brl"] == f"{expected:.6f}"
    monkeypatch.delenv("SWITCH_USD_BRL")
    assert "cost_brl" not in _conta(client, ANA)["mes"]


def test_turn_line_two_brings_the_same_account_as_the_route(world):
    client, _, _ = world
    _cap(client, 10000)
    _limit(client, ANA, 1000)
    como(client, ANA)
    _conv, response = _ask(client, FORTE)
    _rota, resposta = _lines(response)
    conta = _conta(client, ANA)
    conta.pop("cotacao")
    assert resposta["conta"] == conta


def test_admin_has_no_chat_account(world):
    client, _, db_path = world
    response = como(client, ADMIN).get("/api/conta")
    assert response.status_code == 403
    assert response.json()["detail"] == "O administrador não pergunta no chat."
    client.cookies.clear()
    assert client.get("/api/conta").status_code == 401


# ------------------------------------------------------------------ critério 52
def test_at_one_hundred_percent_strong_is_blocked_and_nothing_enters_the_conversation(world):
    client, gateway, db_path = world
    _cap(client, 10000)
    _limit(client, ANA, 1000)
    _spend(client, ANA, 1000)
    como(client, ANA)
    conv, blocked = _ask(client, FORTE)
    assert blocked.status_code == 429
    assert blocked.json()["detail"] == AT_LIMIT_COLAB
    assert gateway.calls == []
    assert client.get(f"/api/conversas/{conv}").json()["turnos"] == []
    con = sqlite3.connect(db_path)
    last = con.execute("SELECT event_type, route FROM usage_events ORDER BY id DESC LIMIT 1").fetchone()
    con.close()
    assert last == ("blocked_by_limit", "forte")

    _conv, simple = _ask(client, "Qual o prazo?")
    assert _lines(simple)[0]["rota"] == "simples"
    _conv, number = _ask(client, "Confira o CPF 123.456.789-09")
    assert _lines(number)[0]["rota"] == "numero"
    assert gateway.calls == ["cheap-gemini", "local-qwen"]


def test_gestor_at_one_hundred_percent_is_pointed_to_the_limits_page(world):
    client, _, _ = world
    _cap(client, 10000)
    _limit(client, GESTOR, 500)
    _spend(client, GESTOR, 500)
    como(client, GESTOR)
    _conv, blocked = _ask(client, FORTE)
    assert blocked.status_code == 429
    assert blocked.json()["detail"] == AT_LIMIT_GESTOR
    assert "página de limites" in AT_LIMIT_GESTOR


# ------------------------------------------------------------------ critérios 53 e 54
def test_colaborador_without_a_limit_sees_the_phrase_instead_of_the_total(world):
    client, _, _ = world
    _cap(client, 10000)
    conta = _conta(client, ANA)
    assert conta["estado"] == "sem_limite"
    assert conta["limite"] is None and conta["percentual"] is None
    assert conta["texto"] == conta["mensagem"] == COLAB_NO_LIMIT
    _conv, blocked = _ask(client, FORTE)
    assert blocked.status_code == 429
    assert blocked.json()["detail"] == COLAB_NO_LIMIT


def test_sector_without_cap_stops_the_gestor_and_shows_on_limits(world):
    client, _, _ = world
    conta = _conta(client, GESTOR)
    assert conta["estado"] == "sem_limite"
    assert conta["texto"] == NO_CAP
    _conv, blocked = _ask(client, FORTE)
    assert blocked.status_code == 429
    assert blocked.json()["detail"] == NO_CAP
    sector = como(client, GESTOR).get("/api/uso").json()["sectors"][0]
    assert sector["cap_notice"] == "o administrador ainda não definiu o teto do setor"


def test_sector_without_cap_tells_the_colaborador_about_their_own_limit(world):
    # Critério 54 reescrito no passe de correção: sem teto, o colaborador recebe a frase do limite.
    client, _, _ = world
    conta = _conta(client, ANA)
    assert conta["estado"] == "sem_limite"
    assert conta["texto"] == COLAB_NO_LIMIT
    _conv, blocked = _ask(client, FORTE)
    assert blocked.status_code == 429
    assert blocked.json()["detail"] == COLAB_NO_LIMIT


def test_gestor_with_cap_and_no_own_limit_is_told_to_use_the_limits_page(world):
    client, _, _ = world
    _cap(client, 10000)
    conta = _conta(client, GESTOR)
    assert conta["texto"] == GESTOR_NO_LIMIT
    assert GESTOR_NO_LIMIT == "Defina seu limite na página de limites antes de usar a rota forte."


# ------------------------------------------------------------------ critérios 55 a 58
def test_limits_screen_data_lists_every_sector_person_with_limit_and_spend(world):
    client, _, _ = world
    _cap(client, 10000)
    _limit(client, ANA, 3000)
    _spend(client, ANA, 120)
    sector = como(client, GESTOR).get("/api/uso").json()["sectors"][0]
    assert (sector["monthly_cap_tokens"], sector["distributed_tokens"], sector["reserve_tokens"]) == (10000, 3000, 7000)
    people = {p["email"]: (p["monthly_limit_tokens"], p["spent_strong_tokens"]) for p in sector["people"]}
    assert people == {ANA: (3000, 120), BRUNO: (None, 0), GESTOR: (None, 0)}


def test_sum_over_the_cap_is_refused_with_the_server_phrase(world):
    client, _, _ = world
    _cap(client, 10000)
    assert _limit(client, BRUNO, 4000).status_code == 200
    assert _limit(client, GESTOR, 3000).status_code == 200
    ok = _limit(client, ANA, 3000)
    assert ok.status_code == 200
    assert ok.json()["sector"]["reserve_tokens"] == 0
    refused = _limit(client, ANA, 3001)
    assert refused.status_code == 422
    assert refused.json()["detail"] == "A soma dos limites ficaria em 10001 e o teto do setor é 10000."
    assert client.app.state.store.user_by_email(ANA)["monthly_limit_tokens"] == 3000


def test_clearing_a_limit_returns_it_to_the_reserve(world):
    client, _, _ = world
    _cap(client, 10000)
    _limit(client, ANA, 2500)
    cleared = _limit(client, ANA, None)
    assert cleared.status_code == 200
    assert cleared.json()["monthly_limit_tokens"] is None
    assert cleared.json()["sector"]["reserve_tokens"] == 10000
    assert _conta(client, ANA)["estado"] == "sem_limite"


# ------------------------------------------------------------------ critérios 59 a 61
def test_admin_sets_a_cap_and_cannot_go_below_what_is_distributed(world):
    client, _, _ = world
    assert _cap(client, 10000).status_code == 200
    _limit(client, ANA, 6000)
    sectors = {s["slug"]: s for s in como(client, ADMIN).get("/api/uso").json()["sectors"]}
    assert (sectors["financeiro"]["monthly_cap_tokens"], sectors["financeiro"]["distributed_tokens"]) == (10000, 6000)
    assert sectors["juridico"]["monthly_cap_tokens"] is None
    low = _cap(client, 5999)
    assert low.status_code == 422
    assert low.json()["detail"] == "Já estão distribuídos 6000 tokens neste setor."
    assert _cap(client, 6000).json()["monthly_cap_tokens"] == 6000


def test_colaborador_cannot_set_a_limit_or_a_cap(world):
    client, _, _ = world
    _cap(client, 10000)
    como(client, ANA)
    assert client.put(f"/api/pessoas/{BRUNO}/limite", json={"monthly_limit_tokens": 10}).status_code == 403
    assert client.put("/api/setores/financeiro/teto", json={"monthly_cap_tokens": 10}).status_code == 403


# ------------------------------------------------------------------ critério 62
class _December(datetime):
    @classmethod
    def now(cls, tz=None):
        moment = datetime(2026, 12, 2, 9, tzinfo=TZ)
        return cls.fromisoformat((moment if tz is None else moment.astimezone(tz)).isoformat())


def test_turn_of_the_month_starts_the_bar_at_zero_and_keeps_limit_and_cap(world, monkeypatch):
    client, _, _ = world
    _cap(client, 10000)
    _limit(client, ANA, 1000)
    _spend(client, ANA, 900)
    assert _conta(client, ANA)["texto"] == "900 / 1.000 tokens (90%)"
    monkeypatch.setattr(switch.store, "datetime", _December)
    conta = _conta(client, ANA)
    assert conta["texto"] == "0 / 1.000 tokens (0%)"
    assert conta["mes"]["tokens"] == 0
    assert client.app.state.store.user_by_email(ANA)["monthly_limit_tokens"] == 1000
    assert client.app.state.store.sector_by_slug("financeiro")["monthly_cap_tokens"] == 10000


# ------------------------------------------------------------------ achados da banca, critério 4
def test_account_text_has_the_thousands_point(world):
    client, _, _ = world
    _cap(client, 10000)
    _limit(client, ANA, 6200)
    _spend(client, ANA, 5405)
    assert _conta(client, ANA)["texto"] == "5.405 / 6.200 tokens (87%)"


def test_turn_line_two_text_has_the_thousands_point(world):
    client, _, _ = world
    _cap(client, 10000)
    _limit(client, ANA, 6200)
    _spend(client, ANA, 5395)
    como(client, ANA)
    _conv, response = _ask(client, FORTE)
    _rota, resposta = _lines(response)
    assert resposta["conta"]["gasto"] == 5405
    assert resposta["conta"]["texto"] == "5.405 / 6.200 tokens (87%)"


def test_three_digits_stay_without_a_point(world):
    client, _, _ = world
    _cap(client, 10000)
    _limit(client, ANA, 999)
    _spend(client, ANA, 500)
    assert _conta(client, ANA)["texto"] == "500 / 999 tokens (50%)"
