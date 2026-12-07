"""Tela inicial, S1: em que tela cada perfil abre e o que "Início" devolve (critérios 1 e 5 a 8)."""

import sqlite3
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

import switch.store
import switch.usage
from switch.api import create_app
from switch.limits import AT_LIMIT_COLAB, COLAB_NO_LIMIT, GESTOR_NO_LIMIT, WARNING
from tests.sessao import como

SENHA = "senha-sintetica-da-demo"
ADMIN = "admin@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
IGOR = "gestor.juridico@empresa.ficticia"
LUCIA = "gestor.rh@empresa.ficticia"
ANA = "ana@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"
CARLA = "carla@empresa.ficticia"
DIEGO = "diego@empresa.ficticia"
ABERTURA = {
    ADMIN: "indicadores",
    HELENA: "inicio",
    IGOR: "inicio",
    LUCIA: "inicio",
    ANA: "inicio",
    BRUNO: "inicio",
    CARLA: "inicio",
    DIEGO: "inicio",
}
TZ = timezone(timedelta(hours=-3))
NOVEMBRO = datetime(2026, 11, 20, 12, tzinfo=TZ)


class Gateway:
    def complete(self, model_id, messages):  # pragma: no cover - "Início" não chama modelo
        raise AssertionError("a tela inicial não chama modelo")


@pytest.fixture(autouse=True)
def _env(monkeypatch):
    monkeypatch.delenv("SWITCH_USD_BRL", raising=False)
    monkeypatch.setenv("SWITCH_DEMO_PASSWORD", SENHA)
    monkeypatch.setenv("SWITCH_DEMO", "1")


@pytest.fixture
def client(tmp_path):
    return TestClient(create_app(db_path=tmp_path / "switch.db", gateway=Gateway(), api_key="k"))


def _cap(client, tokens, slug="financeiro"):
    assert como(client, ADMIN).put(f"/api/setores/{slug}/teto", json={"monthly_cap_tokens": tokens}).status_code == 200


def _limit(client, email, tokens, gestor=HELENA):
    response = como(client, gestor).put(f"/api/pessoas/{email}/limite", json={"monthly_limit_tokens": tokens})
    assert response.status_code == 200, response.text


def _event(client, email, event_type="turn", *, route="forte", tokens=0, at=NOVEMBRO):
    store = client.app.state.store
    person = store.user_by_email(email)
    store.add_event(
        user_id=person["id"],
        sector_id=person["sector_id"],
        event_type=event_type,
        route=route if event_type == "turn" else None,
        route_reason="nenhum dos dois" if event_type == "turn" else None,
        model_id=("strong-gemini" if route == "forte" else "local-qwen") if event_type == "turn" else None,
        prompt_tokens=tokens // 2,
        completion_tokens=tokens - tokens // 2,
        cost_usd=0.0123456 if event_type == "turn" and route == "forte" else 0.0,
        at=at,
    )


def _inicio(client, email):
    response = como(client, email).get("/api/inicio")
    assert response.status_code == 200, response.text
    return response.json()


def _count(client, event_type=None) -> int:
    sql = "SELECT COUNT(*) FROM usage_events"
    args: tuple = ()
    if event_type:
        sql += " WHERE event_type = ?"
        args = (event_type,)
    with sqlite3.connect(client.app.state.store.path) as con:
        return con.execute(sql, args).fetchone()[0]


# ------------------------------------------------------------------ critério 1
@pytest.mark.parametrize("email", list(ABERTURA))
def test_entering_brings_the_home_screen_of_the_profile(client, email):
    client.cookies.clear()
    response = client.post("/api/entrar", json={"email": email, "senha": SENHA})
    assert response.status_code == 200, response.text
    assert response.json()["pessoa"]["inicio"] == ABERTURA[email]
    assert client.get("/api/sessao").json()["pessoa"]["inicio"] == ABERTURA[email]


@pytest.mark.parametrize("email", list(ABERTURA))
def test_swapping_brings_the_home_screen_of_the_chosen_person(client, email):
    como(client, ANA)
    response = client.post("/api/trocar", json={"email": email})
    assert response.status_code == 200, response.text
    assert response.json()["pessoa"]["inicio"] == ABERTURA[email]
    assert client.get("/api/sessao").json()["pessoa"]["inicio"] == ABERTURA[email]


@pytest.mark.parametrize("quem", [ADMIN, ANA, HELENA])
def test_cast_brings_each_person_home_from_their_profile_not_the_viewer(client, quem):
    elenco = como(client, quem).get("/api/elenco").json()["elenco"]
    assert {pessoa["email"]: pessoa["inicio"] for pessoa in elenco} == ABERTURA
    # O caso forte: o administrador abre em "indicadores", e a linha da Ana continua "inicio".
    ana = next(pessoa for pessoa in elenco if pessoa["email"] == ANA)
    assert ana["inicio"] == "inicio"


# ------------------------------------------------------------------ critério 5
def test_without_session_401_and_nothing_written(client):
    antes = _count(client)
    client.cookies.clear()
    response = client.get("/api/inicio")
    assert response.status_code == 401
    assert response.json()["detail"] == "Entre com seu e-mail e senha."
    assert _count(client) == antes


def test_admin_403_writes_one_access_denied_without_text(client):
    antes = _count(client, "access_denied")
    response = como(client, ADMIN).get("/api/inicio")
    assert response.status_code == 403
    assert response.json()["detail"] == "O administrador abre no painel de indicadores."
    assert _count(client, "access_denied") == antes + 1
    with sqlite3.connect(client.app.state.store.path) as con:
        row = con.execute(
            "SELECT u.email, e.route, e.total_tokens FROM usage_events e JOIN users u ON u.id = e.user_id "
            "WHERE e.event_type = 'access_denied' ORDER BY e.id DESC LIMIT 1"
        ).fetchone()
    assert row == (ADMIN, None, 0)


@pytest.mark.parametrize("email", [ANA, HELENA, LUCIA])
def test_colaborador_and_gestor_200_and_nothing_written(client, email):
    antes = _count(client)
    data = _inicio(client, email)
    assert data["perfil"] == ("colaborador" if email == ANA else "gestor")
    assert data["mes"] == "2026-11"
    assert data["setor"] is None
    assert set(data) == {"perfil", "mes", "conta", "turnos", "vazio", "setor", "cotacao"}
    assert _count(client) == antes


# ------------------------------------------------------------------ critério 6
@pytest.mark.parametrize(
    "gasto, percentual, estado, aviso, mensagem",
    [
        (2000, 80, "aviso", WARNING, None),
        (1999, 79, "normal", None, None),  # o caso forte: a divisão é inteira
        (2500, 100, "bloqueio", WARNING, AT_LIMIT_COLAB),
    ],
)
def test_conta_follows_the_strong_spend_against_the_limit(client, gasto, percentual, estado, aviso, mensagem):
    _cap(client, 10000)
    _limit(client, ANA, 2500)
    _event(client, ANA, tokens=gasto)
    conta = _inicio(client, ANA)["conta"]
    assert conta["limite"] == 2500
    assert conta["gasto"] == gasto
    assert conta["percentual"] == percentual
    assert conta["estado"] == estado
    assert conta["aviso"] == aviso
    assert conta["mensagem"] == mensagem
    assert conta["texto"] == f"{gasto} / 2500 tokens ({percentual}%)"


def test_conta_without_limit(client):
    conta = _inicio(client, ANA)["conta"]
    assert conta["estado"] == "sem_limite"
    assert conta["percentual"] is None
    assert conta["mensagem"] == COLAB_NO_LIMIT == "Seu gestor ainda não definiu o seu limite."


def test_conta_gestor_without_limit_uses_the_gestor_sentence(client):
    _cap(client, 10000)
    conta = _inicio(client, HELENA)["conta"]
    assert conta["estado"] == "sem_limite"
    assert conta["mensagem"] == GESTOR_NO_LIMIT


def test_conta_limit_zero_and_nothing_spent_is_blocked(client):
    _cap(client, 10000)
    _limit(client, ANA, 0)
    conta = _inicio(client, ANA)["conta"]
    assert conta["percentual"] == 100
    assert conta["estado"] == "bloqueio"


@pytest.mark.parametrize("email", [ANA, HELENA])
def test_conta_is_the_same_as_api_conta_without_cotacao(client, email, monkeypatch):
    monkeypatch.setenv("SWITCH_USD_BRL", "5,50")
    _cap(client, 10000)
    _limit(client, ANA, 2500)
    _limit(client, HELENA, 1000)
    _event(client, email, tokens=900)
    _event(client, email, route="simples", tokens=300)
    conta = como(client, email).get("/api/conta").json()
    conta.pop("cotacao")
    assert _inicio(client, email)["conta"] == conta


# ------------------------------------------------------------------ critério 7
def _seed_ana(client):
    for _ in range(2):
        _event(client, ANA, route="numero", tokens=100)
    _event(client, ANA, route="simples", tokens=100)
    for _ in range(3):
        _event(client, ANA, route="forte", tokens=100)


def test_turnos_by_route_with_total(client):
    _seed_ana(client)
    data = _inicio(client, ANA)
    assert data["turnos"] == {"numero": 2, "simples": 1, "forte": 3, "total": 6}
    assert data["vazio"] is False


def test_blocked_question_and_refused_attachment_are_not_turns(client):
    _seed_ana(client)
    _event(client, ANA, "blocked_by_limit")
    _event(client, ANA, "attachment_rejected")
    assert _inicio(client, ANA)["turnos"]["total"] == 6


def test_someone_else_turns_do_not_count(client):
    _seed_ana(client)
    for _ in range(5):
        _event(client, BRUNO, route="forte", tokens=100)
    assert _inicio(client, ANA)["turnos"] == {"numero": 2, "simples": 1, "forte": 3, "total": 6}
    assert _inicio(client, BRUNO)["turnos"] == {"numero": 0, "simples": 0, "forte": 5, "total": 5}


def test_turn_from_last_month_does_not_count(client, monkeypatch):
    _event(client, ANA, route="forte", tokens=100, at=NOVEMBRO)
    dezembro = datetime(2026, 12, 7, 12, tzinfo=TZ)

    class _Dezembro(datetime):
        @classmethod
        def now(cls, tz=None):
            value = dezembro if tz is None else dezembro.astimezone(tz)
            return cls.fromisoformat(value.isoformat())

    monkeypatch.setattr(switch.store, "datetime", _Dezembro)
    monkeypatch.setattr(switch.usage, "datetime", _Dezembro)
    data = _inicio(client, ANA)
    assert data["mes"] == "2026-12"
    assert data["turnos"] == {"numero": 0, "simples": 0, "forte": 0, "total": 0}
    assert data["vazio"] is True


def test_nobody_asked_is_empty(client):
    data = _inicio(client, ANA)
    assert data["turnos"] == {"numero": 0, "simples": 0, "forte": 0, "total": 0}
    assert data["vazio"] is True


def test_turnos_match_uso_for_colaborador_and_gestor(client):
    _seed_ana(client)
    _event(client, HELENA, route="simples", tokens=100)
    _event(client, HELENA, route="forte", tokens=100)
    uso_ana = como(client, ANA).get("/api/uso").json()["person"]["turns"]
    turnos_ana = _inicio(client, ANA)["turnos"]
    assert turnos_ana == {**uso_ana, "total": sum(uso_ana.values())}
    linha = next(
        p for p in como(client, HELENA).get("/api/uso").json()["sectors"][0]["people"] if p["email"] == HELENA
    )
    turnos_helena = _inicio(client, HELENA)["turnos"]
    assert turnos_helena == {**linha["turns"], "total": 2}
    assert turnos_helena["forte"] == 1


# ------------------------------------------------------------------ critério 8
def test_with_rate_every_usd_gets_brl_and_cotacao(client, monkeypatch):
    monkeypatch.setenv("SWITCH_USD_BRL", "5,50")
    _event(client, ANA, tokens=100)
    data = _inicio(client, ANA)
    assert data["cotacao"] == {"usd_brl": "5.50", "label": "R$ 5,50"}
    mes = data["conta"]["mes"]
    assert mes["cost_usd"] == "0.012346"
    assert mes["cost_brl"] == "0.067903"
    assert mes["cost_brl_label"] == "R$ 0,067903"


@pytest.mark.parametrize("valor", [None, "", "abc", "0", "-1", "5,50.1"])
def test_without_valid_rate_no_brl_and_cotacao_null(client, monkeypatch, valor):
    if valor is not None:
        monkeypatch.setenv("SWITCH_USD_BRL", valor)
    _event(client, ANA, tokens=100)
    data = _inicio(client, ANA)
    assert data["cotacao"] is None

    def keys(node):
        if isinstance(node, dict):
            for key, value in node.items():
                yield key
                yield from keys(value)
        elif isinstance(node, list):
            for item in node:
                yield from keys(item)

    assert not [key for key in keys(data) if "_brl" in key]
