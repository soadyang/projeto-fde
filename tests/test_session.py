import httpx
from fastapi.testclient import TestClient

from switch.api import create_app

SESSION_DOWN = "Não foi possível confirmar sua sessão no chat agora. Tente novamente."

ANA = "ana@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
ADMIN = "admin@empresa.ficticia"
UNKNOWN = "Não reconheço este usuário."


class _Gateway:
    def complete(self, model_id, messages):
        return "texto da resposta", 4, 6


class _Response:
    def __init__(self, status_code, payload):
        self.status_code = status_code
        self._payload = payload

    def json(self):
        if isinstance(self._payload, Exception):
            raise self._payload
        return self._payload


def _client(tmp_path):
    app = create_app(db_path=tmp_path / "switch.db", gateway=_Gateway(), api_key="test-key")
    return TestClient(app)


def _call(client, method, path, token=None, **kwargs):
    client.cookies.clear()
    if token:
        client.cookies.set("token", token)
    return getattr(client, method)(path, **kwargs)


def _install(monkeypatch, answers):
    def fake_get(url, headers=None, timeout=None):
        token = (headers or {}).get("Authorization", "").removeprefix("Bearer ").strip()
        answers.setdefault("_calls", []).append((url, token, timeout))
        outcome = answers[token]
        if isinstance(outcome, Exception):
            raise outcome
        status, payload = outcome
        return _Response(status, payload)

    monkeypatch.setattr("switch.session.httpx.get", fake_get)
    return answers


def test_cookie_opens_each_profile_without_a_query_email(tmp_path, monkeypatch):
    monkeypatch.delenv("OPENWEBUI_BASE_URL", raising=False)
    client = _client(tmp_path)
    calls = _install(
        monkeypatch,
        {
            "ana": (200, {"email": ANA}),
            "helena": (200, {"email": HELENA}),
            "admin": (200, {"email": ADMIN}),
        },
    )
    uso = _call(client, "get", "/uso", "ana")
    assert uso.status_code == 200
    assert "US$" not in uso.text
    registros = _call(client, "get", "/registros", "ana")
    assert registros.status_code == 200
    assert "US$" not in registros.text
    api_uso = _call(client, "get", "/api/uso", "ana")
    assert api_uso.status_code == 200
    assert api_uso.json()["viewer"]["role"] == "colaborador"
    assert "company" not in api_uso.json()
    assert "US$" not in api_uso.text
    api_registros = _call(client, "get", "/api/registros", "ana")
    assert api_registros.status_code == 200
    assert api_registros.json()["viewer"]["email"] == ANA
    company = _call(client, "get", "/api/uso", "admin")
    assert company.status_code == 200
    assert "company" in company.json()
    cap = _call(
        client,
        "put",
        "/api/setores/financeiro/teto",
        "admin",
        json={"monthly_cap_tokens": 5000},
    )
    assert cap.status_code == 200
    limit = _call(
        client,
        "put",
        f"/api/pessoas/{ANA}/limite",
        "helena",
        json={"monthly_limit_tokens": 1000},
    )
    assert limit.status_code == 200
    person_bonus = _call(
        client,
        "post",
        f"/api/pessoas/{ANA}/bonus",
        "helena",
        json={"tokens": 10, "month": "2026-11"},
    )
    assert person_bonus.status_code == 200
    sector_bonus = _call(
        client,
        "post",
        "/api/setores/financeiro/bonus",
        "admin",
        json={"tokens": 10, "month": "2026-11"},
    )
    assert sector_bonus.status_code == 200
    url, token, timeout = calls["_calls"][0]
    assert url == "http://open-webui:8080/api/v1/auths/"
    assert token == "ana"
    assert timeout == 3.0


def test_a_live_cookie_ignores_another_email(tmp_path, monkeypatch):
    client = _client(tmp_path)
    _install(monkeypatch, {"ana": (200, {"email": ANA})})
    usage = _call(client, "get", "/api/uso", "ana", params={"user_email": ADMIN})
    assert usage.status_code == 200
    assert usage.json()["viewer"]["role"] == "colaborador"
    assert "company" not in usage.json()
    assert "US$" not in usage.text
    cap = _call(
        client,
        "put",
        "/api/setores/financeiro/teto",
        "ana",
        headers={"X-User-Email": ADMIN},
        json={"monthly_cap_tokens": 5000},
    )
    assert cap.status_code == 403


def test_unknown_cookie_email_does_not_fall_back(tmp_path, monkeypatch):
    client = _client(tmp_path)
    _install(monkeypatch, {"visitante": (200, {"email": "visitante@empresa.ficticia"})})
    response = _call(
        client, "get", "/uso", "visitante", params={"user_email": ADMIN}
    )
    assert response.status_code == 403
    assert response.json()["detail"] == UNKNOWN
    assert "company" not in response.text
    assert "US$" not in response.text


def test_missing_or_dead_cookie_uses_the_old_fallback(tmp_path, monkeypatch):
    client = _client(tmp_path)

    def fail_get(url, headers=None, timeout=None):
        raise AssertionError("Open WebUI não entra quando não há cookie")

    monkeypatch.setattr("switch.session.httpx.get", fail_get)
    missing = client.get("/uso")
    assert missing.status_code == 403
    assert missing.json()["detail"] == UNKNOWN
    missing_api = client.get("/api/uso")
    assert missing_api.status_code == 403
    assert missing_api.json() == {"detail": UNKNOWN}
    admin = client.get("/api/uso", params={"user_email": ADMIN})
    assert admin.status_code == 200
    assert "company" in admin.json()
    header_first = client.get(
        "/api/uso",
        headers={"X-User-Email": ANA},
        params={"user_email": ADMIN},
    )
    assert header_first.status_code == 200
    assert header_first.json()["viewer"]["role"] == "colaborador"

    def dead_get(url, headers=None, timeout=None):
        return _Response(401, {"detail": "expired"})

    monkeypatch.setattr("switch.session.httpx.get", dead_get)
    expired = _call(client, "get", "/uso", "expired")
    assert expired.status_code == 403
    assert expired.json()["detail"] == UNKNOWN
    revived = _call(client, "get", "/api/uso", "expired", params={"user_email": ADMIN})
    assert revived.status_code == 200
    assert revived.json()["viewer"]["role"] == "admin"
    monkeypatch.setattr("switch.session.httpx.get", lambda url, headers=None, timeout=None: _Response(403, {}))
    forbidden = _call(client, "get", "/api/uso", "closed", headers={"X-User-Email": HELENA})
    assert forbidden.status_code == 200
    assert forbidden.json()["viewer"]["email"] == HELENA


def test_chat_outage_with_a_cookie_is_503_without_fallback(tmp_path, monkeypatch):
    client = _client(tmp_path)
    _install(monkeypatch, {"stuck": httpx.TimeoutException("slow")})
    timed_out = _call(client, "get", "/api/uso", "stuck", params={"user_email": ADMIN})
    assert timed_out.status_code == 503
    assert timed_out.json() == {"detail": SESSION_DOWN}
    assert "company" not in timed_out.text
    assert ADMIN not in timed_out.text
    assert "US$" not in timed_out.text
    _install(monkeypatch, {"down": (500, {"detail": "boom"})})
    broken = _call(client, "get", "/uso", "down", params={"user_email": ADMIN})
    assert broken.status_code == 503
    assert broken.json()["detail"] == SESSION_DOWN
    assert "Financeiro" not in broken.text
    _install(monkeypatch, {"blank": (200, {"email": "  "})})
    blank = _call(client, "get", "/api/uso", "blank", params={"user_email": ADMIN})
    assert blank.status_code == 503
    assert blank.json()["detail"] == SESSION_DOWN
    assert "company" not in blank.json()
    _install(monkeypatch, {"offline": httpx.ConnectError("offline")})
    offline = _call(client, "get", "/api/uso", "offline", params={"user_email": ADMIN})
    assert offline.status_code == 503
    assert offline.json()["detail"] == SESSION_DOWN
    assert "company" not in offline.text
    assert ADMIN not in offline.text


def test_a_new_cookie_is_the_next_profile(tmp_path, monkeypatch):
    client = _client(tmp_path)
    calls = _install(
        monkeypatch,
        {
            "helena": (200, {"email": HELENA}),
            "ana": (200, {"email": ANA}),
        },
    )
    first = _call(client, "get", "/api/uso", "helena")
    assert first.json()["viewer"]["email"] == HELENA
    second = _call(client, "get", "/registros", "ana")
    assert second.status_code == 200
    body = _call(client, "get", "/api/uso", "ana")
    assert body.json()["viewer"]["email"] == ANA
    assert body.json()["viewer"]["role"] == "colaborador"
    assert [token for _url, token, _timeout in calls["_calls"]] == ["helena", "ana", "ana"]
