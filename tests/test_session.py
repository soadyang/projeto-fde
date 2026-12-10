import sqlite3
from datetime import datetime, timedelta

import pytest
from fastapi.testclient import TestClient

import switch.store
from switch.api import create_app
from switch.avatar import avatar
from switch.session import check_password, hash_password, token_hash
from switch.usage import SAFETY
from tests.conftest import FROZEN_NOW
from tests.sessao import como

ANA = "ana@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
ADMIN = "admin@empresa.ficticia"
SENHA = "senha-sintetica-da-demo"
DENIED = "O e-mail ou a senha não conferem."
NO_SESSION = "Entre com seu e-mail e senha."
CAST = 8


class _Gateway:
    def complete(self, model_id, messages):
        return "texto da resposta", 4, 6


@pytest.fixture
def demo_env(monkeypatch):
    monkeypatch.setenv("SWITCH_DEMO_PASSWORD", SENHA)
    monkeypatch.setenv("SWITCH_DEMO", "1")


def _client(tmp_path):
    app = create_app(db_path=tmp_path / "switch.db", gateway=_Gateway(), api_key="test-key")
    return TestClient(app)


def _entrar(client, email, senha=SENHA):
    return client.post("/api/entrar", json={"email": email, "senha": senha})


def _rows(path, sql):
    con = sqlite3.connect(path)
    try:
        return con.execute(sql).fetchall()
    finally:
        con.close()


def _clock(monkeypatch, moment):
    class _Later(datetime):
        @classmethod
        def now(cls, tz=None):
            value = moment if tz is None else moment.astimezone(tz)
            return cls.fromisoformat(value.isoformat())

    monkeypatch.setattr(switch.store, "datetime", _Later)


def test_right_password_opens_a_session_with_a_safe_cookie(tmp_path, demo_env):
    client = _client(tmp_path)
    response = _entrar(client, ANA)
    assert response.status_code == 200
    body = response.json()
    assert body["pessoa"] == {
        "email": ANA,
        "nome": "Ana Lima",
        "perfil": "colaborador",
        "setor": "Financeiro",
        "setor_slug": "financeiro",
        "inicio": "inicio",
        "cargo": None,
        "avatar": avatar(ANA, None),
    }
    # Critério 32 da R3a: a colaboradora que entrou com senha não tem o atalho.
    assert body["demo"] is False
    cookie = response.headers["set-cookie"]
    assert cookie.startswith("switch_sessao=")
    assert "HttpOnly" in cookie
    assert "SameSite=lax" in cookie or "SameSite=Lax" in cookie
    assert "Path=/" in cookie
    assert "Max-Age=43200" in cookie
    sessao = client.get("/api/sessao")
    assert sessao.status_code == 200
    assert sessao.json()["pessoa"]["email"] == ANA
    assert sessao.json()["demo"] is False
    assert sessao.json()["frase_seguranca"] == SAFETY


def test_wrong_credentials_get_the_same_refusal(tmp_path, demo_env):
    client = _client(tmp_path)
    wrong = _entrar(client, ANA, "outra-senha")
    assert wrong.status_code == 401
    assert wrong.json() == {"detail": DENIED}
    assert "set-cookie" not in wrong.headers
    unknown = _entrar(client, "ninguem@empresa.ficticia")
    assert unknown.status_code == 401
    assert unknown.json() == {"detail": DENIED}
    upper = _entrar(client, "ANA@EMPRESA.FICTICIA")
    assert upper.status_code == 200
    assert upper.json()["pessoa"]["email"] == ANA
    for junk in ({}, {"email": ANA}, {"email": ANA, "senha": 123}, []):
        response = client.post("/api/entrar", json=junk)
        assert response.status_code == 401
        assert response.json() == {"detail": DENIED}


def test_person_without_a_stored_password_cannot_enter(tmp_path, demo_env):
    db = tmp_path / "switch.db"
    client = _client(tmp_path)
    con = sqlite3.connect(db)
    con.execute("UPDATE users SET password_hash = NULL WHERE email = ?", (ANA,))
    con.commit()
    con.close()
    refused = _entrar(client, ANA)
    assert refused.status_code == 401
    assert refused.json() == {"detail": DENIED}
    assert _entrar(client, HELENA).status_code == 200
    # A subida seguinte, com a variável, dá o hash a quem ficou sem.
    again = TestClient(create_app(db_path=db, gateway=_Gateway(), api_key="test-key"))
    assert _entrar(again, ANA).status_code == 200


def test_without_the_variable_nobody_enters_by_password(tmp_path, monkeypatch):
    monkeypatch.delenv("SWITCH_DEMO_PASSWORD", raising=False)
    client = _client(tmp_path)
    for email in (ANA, HELENA, ADMIN):
        for senha in ("", SENHA):
            response = _entrar(client, email, senha)
            assert response.status_code == 401
            assert response.json() == {"detail": DENIED}
    assert _rows(tmp_path / "switch.db", "SELECT password_hash FROM users WHERE password_hash IS NOT NULL") == []


def test_only_hashes_are_stored(tmp_path, demo_env):
    db = tmp_path / "switch.db"
    client = _client(tmp_path)
    response = _entrar(client, HELENA)
    token = client.cookies.get("switch_sessao")
    assert token
    hashes = _rows(db, "SELECT email, password_hash FROM users")
    assert len(hashes) == CAST
    for _email, stored in hashes:
        assert stored.startswith("scrypt$")
        assert SENHA not in stored
        assert check_password(SENHA, stored)
    # Sal por pessoa: a mesma senha dá hashes diferentes.
    assert len({stored for _email, stored in hashes}) == CAST
    for table in ("users", "sessions", "sectors", "usage_events"):
        for row in _rows(db, f"SELECT * FROM {table}"):
            assert SENHA not in " ".join(str(value) for value in row)
            assert token not in " ".join(str(value) for value in row)
    assert _rows(db, "SELECT token_hash FROM sessions") == [(token_hash(token),)]
    assert response.status_code == 200


def test_a_second_start_keeps_the_existing_hash(tmp_path, monkeypatch, demo_env):
    db = tmp_path / "switch.db"
    _client(tmp_path)
    before = dict(_rows(db, "SELECT email, password_hash FROM users"))
    monkeypatch.setenv("SWITCH_DEMO_PASSWORD", "outra-senha-sintetica")
    client = TestClient(create_app(db_path=db, gateway=_Gateway(), api_key="test-key"))
    assert dict(_rows(db, "SELECT email, password_hash FROM users")) == before
    assert _entrar(client, ANA).status_code == 200
    assert _entrar(client, ANA, "outra-senha-sintetica").status_code == 401


def test_session_dies_after_twelve_hours(tmp_path, monkeypatch, demo_env):
    client = _client(tmp_path)
    assert _entrar(client, ANA).status_code == 200
    _clock(monkeypatch, FROZEN_NOW + timedelta(hours=11, minutes=59))
    assert client.get("/api/sessao").status_code == 200
    _clock(monkeypatch, FROZEN_NOW + timedelta(hours=12))
    expired = client.get("/api/sessao")
    assert expired.status_code == 401
    assert expired.json() == {"detail": NO_SESSION}
    assert client.get("/api/uso").status_code == 401


def test_no_cookie_or_a_forged_cookie_is_401(tmp_path, demo_env):
    client = _client(tmp_path)
    assert client.get("/api/sessao").status_code == 401
    client.cookies.set("switch_sessao", "inventado")
    assert client.get("/api/sessao").status_code == 401
    # O cookie do produto antigo não vale mais.
    client.cookies.clear()
    client.cookies.set("token", "qualquer")
    assert client.get("/api/sessao").status_code == 401


def test_identity_comes_only_from_the_session(tmp_path, demo_env):
    client = _client(tmp_path)
    como(client, ANA)
    usage = client.get("/api/uso", params={"user_email": ADMIN}, headers={"X-User-Email": ADMIN})
    assert usage.status_code == 200
    assert usage.json()["viewer"]["email"] == ANA
    assert "company" not in usage.json()
    records = client.get("/api/registros", params={"user_email": ADMIN})
    assert records.json()["viewer"]["email"] == ANA
    cap = client.put(
        "/api/setores/financeiro/teto",
        params={"user_email": ADMIN},
        headers={"X-User-Email": ADMIN},
        json={"monthly_cap_tokens": 5000},
    )
    assert cap.status_code == 403

    client.cookies.clear()
    calls = [
        ("get", "/api/uso", None),
        ("get", "/api/registros", None),
        ("put", "/api/setores/financeiro/teto", {"monthly_cap_tokens": 5000}),
        ("put", f"/api/pessoas/{ANA}/limite", {"monthly_limit_tokens": 100}),
        ("post", f"/api/pessoas/{ANA}/bonus", {"tokens": 10, "month": "2026-11"}),
        ("post", "/api/setores/financeiro/bonus", {"tokens": 10, "month": "2026-11"}),
    ]
    for method, path, body in calls:
        for who in (ADMIN, HELENA):
            kwargs = {"headers": {"X-User-Email": who}, "params": {"user_email": who}}
            if body is not None:
                kwargs["json"] = body
            response = getattr(client, method)(path, **kwargs)
            assert response.status_code == 401, (method, path)
            assert response.json() == {"detail": NO_SESSION}


def test_leaving_ends_the_session(tmp_path, demo_env):
    client = _client(tmp_path)
    assert _entrar(client, ANA).status_code == 200
    old = client.cookies.get("switch_sessao")
    out = client.post("/api/sair")
    assert out.status_code == 204
    assert "switch_sessao=" in out.headers["set-cookie"]
    assert "Max-Age=0" in out.headers["set-cookie"] or "expires=" in out.headers["set-cookie"].lower()
    assert _rows(tmp_path / "switch.db", "SELECT * FROM sessions") == []
    client.cookies.clear()
    client.cookies.set("switch_sessao", old)
    assert client.get("/api/sessao").status_code == 401
    # Sair sem sessão não quebra.
    client.cookies.clear()
    assert client.post("/api/sair").status_code == 204


def test_demo_lists_the_cast_and_swaps_without_a_password(tmp_path, demo_env):
    client = _client(tmp_path)
    # Critério 33: só quem entrou como administrador lista e troca; a colaboradora recebe 403.
    assert _entrar(client, ANA).status_code == 200
    assert client.get("/api/elenco").status_code == 403
    assert client.post("/api/trocar", json={"email": HELENA}).status_code == 403
    assert client.post("/api/sair").status_code == 204
    assert _entrar(client, ADMIN).status_code == 200
    old = client.cookies.get("switch_sessao")
    cast = client.get("/api/elenco")
    assert cast.status_code == 200
    people = cast.json()["elenco"]
    assert len(people) == CAST
    assert {person["perfil"] for person in people} == {"admin", "gestor", "colaborador"}
    admin = next(person for person in people if person["email"] == ADMIN)
    assert admin["setor"] is None
    assert all(set(person) == {"email", "nome", "perfil", "setor", "setor_slug", "inicio", "cargo", "avatar"} for person in people)

    swapped = client.post("/api/trocar", json={"email": HELENA})
    assert swapped.status_code == 200
    assert swapped.json()["pessoa"]["email"] == HELENA
    assert swapped.json()["pessoa"]["perfil"] == "gestor"
    assert client.get("/api/sessao").json()["pessoa"]["email"] == HELENA
    assert client.get("/api/uso").json()["viewer"]["email"] == HELENA
    # A sessão anterior acabou.
    fresh = TestClient(client.app)
    fresh.cookies.set("switch_sessao", old)
    assert fresh.get("/api/sessao").status_code == 401
    assert _rows(tmp_path / "switch.db", "SELECT COUNT(*) FROM sessions") == [(1,)]

    missing = client.post("/api/trocar", json={"email": "ninguem@empresa.ficticia"})
    assert missing.status_code == 404
    assert client.get("/api/sessao").json()["pessoa"]["email"] == HELENA


def test_demo_needs_a_session(tmp_path, demo_env):
    client = _client(tmp_path)
    assert client.get("/api/elenco").status_code == 401
    assert client.post("/api/trocar", json={"email": ADMIN}).status_code == 401


def test_without_demo_the_shortcut_does_not_exist(tmp_path, monkeypatch):
    monkeypatch.setenv("SWITCH_DEMO_PASSWORD", SENHA)
    monkeypatch.delenv("SWITCH_DEMO", raising=False)
    client = _client(tmp_path)
    assert _entrar(client, ANA).json()["demo"] is False
    assert client.get("/api/sessao").json()["demo"] is False
    assert client.get("/api/elenco").status_code == 404
    assert client.post("/api/trocar", json={"email": ADMIN}).status_code == 404
    assert client.get("/api/sessao").json()["pessoa"]["email"] == ANA
    monkeypatch.setenv("SWITCH_DEMO", "0")
    off = _client(tmp_path / "off")
    assert _entrar(off, ANA).status_code == 200
    assert off.get("/api/elenco").status_code == 404


def test_password_hash_format():
    stored = hash_password("abc")
    scheme, n, r, p, salt, digest = stored.split("$")
    assert (scheme, n, r, p) == ("scrypt", "16384", "8", "1")
    assert len(bytes.fromhex(salt)) == 16
    assert len(bytes.fromhex(digest)) == 32
    assert check_password("abc", stored)
    assert not check_password("abd", stored)
    assert not check_password("abc", None)
    assert not check_password("abc", "lixo")
