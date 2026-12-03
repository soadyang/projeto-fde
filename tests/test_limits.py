import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from switch.api import create_app
from switch.limits import (
    AT_LIMIT_COLAB,
    AT_LIMIT_GESTOR,
    COLAB_NO_LIMIT,
    COUNTER_PREFIX,
    GESTOR_NO_LIMIT,
    NO_CAP,
    WARNING,
)
from switch.store import Store

ADMIN = "admin@empresa.ficticia"
ANA = "ana@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
IGOR = "gestor.juridico@empresa.ficticia"
TZ = timezone(timedelta(hours=-3))
LIVE = Path("data/switch.db")
EVENT_COLUMNS = {
    "id",
    "created_at",
    "month_key",
    "user_id",
    "sector_id",
    "event_type",
    "route",
    "route_reason",
    "model_id",
    "prompt_tokens",
    "completion_tokens",
    "total_tokens",
    "cost_usd",
}


class Tokens:
    def __init__(self, prompt=4, completion=6):
        self.prompt = prompt
        self.completion = completion
        self.calls = []

    def complete(self, model_id, messages):
        self.calls.append(model_id)
        return "texto da resposta", self.prompt, self.completion


def _client(tmp_path, gateway=None):
    app = create_app(
        db_path=tmp_path / "switch.db",
        gateway=gateway or Tokens(),
        api_key="test-key",
    )
    return TestClient(app), app.state.store, app.state.gateway


def _rows(path):
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    rows = [tuple(row) for row in con.execute("SELECT * FROM usage_events ORDER BY id")]
    con.close()
    return rows


def _ask(client, content, email=ANA, stream=False):
    return client.post(
        "/v1/chat/completions",
        headers={"Authorization": "Bearer test-key", "X-OpenWebUI-User-Email": email},
        json={
            "model": "setor-financeiro",
            "stream": stream,
            "messages": [{"role": "user", "content": content}],
        },
    )


def _put_cap(client, tokens, email=ADMIN, slug="financeiro"):
    return client.put(
        f"/api/setores/{slug}/teto",
        params={"user_email": email},
        json={"monthly_cap_tokens": tokens},
    )


def _put_limit(client, email, tokens, actor=HELENA):
    return client.put(
        f"/api/pessoas/{email}/limite",
        params={"user_email": actor},
        json={"monthly_limit_tokens": tokens},
    )


def _old_schema(path: Path) -> None:
    con = sqlite3.connect(path)
    con.executescript(
        """
        CREATE TABLE sectors (
            id INTEGER PRIMARY KEY,
            slug TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL
        );
        CREATE TABLE users (
            id INTEGER PRIMARY KEY,
            email TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            role TEXT NOT NULL,
            sector_id INTEGER REFERENCES sectors(id)
        );
        CREATE TABLE usage_events (
            id INTEGER PRIMARY KEY,
            created_at TEXT NOT NULL,
            month_key TEXT NOT NULL,
            user_id INTEGER NOT NULL REFERENCES users(id),
            sector_id INTEGER REFERENCES sectors(id),
            event_type TEXT NOT NULL CHECK (event_type IN ('turn', 'access_denied', 'attachment_rejected')),
            route TEXT CHECK (route IS NULL OR route IN ('numero', 'simples', 'forte')),
            route_reason TEXT,
            model_id TEXT,
            prompt_tokens INTEGER,
            completion_tokens INTEGER,
            total_tokens INTEGER,
            cost_usd REAL
        );
        INSERT INTO sectors (id, slug, name) VALUES
            (1, 'financeiro', 'Financeiro'),
            (2, 'juridico', 'Jurídico'),
            (3, 'rh', 'RH');
        INSERT INTO users (id, email, name, role, sector_id) VALUES
            (3, 'ana@empresa.ficticia', 'Ana Lima', 'colaborador', 1);
        INSERT INTO usage_events (
            id, created_at, month_key, user_id, sector_id, event_type, route,
            route_reason, model_id, prompt_tokens, completion_tokens, total_tokens, cost_usd
        ) VALUES
            (1, '2026-11-29T10:00:00-03:00', '2026-11', 3, 1, 'turn', 'simples', 'pedido curto e direto', 'local-qwen', 300, 67, 367, 0),
            (2, '2026-11-29T10:01:00-03:00', '2026-11', 3, 1, 'turn', 'simples', 'pedido curto e direto', 'local-qwen', 300, 75, 375, 0),
            (3, '2026-11-29T10:02:00-03:00', '2026-11', 3, 1, 'turn', 'numero', 'havia CPF na mensagem', 'local-qwen', 600, 75, 675, 0),
            (4, '2026-11-29T10:03:00-03:00', '2026-11', 3, 1, 'turn', 'numero', 'havia CPF na mensagem', 'local-qwen', 600, 133, 733, 0);
        """
    )
    con.close()


def test_migration_keeps_the_four_real_events(tmp_path):
    # O banco de verdade fica fora do git e só existe na máquina do autor.
    live_before = _rows(LIVE) if LIVE.is_file() else []
    if live_before:
        assert len(live_before) >= 4
        assert [row[11] for row in live_before[:4]] == [367, 375, 675, 733]
    copy = tmp_path / "switch.db"
    _old_schema(copy)
    before = _rows(copy)

    store = Store(copy)
    store.init()
    assert _rows(copy) == before
    con = sqlite3.connect(copy)
    caps = [row[0] for row in con.execute("SELECT monthly_cap_tokens FROM sectors")]
    limits = [row[0] for row in con.execute("SELECT monthly_limit_tokens FROM users")]
    assert caps == [None, None, None]
    assert limits == [None] * 8
    columns = [row[1] for row in con.execute("PRAGMA table_info(usage_events)")]
    assert set(columns) == EVENT_COLUMNS
    for banned in ("content", "message", "text", "question", "answer", "page_content"):
        assert banned not in columns
    sql = con.execute(
        "SELECT sql FROM sqlite_master WHERE name = 'usage_events'"
    ).fetchone()[0]
    assert "blocked_by_limit" in sql
    con.close()

    ana = store.user_by_email(ANA)
    financeiro = store.sector_by_slug("financeiro")
    store.add_event(
        user_id=ana["id"],
        sector_id=financeiro["id"],
        event_type="blocked_by_limit",
        route="forte",
        route_reason="bloqueado por limite",
    )
    store.init()
    kept = _rows(copy)
    assert kept[:4] == before
    assert len(kept) == 5
    assert kept[4][5] == "blocked_by_limit"

    con = sqlite3.connect(copy)
    with pytest.raises(sqlite3.IntegrityError):
        con.execute(
            """
            INSERT INTO usage_events (created_at, month_key, user_id, event_type)
            VALUES ('2026-11-01T00:00:00-03:00', '2026-11', ?, 'outro')
            """,
            (ana["id"],),
        )
    con.close()
    assert _rows(LIVE) == live_before


def test_cap_cannot_fall_below_what_is_already_distributed(tmp_path):
    client, _store, _gateway = _client(tmp_path)
    assert _put_cap(client, 10000).status_code == 200
    assert _put_limit(client, ANA, 6000).status_code == 200
    refused = _put_cap(client, 5000)
    assert refused.status_code == 422
    assert "6000" in refused.json()["detail"]
    still = client.get("/api/uso", params={"user_email": ADMIN}).json()
    financeiro = next(sector for sector in still["sectors"] if sector["slug"] == "financeiro")
    assert financeiro["monthly_cap_tokens"] == 10000
    assert financeiro["reserve_tokens"] == 4000
    kept = _put_cap(client, 6000)
    assert kept.status_code == 200
    body = kept.json()
    assert body["monthly_cap_tokens"] == 6000
    assert body["reserve_tokens"] == 0
    assert body["distributed_tokens"] + body["reserve_tokens"] == body["effective_cap_tokens"]
    denied = _put_cap(client, 6000, email=HELENA)
    assert denied.status_code == 403
    negative = _put_cap(client, -1)
    assert negative.status_code == 422


def test_gestor_distributes_limits_inside_the_reserve(tmp_path):
    client, store, _gateway = _client(tmp_path)
    assert _put_cap(client, 10000).status_code == 200
    ana = _put_limit(client, ANA, 4000)
    assert ana.status_code == 200
    helena = _put_limit(client, HELENA, 3000)
    assert helena.status_code == 200
    body = helena.json()
    assert body["sector"]["distributed_tokens"] == 7000
    assert body["sector"]["reserve_tokens"] == 3000
    assert body["sector"]["distributed_tokens"] + body["sector"]["reserve_tokens"] == body["sector"]["effective_cap_tokens"]
    bruno = _put_limit(client, BRUNO, 3001)
    assert bruno.status_code == 422
    assert store.user_by_email(BRUNO)["monthly_limit_tokens"] is None
    still = _put_limit(client, HELENA, 3000).json()
    assert still["sector"]["reserve_tokens"] == 3000
    closed = _put_limit(client, BRUNO, 3000)
    assert closed.status_code == 200
    assert closed.json()["sector"]["reserve_tokens"] == 0
    assert _put_limit(client, ANA, 1000, actor=IGOR).status_code == 403
    assert _put_limit(client, ANA, 1000, actor=ADMIN).status_code == 403
    assert _put_limit(client, ANA, 1000, actor=BRUNO).status_code == 403
    removed = _put_limit(client, BRUNO, None)
    assert removed.status_code == 200
    assert removed.json()["monthly_limit_tokens"] is None
    assert removed.json()["sector"]["reserve_tokens"] == 3000
    bare_client, bare_store, _bare_gateway = _client(tmp_path / "other")
    bare = bare_client.put(
        f"/api/pessoas/{ANA}/limite",
        params={"user_email": HELENA},
        json={"monthly_limit_tokens": 10},
    )
    assert bare.status_code == 422
    assert NO_CAP in bare.json()["detail"]
    assert bare_store.user_by_email(ANA)["monthly_limit_tokens"] is None
    assert store.user_by_email(ANA)["monthly_limit_tokens"] == 4000
    admin_target = client.put(
        f"/api/pessoas/{ADMIN}/limite",
        params={"user_email": HELENA},
        json={"monthly_limit_tokens": 10},
    )
    assert admin_target.status_code == 422


def test_limit_phrases_stay_character_for_character():
    assert COUNTER_PREFIX == "Limite do mês (rota forte): "
    assert WARNING == "Aviso: você atingiu 80% do seu limite mensal na rota forte."
    assert AT_LIMIT_COLAB == (
        "Você atingiu 100% do seu limite mensal na rota forte. "
        "Peça aumento ao gestor do seu setor."
    )
    assert AT_LIMIT_GESTOR == (
        "Você atingiu 100% do seu limite mensal na rota forte. "
        "Ajuste seu limite ou use a reserva na página de uso."
    )
    assert GESTOR_NO_LIMIT == "Defina seu limite na página de uso antes de usar a rota forte."
    assert COLAB_NO_LIMIT == "Seu gestor ainda não definiu o seu limite."
    assert NO_CAP == "O administrador ainda não definiu o teto do setor."


def test_strong_route_stops_without_a_cap_or_a_limit(tmp_path):
    gateway = Tokens()
    client, store, _gateway = _client(tmp_path, gateway)
    blocked = _ask(client, "Revise este contrato")
    assert blocked.status_code == 429
    assert blocked.json()["detail"] == COLAB_NO_LIMIT
    assert gateway.calls == []
    con = sqlite3.connect(tmp_path / "switch.db")
    rows = list(con.execute("SELECT event_type, route, route_reason FROM usage_events"))
    stored = str(rows)
    con.close()
    assert rows == [("blocked_by_limit", "forte", "bloqueado por limite")]
    assert "contrato" not in stored
    assert "Revise" not in blocked.text

    simple = _ask(client, "Qual o prazo de emissão?")
    assert simple.status_code == 200
    assert "Rota: simples" in simple.text
    assert "Modelo: cheap-gemini" in simple.text
    assert gateway.calls == ["cheap-gemini"]
    ana = store.user_by_email(ANA)
    assert store.account(ana["id"])["spent"] == 0
    number = _ask(client, "Confira o CPF 123.456.789-00")
    assert number.status_code == 200
    assert "Rota: número" in number.text
    assert "Modelo: local-qwen" in number.text
    assert store.account(ana["id"])["spent"] == 0

    helena = _ask(client, "Revise este contrato", email=HELENA)
    assert helena.status_code == 429
    assert helena.json()["detail"] == NO_CAP
    assert gateway.calls == ["cheap-gemini", "local-qwen"]
    helena_simple = _ask(client, "Qual o prazo de emissão?", email=HELENA)
    assert helena_simple.status_code == 200
    assert "Modelo: cheap-gemini" in helena_simple.text
    helena_user = store.user_by_email(HELENA)
    assert store.account(helena_user["id"])["spent"] == 0
    assert gateway.calls == ["cheap-gemini", "local-qwen", "cheap-gemini"]
    con = sqlite3.connect(tmp_path / "switch.db")
    blocks = con.execute(
        "SELECT COUNT(*) FROM usage_events WHERE event_type = 'blocked_by_limit'"
    ).fetchone()[0]
    con.close()
    assert blocks == 2

    assert _put_cap(client, 10000).status_code == 200
    own = _ask(client, "Revise este contrato", email=HELENA)
    assert own.status_code == 429
    assert own.json()["detail"] == GESTOR_NO_LIMIT
    assert gateway.calls == ["cheap-gemini", "local-qwen", "cheap-gemini"]


def test_only_the_strong_route_spends_the_limit_and_eighty_warns(tmp_path):
    gateway = Tokens()
    client, _store, _gateway = _client(tmp_path, gateway)
    assert _put_cap(client, 10000).status_code == 200
    assert _put_limit(client, ANA, 1000).status_code == 200

    gateway.prompt, gateway.completion = 500, 0
    simple = _ask(client, "Qual a diferença entre nota de débito e crédito?")
    assert simple.status_code == 200
    assert "Modelo: cheap-gemini" in simple.text
    assert "Limite do mês (rota forte): 0 / 1000 tokens (0%)" in simple.text
    assert "Aviso:" not in simple.text

    gateway.prompt, gateway.completion = 700, 99
    almost = _ask(client, "Revise este contrato", stream=True)
    assert almost.status_code == 200
    assert "Limite do mês (rota forte): 799 / 1000 tokens (79%)" in almost.text
    assert WARNING not in almost.text

    gateway.prompt, gateway.completion = 1, 0
    reached = _ask(client, "Revise este contrato de novo")
    assert reached.status_code == 200
    visible = reached.json()["choices"][0]["message"]["content"]
    assert "Limite do mês (rota forte): 800 / 1000 tokens (80%)" in visible
    assert WARNING in visible
    assert "Rota: forte" in visible
    assert gateway.calls == ["cheap-gemini", "strong-gemini", "strong-gemini"]


def test_next_month_starts_at_zero_and_keeps_the_limit(tmp_path):
    client, store, _gateway = _client(tmp_path)
    assert _put_cap(client, 10000).status_code == 200
    assert _put_limit(client, ANA, 1000).status_code == 200
    ana = store.user_by_email(ANA)
    financeiro = store.sector_by_slug("financeiro")
    store.add_event(
        user_id=ana["id"],
        sector_id=financeiro["id"],
        event_type="turn",
        route="forte",
        route_reason="nenhum dos dois",
        model_id="strong-gemini",
        prompt_tokens=900,
        completion_tokens=0,
        cost_usd=0.01,
        at=datetime(2026, 11, 20, 12, tzinfo=TZ),
    )
    december = client.get(
        "/api/uso",
        params={"month": "2026-12", "user_email": ANA},
    ).json()
    assert december["person"]["spent_strong_tokens"] == 0
    assert december["person"]["monthly_limit_tokens"] == 1000
    assert december["person"]["percent"] == 0
    november = client.get(
        "/api/uso",
        params={"month": "2026-11", "user_email": ANA},
    ).json()
    assert november["person"]["spent_strong_tokens"] == 900
    assert november["person"]["percent"] == 90
    assert store.sector_by_slug("financeiro")["monthly_cap_tokens"] == 10000
    assert store.user_by_email(ANA)["monthly_limit_tokens"] == 1000


def test_each_profile_sees_only_its_own_usage(tmp_path):
    client, store, _gateway = _client(tmp_path)
    ana = store.user_by_email(ANA)
    igor = store.user_by_email(IGOR)
    financeiro = store.sector_by_slug("financeiro")
    juridico = store.sector_by_slug("juridico")
    store.add_event(
        user_id=ana["id"],
        sector_id=financeiro["id"],
        event_type="turn",
        route="forte",
        route_reason="nenhum dos dois",
        model_id="strong-gemini",
        prompt_tokens=500,
        completion_tokens=200,
        cost_usd=0.006,
        at=datetime(2026, 11, 15, 11, tzinfo=TZ),
    )
    store.add_event(
        user_id=igor["id"],
        sector_id=juridico["id"],
        event_type="turn",
        route="simples",
        route_reason="pedido curto e direto",
        model_id="local-qwen",
        prompt_tokens=50,
        completion_tokens=0,
        cost_usd=0,
        at=datetime(2026, 11, 15, 12, tzinfo=TZ),
    )

    admin = client.get("/api/uso", params={"user_email": ADMIN, "month": "2026-11"})
    assert admin.status_code == 200
    admin_body = admin.json()
    assert admin_body["viewer"]["role"] == "admin"
    assert [sector["slug"] for sector in admin_body["sectors"]] == ["financeiro", "juridico", "rh"]
    assert "company" in admin_body
    financeiro_row = admin_body["sectors"][0]
    assert financeiro_row["cap_notice"] == "o administrador ainda não definiu o teto do setor"
    page = client.get("/uso", params={"user_email": ADMIN, "month": "2026-11"})
    assert page.status_code == 200
    assert "Salvar teto" in page.text
    assert "A empresa não tem teto." in page.text
    assert page.text.index("Financeiro") < page.text.index("Jurídico") < page.text.index(">RH<")

    saved = _put_cap(client, 10000)
    assert saved.status_code == 200
    painted = client.get("/uso", params={"user_email": ADMIN, "month": "2026-11"})
    assert "Teto 10000 · distribuído 0 · reserva 10000" in painted.text

    gestor = client.get(
        "/api/uso",
        headers={"X-User-Email": HELENA},
        params={"user_email": ADMIN, "month": "2026-11"},
    )
    assert gestor.status_code == 200
    gestor_body = gestor.json()
    assert gestor_body["viewer"]["role"] == "gestor"
    assert [sector["slug"] for sector in gestor_body["sectors"]] == ["financeiro"]
    assert "company" not in gestor_body
    gestor_page = client.get("/uso", params={"user_email": HELENA, "month": "2026-11"})
    assert "Salvar limite" in gestor_page.text
    assert "Jurídico" not in gestor_page.text
    assert ">RH<" not in gestor_page.text
    assert "Igor" not in gestor_page.text
    assert _put_limit(client, ANA, 4000).status_code == 200
    updated = client.get("/uso", params={"user_email": HELENA, "month": "2026-11"})
    assert "Teto 10000 · distribuído 4000 · reserva 6000" in updated.text

    person = client.get(
        "/api/uso",
        params={"user_email": ANA, "month": "2026-11", "machine_monthly_usd": "100"},
    )
    assert person.status_code == 200
    raw = person.text
    assert "US$" not in raw
    assert "cost_usd" not in raw
    assert "cost_label" not in raw
    assert person.json()["person"]["spent_strong_tokens"] == 700
    assert person.json()["person"]["monthly_limit_tokens"] == 4000
    own_page = client.get(
        "/uso",
        params={"user_email": ANA, "month": "2026-11", "machine_monthly_usd": "100"},
    )
    assert own_page.status_code == 200
    assert "US$" not in own_page.text
    assert "cost_usd" not in own_page.text
    assert "cost_label" not in own_page.text
    assert "Bruno" not in own_page.text
    assert "Helena" not in own_page.text
    assert "Limite do mês (rota forte): 700 / 4000 tokens (17%)" in own_page.text

    missing = client.get("/api/uso", params={"month": "2026-11"})
    assert missing.status_code == 403
    unknown = client.get("/uso", params={"user_email": "ninguem@empresa.ficticia"})
    assert unknown.status_code == 403


def _seed_strong(store, email, tokens, hour=12):
    user = store.user_by_email(email)
    sector = store.sector_by_slug(user["sector_slug"])
    store.add_event(
        user_id=user["id"],
        sector_id=sector["id"],
        event_type="turn",
        route="forte",
        route_reason="nenhum dos dois",
        model_id="strong-gemini",
        prompt_tokens=tokens,
        completion_tokens=0,
        cost_usd=0,
        at=datetime(2026, 11, 20, hour, tzinfo=TZ),
    )


def test_strong_route_blocks_at_one_hundred_percent(tmp_path):
    gateway = Tokens(prompt=100, completion=0)
    client, store, _gateway = _client(tmp_path, gateway)
    assert _put_cap(client, 10000).status_code == 200
    assert _put_limit(client, ANA, 1000).status_code == 200
    assert _put_limit(client, HELENA, 1000).status_code == 200
    _seed_strong(store, ANA, 950)
    crossing = _ask(client, "Revise este contrato")
    assert crossing.status_code == 200
    assert "1050 / 1000 tokens (105%)" in crossing.text
    blocked = _ask(client, "Revise este contrato MARCA-BLOQUEIO")
    assert blocked.status_code == 429
    assert blocked.json()["detail"] == AT_LIMIT_COLAB
    assert gateway.calls == ["strong-gemini"]
    con = sqlite3.connect(tmp_path / "switch.db")
    rows = list(con.execute(
        "SELECT event_type, route, route_reason FROM usage_events WHERE user_id = (SELECT id FROM users WHERE email = ?)",
        (ANA,),
    ))
    blob = str(list(con.execute("SELECT * FROM usage_events")))
    con.close()
    assert ("blocked_by_limit", "forte", "bloqueado por limite") in rows
    assert "MARCA-BLOQUEIO" not in blob
    assert "contrato" not in blob

    number = _ask(client, "Confira o CPF 123.456.789-00")
    assert number.status_code == 200
    assert "Rota: número" in number.text
    assert "Modelo: local-qwen" in number.text
    after_number = client.get("/api/uso", params={"user_email": ANA, "month": "2026-11"}).json()
    assert after_number["person"]["spent_strong_tokens"] == 1050
    simple = _ask(client, "Qual o prazo de emissão?")
    assert simple.status_code == 200
    assert "Rota: simples" in simple.text
    assert "Modelo: cheap-gemini" in simple.text
    body = client.get("/api/uso", params={"user_email": ANA, "month": "2026-11"}).json()
    assert body["person"]["spent_strong_tokens"] == 1050
    assert body["person"]["percent"] == 105
    assert body["person"]["state"] == "bloqueado"
    assert gateway.calls == ["strong-gemini", "local-qwen", "cheap-gemini"]
    con = sqlite3.connect(tmp_path / "switch.db")
    blocks = con.execute(
        "SELECT COUNT(*) FROM usage_events WHERE event_type = 'blocked_by_limit' AND user_id = (SELECT id FROM users WHERE email = ?)",
        (ANA,),
    ).fetchone()[0]
    con.close()
    assert blocks == 1

    helena_block = _ask(client, "Revise este contrato", email=HELENA)
    assert helena_block.status_code == 200
    _seed_strong(store, HELENA, 1000, hour=15)
    again = _ask(client, "Revise este contrato", email=HELENA)
    assert again.status_code == 429
    assert again.json()["detail"] == AT_LIMIT_GESTOR


def test_a_zero_limit_blocks_the_first_strong_question(tmp_path):
    gateway = Tokens()
    client, _store, _gateway = _client(tmp_path, gateway)
    assert _put_cap(client, 10000).status_code == 200
    assert _put_limit(client, ANA, 0).status_code == 200
    blocked = _ask(client, "Revise este contrato")
    assert blocked.status_code == 429
    assert blocked.json()["detail"] == AT_LIMIT_COLAB
    assert gateway.calls == []


def test_usage_page_names_eighty_and_blocked(tmp_path):
    client, store, _gateway = _client(tmp_path)
    assert _put_cap(client, 10000).status_code == 200
    assert _put_limit(client, ANA, 1000).status_code == 200
    assert _put_limit(client, BRUNO, 1000).status_code == 200
    assert _put_limit(client, HELENA, 1000).status_code == 200
    _seed_strong(store, ANA, 1050)
    _seed_strong(store, BRUNO, 850, hour=13)
    _seed_strong(store, HELENA, 790, hour=14)
    admin = client.get("/uso", params={"user_email": ADMIN, "month": "2026-11"}).text
    assert "1050 / 1000 (105%) bloqueado" in admin
    assert "850 / 1000 (85%) acima de 80%" in admin
    assert "790 / 1000 (79%)" in admin
    assert "790 / 1000 (79%) acima de 80%" not in admin
    gestor = client.get("/uso", params={"user_email": HELENA, "month": "2026-11"}).text
    assert "bloqueado" in gestor
    assert "acima de 80%" in gestor
    ana = client.get("/uso", params={"user_email": ANA, "month": "2026-11"}).text
    assert "105%" in ana
    assert "bloqueado" in ana
    assert "US$" not in ana
    bruno = client.get("/api/uso", params={"user_email": BRUNO, "month": "2026-11"}).json()
    assert bruno["person"]["percent"] == 85
    assert bruno["person"]["state"] == "acima de 80%"


def test_fresh_seed_starts_without_caps(tmp_path):
    store = Store(tmp_path / "fresh.db")
    store.init()
    store.init()
    con = sqlite3.connect(tmp_path / "fresh.db")
    assert [row[0] for row in con.execute("SELECT monthly_cap_tokens FROM sectors")] == [None, None, None]
    assert [row[0] for row in con.execute("SELECT monthly_limit_tokens FROM users")] == [None] * 8
    con.close()
