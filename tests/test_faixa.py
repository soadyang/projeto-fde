"""S6 da versão da banca: a faixa do limite, os tokens, a dica do motivo e a nota da barra (critérios 36, 40, 41 e 43)."""

import json
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from switch.api import create_app
from switch.jornada import DICA_MOTIVO, MOTIVOS, NOTA_LIMITE, dica_do_motivo
from switch.limits import faixa
from switch.usage import tokens_label
from tests.sessao import como

ANA = "ana@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"
GESTOR = "gestor.financeiro@empresa.ficticia"
ADMIN = "admin@empresa.ficticia"
TZ = timezone(timedelta(hours=-3))
NOV = datetime(2026, 11, 20, 12, tzinfo=TZ)
NENHUM = "Não havia CPF ou CNPJ formatado e o pedido não era curto e direto: a pergunta foi para o modelo forte."


class Gateway:
    def complete(self, model_id, messages):
        return "texto da resposta", 1160, 2416


@pytest.fixture
def client(tmp_path):
    return TestClient(create_app(db_path=tmp_path / "switch.db", gateway=Gateway(), api_key="k"))


def _limits(client, ana=None, bruno=None, cap=100000):
    assert como(client, ADMIN).put("/api/setores/financeiro/teto", json={"monthly_cap_tokens": cap}).status_code == 200
    for email, tokens in ((ANA, ana), (BRUNO, bruno)):
        if tokens is not None:
            response = como(client, GESTOR).put(f"/api/pessoas/{email}/limite", json={"monthly_limit_tokens": tokens})
            assert response.status_code == 200, response.text


def _spend(client, email, tokens, *, event_type="turn", reason="nenhum dos dois", route="forte"):
    store = client.app.state.store
    person = store.user_by_email(email)
    turn = event_type == "turn"
    store.add_event(
        user_id=person["id"],
        sector_id=person["sector_id"],
        event_type=event_type,
        route=route if turn else None,
        route_reason=reason if turn else None,
        model_id="strong-gemini" if turn else None,
        prompt_tokens=tokens if turn else 0,
        completion_tokens=0,
        cost_usd=0.01 if turn else 0.0,
        at=NOV,
    )


# ---------------------------------------------------------------- 36: a faixa
@pytest.mark.parametrize(
    ("pct", "expected"),
    [(0, "baixa"), (49, "baixa"), (50, "media"), (79, "media"), (80, "alta"), (99, "alta"), (100, "bloqueio"), (154, "bloqueio"), (None, None)],
)
def test_band_follows_the_percent(pct, expected):
    assert faixa(pct) == expected


@pytest.mark.parametrize(("spent", "expected"), [(49, "baixa"), (50, "media"), (79, "media"), (80, "alta"), (99, "alta"), (100, "bloqueio"), (154, "bloqueio")])
def test_conta_inicio_and_uso_return_the_same_band(client, spent, expected):
    _limits(client, ana=100)
    _spend(client, ANA, spent)
    conta = como(client, ANA).get("/api/conta").json()
    assert (conta["percentual"], conta["faixa"]) == (spent, expected)
    inicio = como(client, ANA).get("/api/inicio").json()
    assert inicio["conta"]["faixa"] == expected
    uso = como(client, ANA).get("/api/uso").json()
    assert uso["person"]["faixa"] == expected
    gestor_uso = como(client, GESTOR).get("/api/uso").json()
    row = next(p for s in gestor_uso["sectors"] for p in s["people"] if p["email"] == ANA)
    assert row["faixa"] == expected
    gestor_inicio = como(client, GESTOR).get("/api/inicio").json()
    setor = gestor_inicio["setor"]
    grupo = setor["bloqueados"] + setor["acima_80"]
    if expected in ("alta", "bloqueio"):
        assert next(p for p in grupo if p["email"] == ANA)["faixa"] == expected


def test_no_limit_has_no_band(client):
    _limits(client)
    _spend(client, ANA, 10)
    assert como(client, ANA).get("/api/conta").json()["faixa"] is None
    assert como(client, ANA).get("/api/uso").json()["person"]["faixa"] is None
    setor = como(client, GESTOR).get("/api/inicio").json()["setor"]
    assert next(p for p in setor["sem_limite"] if p["email"] == ANA)["faixa"] is None


def test_bruno_at_87_percent_is_high_everywhere(client):
    _limits(client, bruno=6200)
    _spend(client, BRUNO, 5405)
    assert como(client, BRUNO).get("/api/conta").json()["faixa"] == "alta"
    assert como(client, BRUNO).get("/api/uso").json()["person"]["faixa"] == "alta"
    setor = como(client, GESTOR).get("/api/inicio").json()["setor"]
    assert [(p["email"], p["percentual"], p["faixa"]) for p in setor["acima_80"]] == [(BRUNO, 87, "alta")]


# ---------------------------------------------------------------- 40: o que cada parcela mede
def test_tokens_label_names_each_part():
    assert tokens_label(1160, 2416, 3576) == "entrada 1.160 · saída 2.416 · total 3.576"
    assert tokens_label(59, 1770, 1829) == "entrada 59 · saída 1.770 · total 1.829"
    assert tokens_label(0, 0, 0) == "entrada 0 · saída 0 · total 0"


def test_records_and_chat_turn_carry_the_named_tokens(client):
    _limits(client, ana=100000)
    session = como(client, ANA)
    conversa = session.post("/api/conversas").json()["id"]
    response = session.post(f"/api/conversas/{conversa}/turnos", json={"mensagem": "Faça uma análise dos riscos de alongar o prazo."})
    lines = [json.loads(line) for line in response.text.splitlines() if line.strip()]
    assert lines[-1]["turno"]["tokens_label"] == "entrada 1.160 · saída 2.416 · total 3.576"
    turno = session.get(f"/api/conversas/{conversa}").json()["turnos"][0]
    assert turno["tokens_label"] == "entrada 1.160 · saída 2.416 · total 3.576"
    evento = session.get("/api/registros").json()["events"][0]
    assert evento["tokens_label"] == "entrada 1.160 · saída 2.416 · total 3.576"


# ---------------------------------------------------------------- 41: a dica do motivo
def test_every_recorded_reason_has_a_hint():
    motivos = [m for grupo in MOTIVOS.values() for m in grupo]
    assert sorted(DICA_MOTIVO) == sorted(motivos)
    assert dica_do_motivo("nenhum dos dois") == NENHUM
    assert dica_do_motivo("havia CPF no anexo").startswith("Havia um CPF formatado no anexo:")
    assert dica_do_motivo("havia CNPJ na conversa anterior").startswith("Havia um CNPJ formatado na conversa anterior:")
    assert "modelo barato" in dica_do_motivo("pedido curto e direto")
    assert dica_do_motivo("") is None and dica_do_motivo(None) is None and dica_do_motivo("outro") is None


def test_records_give_the_hint_on_turns_and_null_on_other_events(client):
    _limits(client, ana=100000)
    _spend(client, ANA, 100)
    _spend(client, ANA, 0, event_type="blocked_by_limit")
    eventos = como(client, ANA).get("/api/registros").json()["events"]
    por_tipo = {e["event_type"]: e for e in eventos}
    assert por_tipo["turn"]["route_reason"] == "nenhum dos dois"
    assert por_tipo["turn"]["motivo_dica"] == NENHUM
    assert por_tipo["blocked_by_limit"]["motivo_dica"] is None


def test_conversation_turn_gives_the_hint_and_keeps_the_reason(client):
    _limits(client, ana=100000)
    session = como(client, ANA)
    conversa = session.post("/api/conversas").json()["id"]
    session.post(f"/api/conversas/{conversa}/turnos", json={"mensagem": "Faça uma análise dos riscos de alongar o prazo."})
    turno = session.get(f"/api/conversas/{conversa}").json()["turnos"][0]
    assert turno["motivo"] == "nenhum dos dois"
    assert turno["motivo_dica"] == NENHUM


# ---------------------------------------------------------------- 43: a nota da barra
def test_account_says_only_the_strong_route_spends_the_limit(client):
    _limits(client, ana=100)
    conta = como(client, ANA).get("/api/conta").json()
    assert conta["nota"] == NOTA_LIMITE
    assert "Só a rota forte gasta" in NOTA_LIMITE and "número e simples continuam respondendo" in NOTA_LIMITE
