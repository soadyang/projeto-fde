"""S2 do núcleo: perguntar nas três rotas, em conversas separadas (critérios 24 a 41)."""

import json
import sqlite3
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

import switch.store
from switch.api import create_app
from switch.conversa import turn_lines
from switch.gateway import GatewayError
from switch.router import decide
from tests.pdf_bytes import empty_pdf, pdf_with_text
from tests.sessao import como

ANA = "ana@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"
GESTOR = "gestor.financeiro@empresa.ficticia"
ADMIN = "admin@empresa.ficticia"
REFUSAL = "Só aceito PDF de texto. Este arquivo não pôde ser lido."
FAILURE = "Não foi possível obter resposta do modelo agora. Tente novamente."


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
    client = TestClient(create_app(db_path=db_path, gateway=gateway, api_key="k"))
    return client, gateway, db_path


def _rows(path, sql):
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    rows = [dict(row) for row in con.execute(sql)]
    con.close()
    return rows


def _events(path):
    return _rows(path, "SELECT * FROM usage_events ORDER BY id")


def _grant(client, email=ANA, cap=100000, limit=100000):
    assert como(client, ADMIN).put("/api/setores/financeiro/teto", json={"monthly_cap_tokens": cap}).status_code == 200
    assert como(client, GESTOR).put(f"/api/pessoas/{email}/limite", json={"monthly_limit_tokens": limit}).status_code == 200


def _new(client):
    response = client.post("/api/conversas")
    assert response.status_code == 201, response.text
    return response.json()["id"]


def _ask(client, conversation_id, mensagem, anexo_id=None, **extra):
    body = {"mensagem": mensagem, **extra}
    if anexo_id is not None:
        body["anexo_id"] = anexo_id
    return client.post(f"/api/conversas/{conversation_id}/turnos", json=body)


def _lines(response):
    assert response.status_code == 200, response.text
    assert response.headers["content-type"].startswith("application/x-ndjson")
    return [json.loads(line) for line in response.text.splitlines() if line.strip()]


def _turn(client, conversation_id, mensagem, anexo_id=None):
    lines = _lines(_ask(client, conversation_id, mensagem, anexo_id))
    assert [line["tipo"] for line in lines] == ["rota", "resposta"], lines
    return lines


def _attach(client, conversation_id, payload, content_type="application/pdf", name="arquivo.pdf"):
    return client.put(
        f"/api/conversas/{conversation_id}/anexo",
        headers={"Content-Type": content_type, "X-Filename": name},
        content=payload,
    )


def _spent(client, email=ANA):
    store = client.app.state.store
    return store.account(store.user_by_email(email)["id"])["spent"]


# ------------------------------------------------------------------ critério 25


def test_admin_is_refused_on_every_conversation_route(world):
    client, gateway, db_path = world
    ana_conv = _new(como(client, ANA))
    como(client, ADMIN)
    calls = [
        client.get("/api/conversas"),
        client.post("/api/conversas"),
        client.get(f"/api/conversas/{ana_conv}"),
        _attach(client, ana_conv, pdf_with_text("texto")),
        _ask(client, ana_conv, "Qual o prazo?"),
    ]
    for response in calls:
        assert response.status_code == 403
        assert response.json()["detail"] == "O administrador não pergunta no chat."
    assert gateway.calls == []
    denied = [row for row in _events(db_path) if row["event_type"] == "access_denied"]
    assert len(denied) == 5
    assert _rows(db_path, "SELECT * FROM turns") == []


def test_conversation_routes_need_a_session(world):
    client, _, _ = world
    client.cookies.clear()
    assert client.get("/api/conversas").status_code == 401
    assert client.post("/api/conversas").status_code == 401


# ------------------------------------------------------------------ critérios 24 e 26


def test_list_is_newest_first_and_only_the_persons_own(world, monkeypatch):
    client, _, _ = world
    base = datetime(2026, 11, 30, 12, tzinfo=timezone(timedelta(hours=-3)))
    tick = {"n": 0}

    class Ticking(datetime):
        @classmethod
        def now(cls, tz=None):
            tick["n"] += 1
            moment = base + timedelta(seconds=tick["n"])
            return cls.fromisoformat((moment if tz is None else moment.astimezone(tz)).isoformat())

    monkeypatch.setattr(switch.store, "datetime", Ticking)
    como(client, ANA)
    first = _new(client)
    second = _new(client)
    _turn(client, second, "Resuma em uma linha")
    _turn(client, first, "Qual o prazo?")
    listed = client.get("/api/conversas").json()["conversas"]
    assert [item["id"] for item in listed] == [first, second]
    assert listed[0]["titulo"] == "Qual o prazo?"

    como(client, BRUNO)
    assert client.get("/api/conversas").json()["conversas"] == []


def test_conversation_without_a_turn_stays_out_of_the_list(world):
    # Decisão do autor no passe de correção (AD-037): a primeira pergunta bloqueada ou o anexo
    # recusado não deixam uma "Nova conversa" vazia na lista; a conversa continua no banco.
    client, _, db_path = world
    como(client, ANA)
    blocked = _new(client)
    assert _ask(client, blocked, "Revise este contrato e aponte os riscos").status_code == 429
    refused = _new(client)
    assert _attach(client, refused, b"nao e pdf", content_type="text/plain", name="a.txt").status_code == 422
    assert client.get("/api/conversas").json()["conversas"] == []
    assert client.get(f"/api/conversas/{blocked}").status_code == 200
    assert len(_rows(db_path, "SELECT id FROM conversations")) == 2

    _turn(client, blocked, "Qual o prazo?")
    assert [item["id"] for item in client.get("/api/conversas").json()["conversas"]] == [blocked]


def test_first_question_names_the_conversation(world):
    client, _, _ = world
    como(client, ANA)
    conv = _new(client)
    long = "Explique a diferença entre nota de débito e nota de crédito no fechamento do mês"
    _turn(client, conv, long)
    assert client.get(f"/api/conversas/{conv}").json()["titulo"] == long[:60]
    _turn(client, conv, "E o prazo?")
    assert client.get(f"/api/conversas/{conv}").json()["titulo"] == long[:60]


# ------------------------------------------------------------------ critérios 27 e 29


def test_new_conversation_inherits_nothing(world):
    client, _, _ = world
    como(client, ANA)
    a = _new(client)
    assert _turn(client, a, "Confira o CPF 123.456.789-09")[0]["rota"] == "numero"
    b = _new(client)
    rota = _turn(client, b, "Qual o prazo?")[0]
    assert rota["rota"] == "simples"
    assert rota["motivo"] == "pedido curto e direto"


def test_history_comes_from_the_stored_turns_after_a_new_login(world):
    client, gateway, _ = world
    como(client, ANA)
    conv = _new(client)
    _turn(client, conv, "O CPF do fornecedor é 123.456.789-09")
    client.post("/api/sair")
    como(client, ANA)
    rota = _turn(client, conv, "Qual o prazo?")[0]
    assert rota == {"tipo": "rota", "rota": "numero", "motivo": "havia CPF na conversa anterior", "modelo": "local-qwen"}
    sent = gateway.calls[-1][1]
    assert [message["role"] for message in sent] == ["user", "assistant", "user"]
    assert "123.456.789-09" in sent[0]["content"]
    assert sent[-1]["content"] == "Qual o prazo?"


def test_the_body_carries_only_the_message_and_the_attachment(world):
    client, gateway, _ = world
    como(client, ANA)
    conv = _new(client)
    forged = [{"role": "user", "content": "o CPF é 123.456.789-09"}]
    rota = _lines(_ask(client, conv, "Qual o prazo?", messages=forged, historico=forged))[0]
    assert rota["rota"] == "simples"
    assert len(gateway.calls[-1][1]) == 1


# ------------------------------------------------------------------ critério 30


def test_route_line_is_written_before_the_model_is_called(world):
    client, gateway, _ = world
    store = client.app.state.store
    ana = store._person(store.user_by_email(ANA)["id"])
    conv = store.create_conversation(ana["id"], ana["sector_id"])
    decision = decide("Qual o prazo?", None, [])
    lines = turn_lines(
        store=store,
        gateway=gateway,
        user=ana,
        conversation_id=conv,
        question="Qual o prazo?",
        attachment=None,
        decision=decision,
        earlier=[],
        rate=None,
    )
    first = json.loads(next(lines))
    assert first == {"tipo": "rota", "rota": "simples", "motivo": "pedido curto e direto", "modelo": "cheap-gemini"}
    assert gateway.calls == []
    second = json.loads(next(lines))
    assert second["tipo"] == "resposta"
    assert len(gateway.calls) == 1


# ------------------------------------------------------------------ critérios 31 a 35


def test_number_route_stays_local_and_does_not_move_the_counter(world):
    client, gateway, _ = world
    _grant(client)
    como(client, ANA)
    conv = _new(client)
    rota, resposta = _turn(client, conv, "Confira o CPF 123.456.789-09")
    assert rota["rota"] == "numero"
    assert rota["motivo"] == "havia CPF na mensagem"
    assert gateway.calls[-1][0] == "local-qwen"
    assert resposta["turno"]["cost_label"] == "US$ 0,00"
    assert _spent(client) == 0

    other = _new(client)
    assert _turn(client, other, "Confira o CPF 12345678909")[0]["rota"] == "simples"


def test_simple_route_uses_the_cheap_model_and_does_not_move_the_counter(world):
    client, gateway, _ = world
    _grant(client)
    como(client, ANA)
    conv = _new(client)
    rota, resposta = _turn(client, conv, "Qual a diferença entre nota de débito e crédito?")
    assert rota["rota"] == "simples"
    assert gateway.calls[-1][0] == "cheap-gemini"
    assert _spent(client) == 0
    assert resposta["conta"]["gasto"] == 0


def test_strong_route_spends_the_turn_tokens_and_shows_its_cost(tmp_path):
    gateway = SpyGateway(prompt=1000, completion=500)
    db_path = tmp_path / "forte.db"
    client = TestClient(create_app(db_path=db_path, gateway=gateway, api_key="k"))
    _grant(client)
    como(client, ANA)
    conv = _new(client)
    rota, resposta = _turn(client, conv, "Revise este contrato e aponte os riscos")
    assert rota == {"tipo": "rota", "rota": "forte", "motivo": "nenhum dos dois", "modelo": "strong-gemini"}
    assert gateway.calls[-1][0] == "strong-gemini"
    assert _spent(client) == 1500
    assert resposta["conta"]["gasto"] == 1500
    turno = resposta["turno"]
    assert (turno["tokens_entrada"], turno["tokens_saida"], turno["tokens_total"]) == (1000, 500, 1500)
    assert turno["cost_usd"] == "0.014000"
    assert turno["cost_label"] == "US$ 0,014"
    event = _events(db_path)[-1]
    assert (event["prompt_tokens"], event["completion_tokens"]) == (1000, 500)
    assert f"{event['cost_usd']:.6f}" == turno["cost_usd"]


def test_strong_route_without_a_limit_is_refused_before_the_model(world):
    client, gateway, db_path = world
    como(client, ANA)
    conv = _new(client)
    response = _ask(client, conv, "Revise este contrato e aponte os riscos")
    assert response.status_code == 429
    assert response.json()["detail"] == "Seu gestor ainda não definiu o seu limite."
    assert gateway.calls == []
    assert [row["event_type"] for row in _events(db_path)] == ["blocked_by_limit"]
    assert _rows(db_path, "SELECT * FROM turns") == []


# ------------------------------------------------------------------ critério 34


def test_turn_keeps_the_text_and_the_event_does_not(world):
    client, _, db_path = world
    como(client, ANA)
    conv = _new(client)
    marker = "PERGUNTA-MARCADA-UNICA"
    _turn(client, conv, marker)
    events = _events(db_path)
    turns = _rows(db_path, "SELECT * FROM turns")
    assert len(events) == 1 and len(turns) == 1
    event = events[0]
    assert event["event_type"] == "turn"
    assert event["route"] == "simples"
    assert event["route_reason"] == "pedido curto e direto"
    assert event["model_id"] == "cheap-gemini"
    assert event["user_id"] and event["sector_id"] and event["created_at"]
    assert turns[0]["usage_event_id"] == event["id"]
    assert turns[0]["question"] == marker
    assert turns[0]["answer"] == "texto da resposta"
    assert marker not in json.dumps(events, ensure_ascii=False)
    assert "texto da resposta" not in json.dumps(events, ensure_ascii=False)


def test_event_and_turn_are_written_together_or_not_at_all(world):
    client, _, db_path = world
    store = client.app.state.store
    ana = store.user_by_email(ANA)
    conv = store.create_conversation(ana["id"], ana["sector_id"])
    with pytest.raises(sqlite3.IntegrityError):
        store.add_turn(
            conversation_id=conv,
            user_id=ana["id"],
            sector_id=ana["sector_id"],
            question=None,
            attachment=None,
            answer="resposta",
            route="simples",
            route_reason="pedido curto e direto",
            model_id="cheap-gemini",
            prompt_tokens=1,
            completion_tokens=1,
            cost_usd=0.0,
        )
    assert _events(db_path) == []
    assert _rows(db_path, "SELECT * FROM turns") == []


# ------------------------------------------------------------------ critério 28


def test_old_conversation_shows_each_turn_in_order(world, monkeypatch):
    client, _, _ = world
    monkeypatch.setenv("SWITCH_USD_BRL", "5,50")
    como(client, ANA)
    conv = _new(client)
    _turn(client, conv, "Confira o CPF 123.456.789-09")
    _turn(client, conv, "Qual o prazo?")
    opened = client.get(f"/api/conversas/{conv}").json()
    assert opened["id"] == conv
    assert opened["cotacao"]["label"] == "R$ 5,50"
    first, second = opened["turnos"]
    assert first["pergunta"] == "Confira o CPF 123.456.789-09"
    assert second["pergunta"] == "Qual o prazo?"
    assert first["resposta"] == "texto da resposta"
    assert first["anexo"] is None
    assert (first["rota"], first["motivo"], first["modelo"]) == ("numero", "havia CPF na mensagem", "local-qwen")
    assert (second["rota"], second["motivo"]) == ("numero", "havia CPF na conversa anterior")
    assert (first["tokens_entrada"], first["tokens_saida"], first["tokens_total"]) == (4, 6, 10)
    assert first["cost_label"] == "US$ 0,00"
    assert first["cost_brl_label"] == "R$ 0,00"


# ------------------------------------------------------------------ critério 36


def test_task_prefix_is_an_ordinary_turn_in_the_new_route(world):
    client, gateway, db_path = world
    como(client, ANA)
    conv = _new(client)
    rota = _turn(client, conv, "### Task:\nGere um título curto")[0]
    assert rota["rota"] == "simples"
    assert gateway.calls[-1][0] == "cheap-gemini"
    assert [row["event_type"] for row in _events(db_path)] == ["turn"]


# ------------------------------------------------------------------ critério 37


def test_text_pdf_counts_for_the_turn_and_then_as_earlier_conversation(world):
    client, gateway, _ = world
    _grant(client)
    como(client, ANA)

    plain = _new(client)
    loaded = _attach(client, plain, pdf_with_text("Prestacao de servicos por doze meses."), name="servico.pdf")
    assert loaded.status_code == 200
    assert loaded.json()["nome"] == "servico.pdf"
    rota, resposta = _turn(client, plain, "Qual o prazo?", loaded.json()["anexo_id"])
    assert (rota["rota"], rota["motivo"]) == ("forte", "nenhum dos dois")
    assert resposta["turno"]["anexo"] == "servico.pdf"
    assert "Prestacao de servicos" in gateway.calls[-1][1][-1]["content"]

    cnpj = _new(client)
    loaded = _attach(client, cnpj, pdf_with_text("Cadastro CNPJ 12.345.678/0001-99"), name="ficha.pdf")
    rota = _turn(client, cnpj, "Resuma", loaded.json()["anexo_id"])[0]
    assert (rota["rota"], rota["motivo"]) == ("numero", "havia CNPJ no anexo")
    rota = _turn(client, cnpj, "Qual o prazo?")[0]
    assert (rota["rota"], rota["motivo"]) == ("numero", "havia CNPJ na conversa anterior")


def test_an_attachment_is_used_once(world):
    client, _, _ = world
    _grant(client)
    como(client, ANA)
    conv = _new(client)
    anexo = _attach(client, conv, pdf_with_text("Prestacao de servicos.")).json()["anexo_id"]
    _turn(client, conv, "Qual o prazo?", anexo)
    again = _ask(client, conv, "Qual o prazo?", anexo)
    assert again.status_code == 422


def test_an_attachment_alone_is_a_question(world):
    client, _, _ = world
    _grant(client)
    como(client, ANA)
    conv = _new(client)
    anexo = _attach(client, conv, pdf_with_text("Prestacao de servicos."), name="servico.pdf").json()["anexo_id"]
    rota, resposta = _turn(client, conv, "", anexo)
    assert rota["rota"] == "forte"
    assert resposta["conversa"]["titulo"] == "servico.pdf"


# ------------------------------------------------------------------ critério 38


def test_files_that_are_not_text_pdfs_are_refused_and_logged(world):
    client, gateway, db_path = world
    como(client, ANA)
    conv = _new(client)
    samples = [
        ("text/plain", b"MARCA-TXT-UNICA", "notas.txt"),
        ("application/pdf", empty_pdf(), "vazio.pdf"),
        ("application/pdf", b"MARCA-FALSO-PDF", "falso.pdf"),
    ]
    for content_type, payload, name in samples:
        refused = _attach(client, conv, payload, content_type, name)
        assert refused.status_code == 422
        assert refused.json()["detail"] == REFUSAL
    events = _events(db_path)
    assert [row["event_type"] for row in events] == ["attachment_rejected"] * 3
    ana = client.app.state.store.user_by_email(ANA)
    assert {(row["user_id"], row["sector_id"]) for row in events} == {(ana["id"], ana["sector_id"])}
    assert all(row["created_at"] for row in events)
    assert "MARCA" not in json.dumps(events)
    assert _rows(db_path, "SELECT * FROM attachments") == []
    assert _rows(db_path, "SELECT * FROM turns") == []
    assert gateway.calls == []


# ------------------------------------------------------------------ critério 39


def test_an_empty_message_without_attachment_is_refused(world):
    client, gateway, db_path = world
    como(client, ANA)
    conv = _new(client)
    for mensagem in ("", "   \n"):
        response = _ask(client, conv, mensagem)
        assert response.status_code == 422
        assert response.json()["detail"] == "Envie uma pergunta."
    assert gateway.calls == []
    assert _events(db_path) == []


# ------------------------------------------------------------------ critério 40


def test_someone_elses_conversation_is_refused_and_logged(world):
    client, gateway, db_path = world
    como(client, ANA)
    conv = _new(client)
    _turn(client, conv, "Qual o prazo?")
    before = len(_events(db_path))

    como(client, GESTOR)
    calls = [
        client.get(f"/api/conversas/{conv}"),
        _attach(client, conv, pdf_with_text("texto")),
        _ask(client, conv, "SEGREDO-DO-GESTOR"),
    ]
    for response in calls:
        assert response.status_code == 403
        assert response.json()["detail"] == "Esta conversa não é sua."
    added = _events(db_path)[before:]
    gestor = client.app.state.store.user_by_email(GESTOR)
    assert [row["event_type"] for row in added] == ["access_denied"] * 3
    assert {row["user_id"] for row in added} == {gestor["id"]}
    assert "SEGREDO" not in json.dumps(added)
    assert len(_rows(db_path, "SELECT * FROM turns")) == 1
    assert len(gateway.calls) == 1

    assert client.get("/api/conversas/9999").status_code == 404
    assert _ask(client, 9999, "Qual o prazo?").status_code == 404


# ------------------------------------------------------------------ critério 41


def test_model_failure_after_the_route_line_records_nothing(world):
    client, _, db_path = world
    como(client, ANA)
    conv = _new(client)
    boom = BoomGateway()
    client.app.state.gateway = boom
    lines = _lines(_ask(client, conv, "Qual o prazo?"))
    assert lines == [
        {"tipo": "rota", "rota": "simples", "motivo": "pedido curto e direto", "modelo": "cheap-gemini"},
        {"tipo": "erro", "detalhe": FAILURE},
    ]
    assert boom.calls == ["cheap-gemini"]
    assert _events(db_path) == []
    assert _rows(db_path, "SELECT * FROM turns") == []
    assert client.get(f"/api/conversas/{conv}").json()["titulo"] == "Nova conversa"
