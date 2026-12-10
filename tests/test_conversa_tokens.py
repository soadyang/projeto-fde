"""S12 da versão da banca: os tokens da conversa e a prévia do histórico (critérios 68 e 69)."""

import json

import pytest
from fastapi.testclient import TestClient

from switch.api import create_app
from switch.conversa import PREVIA_MAX, esta_conversa, present_historico
from tests.sessao import como

ANA = "ana@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"


class _Gateway:
    def __init__(self):
        self.next = (4, 6)

    def complete(self, model_id, messages):
        return "resposta", *self.next


@pytest.fixture
def world(tmp_path):
    gateway = _Gateway()
    client = TestClient(create_app(db_path=tmp_path / "switch.db", gateway=gateway, api_key="k"))
    return client, gateway


def _gravar(client, email, turnos):
    """Grava uma conversa com turnos `(pergunta, entrada, saída)`, direto no store, como os outros testes."""
    store = client.app.state.store
    person = store.user_by_email(email)
    conv = store.create_conversation(person["id"], person["sector_id"])
    for question, prompt, completion in turnos:
        store.add_turn(
            conversation_id=conv,
            user_id=person["id"],
            sector_id=person["sector_id"],
            question=question,
            attachment=None,
            answer="resposta",
            route="forte",
            route_reason="nenhum dos dois",
            model_id="strong-gemini",
            prompt_tokens=prompt,
            completion_tokens=completion,
            cost_usd=0.0,
        )
    return conv


def _lista(client, email):
    response = como(client, email).get("/api/conversas")
    assert response.status_code == 200, response.text
    return response.json()["conversas"]


# ------------------------------------------------------------------ critério 68


def test_the_list_brings_the_total_of_the_turns_and_the_preview(world):
    client, _ = world
    longa = "x" * 300
    _gravar(client, ANA, [(longa, 60, 767), ("segunda pergunta", 100, 675)])
    conversa = _lista(client, ANA)[0]
    assert conversa["tokens_total"] == 1602
    assert conversa["tokens_total_label"] == "1.602 tokens"
    assert conversa["previa"] == "x" * 140 and len(conversa["previa"]) == PREVIA_MAX


def test_the_preview_is_the_first_question_whole_when_short(world):
    client, _ = world
    _gravar(client, ANA, [("Qual o prazo?", 1, 1), ("E a multa?", 1, 1)])
    assert _lista(client, ANA)[0]["previa"] == "Qual o prazo?"


def test_each_conversation_counts_only_its_own_turns(world):
    client, _ = world
    _gravar(client, ANA, [("a", 10, 5)])
    _gravar(client, ANA, [("b", 1000, 2000)])
    _gravar(client, BRUNO, [("c", 7, 7)])
    totais = sorted(conversa["tokens_total"] for conversa in _lista(client, ANA))
    assert totais == [15, 3000]


def test_present_historico_without_turn_data_is_zero_and_empty():
    row = {"id": 1, "title": "t", "updated_at": "2026-12-09T13:44:00+00:00", "tokens_total": None, "first_question": None}
    assert present_historico(row) == {"id": 1, "titulo": "t", "atualizada_em": "2026-12-09T13:44:00+00:00", "tokens_total": 0, "tokens_total_label": "0 tokens", "previa": ""}


# ------------------------------------------------------------------ critério 69


def test_esta_conversa_sums_input_and_output_of_the_turns():
    turns = [{"prompt_tokens": 60, "completion_tokens": 767}, {"prompt_tokens": 1100, "completion_tokens": 1649}]
    assert esta_conversa(turns) == "Esta conversa: entrada 1.160 · saída 2.416 tokens"
    assert esta_conversa([]) == "Esta conversa: entrada 0 · saída 0 tokens"


def test_opening_a_conversation_brings_the_sum(world):
    client, _ = world
    conv = _gravar(client, ANA, [("a", 60, 767), ("b", 1100, 1649)])
    body = como(client, ANA).get(f"/api/conversas/{conv}").json()
    assert body["esta_conversa"] == "Esta conversa: entrada 1.160 · saída 2.416 tokens"


def test_the_sum_goes_up_with_each_new_turn(world):
    client, gateway = world
    como(client, ANA)
    conv = client.post("/api/conversas").json()["id"]
    linhas = []
    for prompt, completion in ((4, 6), (10, 20)):
        gateway.next = (prompt, completion)
        response = client.post(f"/api/conversas/{conv}/turnos", json={"mensagem": "Qual o prazo?"})
        assert response.status_code == 200, response.text
        resposta = next(json.loads(line) for line in response.text.splitlines() if line.strip() and json.loads(line).get("tipo") == "resposta")
        linhas.append(resposta["esta_conversa"])
    assert linhas == ["Esta conversa: entrada 4 · saída 6 tokens", "Esta conversa: entrada 14 · saída 26 tokens"]


def test_the_answer_line_brings_the_history_item_with_the_new_total(world):
    """Critério 70: depois do turno, o item que sobe no histórico já traz o total e a prévia."""
    client, gateway = world
    como(client, ANA)
    conv = client.post("/api/conversas").json()["id"]
    gateway.next = (4, 6)
    response = client.post(f"/api/conversas/{conv}/turnos", json={"mensagem": "Qual o prazo?"})
    resposta = next(json.loads(line) for line in response.text.splitlines() if line.strip() and json.loads(line).get("tipo") == "resposta")
    assert resposta["conversa"]["tokens_total_label"] == "10 tokens"
    assert resposta["conversa"]["previa"] == "Qual o prazo?"
    assert resposta["conversa"] == next(item for item in _lista(client, ANA) if item["id"] == conv)
