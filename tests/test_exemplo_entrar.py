"""Validação externa, S2: o produto de exemplo não muda quando alguém entra (critérios 7 a 9; AD-069).

Dados sintéticos, banco temporário. O relógio da suíte está parado em 30/11/2026.
"""

import sqlite3
from datetime import date

import pytest
from fastapi.testclient import TestClient

from switch import exemplo
from switch.api import create_app
from tests.sessao import como

HOJE = date(2026, 11, 30)
SENHA = "senha-sintetica"
ADMIN = "renata.campos@empresa.ficticia"
LEONARDO = f"{exemplo.PENDENTE}@empresa.ficticia"


class _Gateway:
    def complete(self, model_id, messages):  # pragma: no cover - nada aqui chama modelo
        raise AssertionError("entrar não chama modelo")


def _users(path):
    con = sqlite3.connect(path)
    try:
        return con.execute("SELECT * FROM users ORDER BY id").fetchall()
    finally:
        con.close()


@pytest.fixture
def senha(monkeypatch):
    monkeypatch.setenv("SWITCH_DEMO", "1")
    monkeypatch.setenv("SWITCH_DEMO_PASSWORD", SENHA)
    monkeypatch.delenv("SWITCH_USD_BRL", raising=False)


@pytest.fixture
def app(senha, tmp_path, monkeypatch):
    monkeypatch.setenv("SWITCH_EXEMPLO", "1")
    path = tmp_path / "exemplo" / "exemplo.db"
    path.parent.mkdir()
    exemplo.gerar(path, HOJE)
    return create_app(db_path=path, gateway=_Gateway(), api_key="k")


def _pendente(app, email=LEONARDO):
    admin = como(TestClient(app), ADMIN)
    pessoa = admin.get(f"/api/pessoas/{email}")
    if pessoa.status_code == 200:
        return pessoa.json()["primeiro_acesso_pendente"]
    rows = admin.get("/api/pessoas").json()["pessoas"]
    return next(p for p in rows if p["email"] == email)["primeiro_acesso_pendente"]


def _entrar(client, email):
    client.cookies.clear()
    response = client.post("/api/entrar", json={"email": email, "senha": SENHA})
    assert response.status_code == 200, response.text
    return response


def test_entering_the_example_writes_nothing_in_users(app):
    antes = _users(app.state.store.path)
    _entrar(TestClient(app), LEONARDO)
    _entrar(TestClient(app), ADMIN)
    assert _users(app.state.store.path) == antes


def test_the_pending_mark_stays_before_during_and_after_a_password_session(app):
    assert _pendente(app) is True
    leonardo = TestClient(app)
    _entrar(leonardo, LEONARDO)
    assert _pendente(app) is True
    assert leonardo.post("/api/sair").status_code == 204
    assert _pendente(app) is True


def test_the_pending_mark_stays_while_an_open_session_is_left_behind(app):
    _entrar(TestClient(app), LEONARDO)
    assert _pendente(app) is True


def test_outside_the_example_the_first_password_entry_is_recorded_once(senha, tmp_path):
    app = create_app(db_path=tmp_path / "switch.db", gateway=_Gateway(), api_key="k")
    ana = "ana@empresa.ficticia"
    assert _pendente_medido(app, ana) is True
    _entrar(TestClient(app), ana)
    primeira = _first_login(app, ana)
    assert primeira is not None
    assert _pendente_medido(app, ana) is False
    _entrar(TestClient(app), ana)
    assert _first_login(app, ana) == primeira


def _pendente_medido(app, email):
    rows = como(TestClient(app), "admin@empresa.ficticia").get("/api/pessoas").json()["pessoas"]
    return next(p for p in rows if p["email"] == email)["primeiro_acesso_pendente"]


def _first_login(app, email):
    con = sqlite3.connect(app.state.store.path)
    try:
        return con.execute("SELECT first_login_at FROM users WHERE email = ?", (email,)).fetchone()[0]
    finally:
        con.close()
