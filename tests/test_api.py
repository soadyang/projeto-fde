import json
import sqlite3
from decimal import Decimal

import httpx
import pytest
from fastapi.testclient import TestClient

from switch.api import create_app
from switch.gateway import GatewayError, LiteLLMGateway
from switch.pricing import cost_usd
from tests.pdf_bytes import empty_pdf, pdf_with_text
from tests.sessao import como

KEY = "test-key"
ANA = "ana@empresa.ficticia"
GESTOR = "gestor.financeiro@empresa.ficticia"
ADMIN = "admin@empresa.ficticia"
COLUMNS = {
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


class SpyGateway:
    def __init__(self, prompt=4, completion=6, text="texto da resposta"):
        self.prompt = prompt
        self.completion = completion
        self.text = text
        self.calls = []

    def complete(self, model_id, messages):
        self.calls.append((model_id, messages))
        return self.text, self.prompt, self.completion


class BoomGateway:
    def __init__(self):
        self.calls = []

    def complete(self, model_id, messages):
        self.calls.append(model_id)
        raise GatewayError("falhou")


@pytest.fixture
def world(tmp_path):
    gateway = SpyGateway()
    db_path = tmp_path / "switch.db"
    app = create_app(db_path=db_path, gateway=gateway, api_key=KEY)
    client = TestClient(app)
    return client, gateway, db_path


def _headers(email=ANA):
    return {"Authorization": f"Bearer {KEY}", "X-OpenWebUI-User-Email": email}


def _events(path):
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    columns = [row[1] for row in con.execute("PRAGMA table_info(usage_events)")]
    rows = [dict(row) for row in con.execute("SELECT * FROM usage_events ORDER BY id")]
    con.close()
    return columns, rows


def _blob(rows):
    return json.dumps(rows, ensure_ascii=False)


def _grant(client, email=ANA, sector="financeiro", cap=100000, limit=100000):
    gestor = {
        "financeiro": GESTOR,
        "juridico": "gestor.juridico@empresa.ficticia",
        "rh": "gestor.rh@empresa.ficticia",
    }[sector]
    cap_resp = como(client, ADMIN).put(
        f"/api/setores/{sector}/teto",
        json={"monthly_cap_tokens": cap},
    )
    assert cap_resp.status_code == 200, cap_resp.text
    limit_resp = como(client, gestor).put(
        f"/api/pessoas/{email}/limite",
        json={"monthly_limit_tokens": limit},
    )
    assert limit_resp.status_code == 200, limit_resp.text


def _ask(client, content, email=ANA, model="setor-financeiro", stream=False):
    return client.post(
        "/v1/chat/completions",
        headers=_headers(email),
        json={
            "model": model,
            "stream": stream,
            "messages": [{"role": "user", "content": content}],
        },
    )


def test_models_require_the_internal_key(world):
    client, _, _ = world
    denied = client.get("/v1/models")
    assert denied.status_code == 401
    listed = client.get("/v1/models", headers={"Authorization": f"Bearer {KEY}"})
    assert listed.status_code == 200
    assert {item["id"] for item in listed.json()["data"]} == {
        "setor-financeiro",
        "setor-juridico",
        "setor-rh",
    }


def test_number_route_is_answered_once_and_stored_without_the_text(world):
    client, gateway, db_path = world
    marker = "123.456.789-00"
    response = _ask(client, f"Confira o CPF {marker}")
    assert response.status_code == 200
    body = response.json()
    visible = body["choices"][0]["message"]["content"]
    assert visible.startswith("texto da resposta")
    assert "Rota: número" in visible
    assert "Motivo: havia CPF na mensagem" in visible
    assert "Modelo: local-qwen" in visible
    assert "Tokens: 4 + 6 = 10" in visible
    assert body["usage"]["total_tokens"] == 10
    assert [call[0] for call in gateway.calls] == ["local-qwen"]
    assert marker in json.dumps(gateway.calls[0][1])

    columns, rows = _events(db_path)
    assert set(columns) == COLUMNS
    assert len(rows) == 1
    row = rows[0]
    assert row["event_type"] == "turn"
    assert row["route"] == "numero"
    assert row["route_reason"] == "havia CPF na mensagem"
    assert row["model_id"] == "local-qwen"
    assert row["prompt_tokens"] == 4
    assert row["completion_tokens"] == 6
    assert row["total_tokens"] == 10
    assert f"{row['cost_usd']:.6f}" == "0.000000"
    stored = _blob(rows)
    assert marker not in stored
    assert "texto da resposta" not in stored
    assert "Confira" not in stored


def test_stream_carries_the_same_footer(world):
    client, _, db_path = world
    response = _ask(client, "Qual a diferença entre nota de débito e crédito?", stream=True)
    assert response.status_code == 200
    assert "text/event-stream" in response.headers["content-type"]
    assert "Rota: simples" in response.text
    assert "Motivo: pedido curto e direto" in response.text
    assert "Modelo: cheap-gemini" in response.text
    assert "Tokens: 4 + 6 = 10" in response.text
    assert response.text.strip().endswith("data: [DONE]")
    _, rows = _events(db_path)
    assert rows[0]["route"] == "simples"
    assert "diferença" not in _blob(rows)


def test_earlier_turn_keeps_the_number_route(world):
    client, gateway, db_path = world
    response = client.post(
        "/v1/chat/completions",
        headers=_headers(),
        json={
            "model": "setor-financeiro",
            "messages": [
                {"role": "user", "content": "o CPF é 123.456.789-00"},
                {"role": "assistant", "content": "anotei"},
                {"role": "user", "content": "resuma em 3 tópicos"},
            ],
        },
    )
    assert response.status_code == 200
    assert "Motivo: havia CPF na conversa anterior" in response.json()["choices"][0]["message"]["content"]
    assert gateway.calls[0][0] == "local-qwen"
    assert "123.456.789-00" not in _blob(_events(db_path)[1])


def test_strong_route_uses_the_official_price(world, tmp_path):
    gateway = SpyGateway(prompt=500, completion=200, text="clausulas")
    db_path = tmp_path / "forte.db"
    app = create_app(db_path=db_path, gateway=gateway, api_key=KEY)
    client = TestClient(app)
    _grant(client)
    response = _ask(client, "Revise este contrato e aponte riscos trabalhistas")
    assert response.status_code == 200
    visible = response.json()["choices"][0]["message"]["content"]
    assert "Rota: forte" in visible
    assert "Motivo: nenhum dos dois" in visible
    assert "Modelo: strong-gemini" in visible
    assert "Tokens: 500 + 200 = 700" in visible
    assert gateway.calls[0][0] == "strong-gemini"
    _, rows = _events(db_path)
    assert rows[0]["route"] == "forte"
    assert round(rows[0]["cost_usd"], 6) == 0.006
    assert "contrato" not in _blob(rows).lower()


def test_denied_sector_and_admin_stop_before_the_model(world):
    client, gateway, db_path = world
    secret = "TEXTO-SECRETO-403"
    finance_to_legal = _ask(client, secret, email=ANA, model="setor-juridico")
    assert finance_to_legal.status_code == 403
    assert finance_to_legal.json()["detail"] == "Você não tem acesso a este setor."
    admin = _ask(client, secret, email=ADMIN, model="setor-financeiro")
    assert admin.status_code == 403
    allowed = _ask(client, "Qual a diferença entre nota de débito e crédito?", email=GESTOR)
    assert allowed.status_code == 200
    assert gateway.calls[0][0] == "cheap-gemini"
    assert len(gateway.calls) == 1
    _, rows = _events(db_path)
    denied = [row for row in rows if row["event_type"] == "access_denied"]
    assert len(denied) == 2
    assert {row["route"] for row in denied} == {None}
    assert secret not in _blob(rows)


def test_unknown_user_is_401_and_writes_nothing(world):
    client, gateway, db_path = world
    response = _ask(client, "oi", email="ninguem@empresa.ficticia")
    assert response.status_code == 401
    assert response.json()["detail"] == "Não reconheço este usuário."
    assert gateway.calls == []
    assert _events(db_path)[1] == []


def test_simple_route_records_the_cheap_rate(tmp_path):
    question = "Qual a diferença entre nota de débito e crédito?"
    for prompt, completion, expected in (
        (500, 200, Decimal("0.000425")),
        (0, 0, Decimal("0.000000")),
    ):
        gateway = SpyGateway(prompt=prompt, completion=completion, text="nota")
        db_path = tmp_path / f"simples-{prompt}.db"
        app = create_app(db_path=db_path, gateway=gateway, api_key=KEY)
        client = TestClient(app)
        response = _ask(client, question)
        assert response.status_code == 200
        visible = response.json()["choices"][0]["message"]["content"]
        assert "Rota: simples" in visible
        assert "Motivo: pedido curto e direto" in visible
        assert "Modelo: cheap-gemini" in visible
        assert gateway.calls[0][0] == "cheap-gemini"
        _, rows = _events(db_path)
        assert rows[0]["model_id"] == "cheap-gemini"
        assert cost_usd("cheap-gemini", prompt, completion) == expected
        assert f"{rows[0]['cost_usd']:.6f}" == f"{expected:.6f}"


def test_gateway_failure_is_502_without_a_turn(world):
    client, _, db_path = world
    boom = BoomGateway()
    client.app.state.gateway = boom
    response = _ask(client, "Qual a diferença entre nota de débito e crédito?")
    assert response.status_code == 502
    assert response.json()["detail"] == "Não foi possível obter resposta do modelo agora. Tente novamente."
    assert boom.calls == ["cheap-gemini"]
    assert _events(db_path)[1] == []


def test_text_pdf_is_extracted_and_other_files_are_refused(world):
    client, gateway, db_path = world
    _grant(client)
    good = pdf_with_text("Contrato de prestacao de servicos")
    accepted = client.put(
        "/process",
        headers={**_headers(), "Content-Type": "application/pdf", "X-Filename": "contrato.pdf"},
        content=good,
    )
    assert accepted.status_code == 200
    page = accepted.json()["page_content"]
    assert "Contrato de prestacao" in page

    asked = _ask(client, f"liste as clausulas de rescisao\n\n{page}")
    assert asked.status_code == 200
    visible = asked.json()["choices"][0]["message"]["content"]
    assert "Rota: forte" in visible
    assert "Motivo: nenhum dos dois" in visible
    assert gateway.calls[-1][0] == "strong-gemini"

    cnpj_pdf = pdf_with_text("Cadastro CNPJ 12.345.678/0001-99")
    loaded = client.put(
        "/process",
        headers={**_headers(), "Content-Type": "application/pdf", "X-Filename": "ficha.pdf"},
        content=cnpj_pdf,
    )
    assert loaded.status_code == 200
    cnpj_text = loaded.json()["page_content"]
    routed = _ask(client, f"resume\n\n{cnpj_text}")
    assert "Motivo: havia CNPJ no anexo" in routed.json()["choices"][0]["message"]["content"]
    assert gateway.calls[-1][0] == "local-qwen"

    samples = [
        ("application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", b"PK\x03\x04MARCA-XLSX-UNICA"),
        ("image/png", b"\x89PNG\r\n\x1a\nMARCA-PNG-UNICA"),
        ("application/pdf", empty_pdf()),
        ("text/plain", good),
    ]
    for content_type, payload in samples:
        refused = client.put(
            "/process",
            headers={**_headers(), "Content-Type": content_type, "X-Filename": "arquivo.bin"},
            content=payload,
        )
        assert refused.status_code == 422
        assert refused.json()["detail"] == "Só aceito PDF de texto. Este arquivo não pôde ser lido."

    _, rows = _events(db_path)
    rejected = [row for row in rows if row["event_type"] == "attachment_rejected"]
    assert len(rejected) == 4
    stored = _blob(rows)
    assert "MARCA-XLSX-UNICA" not in stored
    assert "MARCA-PNG-UNICA" not in stored
    assert "Contrato de prestacao" not in stored
    assert "12.345.678/0001-99" not in stored


def test_a_short_pdf_without_a_keyword_stays_strong_after_the_upload(world):
    client, gateway, _db_path = world
    _grant(client)
    payload = pdf_with_text("Prestacao de servicos entre as partes por doze meses.")
    loaded = client.put(
        "/process",
        headers={**_headers(), "Content-Type": "application/pdf", "X-Filename": "servico.pdf"},
        content=payload,
    )
    assert loaded.status_code == 200
    text = loaded.json()["page_content"]
    assert "contrato" not in text.casefold()
    key = ANA.casefold()
    stored, _stamp = client.app.state.cache._items[key]
    client.app.state.cache._items[key] = (stored, 0)
    asked = _ask(client, f"Qual o prazo?\n\n{text}")
    assert asked.status_code == 200
    visible = asked.json()["choices"][0]["message"]["content"]
    assert "Rota: forte" in visible
    assert "Motivo: nenhum dos dois" in visible
    assert gateway.calls[-1][0] == "strong-gemini"


def test_task_prefix_is_an_ordinary_turn(world):
    # Critério 36: o prefixo "### Task:" passa por decide e vira evento, como qualquer pergunta.
    client, gateway, db_path = world
    response = _ask(client, "### Task:\nGere um título curto")
    assert response.status_code == 200
    visible = response.json()["choices"][0]["message"]["content"]
    assert "Rota: simples" in visible
    assert gateway.calls[0][0] == "cheap-gemini"
    _, rows = _events(db_path)
    assert [row["event_type"] for row in rows] == ["turn"]
    assert rows[0]["route"] == "simples"


def test_network_error_becomes_gateway_error(monkeypatch):
    def boom(*args, **kwargs):
        raise httpx.ConnectError("sem rede")

    monkeypatch.setattr(httpx, "post", boom)
    with pytest.raises(GatewayError):
        LiteLLMGateway("http://litellm:4000", "k").complete("local-qwen", [])
