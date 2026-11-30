from fastapi.testclient import TestClient

from switch.api import create_app

ADMIN = "admin@empresa.ficticia"
CHAT = "http://localhost:3000"


class _Gateway:
    def complete(self, model_id, messages):
        return "texto da resposta", 4, 6


def _client(tmp_path):
    app = create_app(db_path=tmp_path / "switch.db", gateway=_Gateway(), api_key="test-key")
    return TestClient(app)


def test_cors_allows_only_the_chat_origin(tmp_path, monkeypatch):
    monkeypatch.setenv("OPENWEBUI_PUBLIC_URL", CHAT)
    client = _client(tmp_path)
    allowed = {
        "Origin": CHAT,
        "Access-Control-Request-Method": "PUT",
        "Access-Control-Request-Headers": "Content-Type, X-User-Email",
    }
    preflight = client.options("/api/setores/financeiro/teto", headers=allowed)
    assert preflight.status_code == 200
    assert preflight.headers["access-control-allow-origin"] == CHAT
    assert preflight.headers["access-control-allow-credentials"] == "true"
    allow_methods = preflight.headers["access-control-allow-methods"]
    for method in ("GET", "PUT", "POST", "OPTIONS"):
        assert method in allow_methods

    usage = client.get("/api/uso", params={"user_email": ADMIN}, headers={"Origin": CHAT})
    assert usage.status_code == 200
    assert usage.headers["access-control-allow-origin"] == CHAT
    assert usage.headers["access-control-allow-credentials"] == "true"

    foreign = client.options(
        "/api/setores/financeiro/teto",
        headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "PUT"},
    )
    assert "access-control-allow-origin" not in foreign.headers
    denied = client.get(
        "/api/uso",
        params={"user_email": ADMIN},
        headers={"Origin": "https://evil.example"},
    )
    assert denied.status_code == 200
    assert "access-control-allow-origin" not in denied.headers

    assert client.get("/uso", params={"user_email": ADMIN}).status_code == 200
    assert client.get("/registros", params={"user_email": ADMIN}).status_code == 200
