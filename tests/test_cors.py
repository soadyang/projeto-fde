from fastapi.testclient import TestClient

from switch.api import create_app
from tests.sessao import como

ADMIN = "admin@empresa.ficticia"


class _Gateway:
    def complete(self, model_id, messages):
        return "texto da resposta", 4, 6


def _client(tmp_path):
    app = create_app(db_path=tmp_path / "switch.db", gateway=_Gateway(), api_key="test-key")
    return TestClient(app)


def test_no_other_origin_is_allowed(tmp_path, monkeypatch):
    # O front sai da mesma origem do switch (door 6): nenhuma origem de fora recebe CORS.
    monkeypatch.setenv("OPENWEBUI_PUBLIC_URL", "http://localhost:3000")
    client = _client(tmp_path)
    for origin in ("http://localhost:3000", "https://evil.example"):
        preflight = client.options(
            "/api/setores/financeiro/teto",
            headers={"Origin": origin, "Access-Control-Request-Method": "PUT"},
        )
        assert "access-control-allow-origin" not in preflight.headers
        usage = como(client, ADMIN).get("/api/uso", headers={"Origin": origin})
        assert usage.status_code == 200
        assert "access-control-allow-origin" not in usage.headers
        assert "access-control-allow-credentials" not in usage.headers
