"""S10 da versão da banca: a equipe do gestor com busca e o número de conversas (critérios 58, 59 e 62)."""

import pytest
from fastapi.testclient import TestClient

from switch.api import create_app
from switch.equipe import contem, conversas_label, present_team
from tests.sessao import como

ANA = "ana@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
LUCIA = "gestor.rh@empresa.ficticia"


class SpyGateway:
    def complete(self, model_id, messages):
        return "resposta", 4, 6


@pytest.fixture
def client(tmp_path):
    return TestClient(create_app(db_path=tmp_path / "switch.db", gateway=SpyGateway(), api_key="k"))


def _team(client, email, **params):
    como(client, email)
    response = client.get("/api/equipe", params=params)
    assert response.status_code == 200, response.text
    return response.json()


def _turn(client, email):
    como(client, email)
    conversation_id = client.post("/api/conversas").json()["id"]
    client.post(f"/api/conversas/{conversation_id}/turnos", json={"mensagem": "Qual o prazo?"})


@pytest.mark.parametrize(
    ("total", "label"),
    [(0, "nenhuma conversa"), (1, "1 conversa"), (2, "2 conversas"), (1234, "1.234 conversas")],
)
def test_conversation_label_counts_each_persons_conversations(total, label):
    assert conversas_label(total) == label


def test_each_person_comes_with_the_label_of_their_own_conversations(client):
    _turn(client, ANA)
    _turn(client, ANA)
    pessoas = {p["email"]: p for p in _team(client, HELENA)["pessoas"]}
    assert pessoas[ANA]["conversas_label"] == "2 conversas" and len(pessoas[ANA]["conversas"]) == 2
    assert pessoas[BRUNO]["conversas_label"] == "nenhuma conversa"


@pytest.mark.parametrize(
    ("busca", "esperado"),
    [
        ("ana", [ANA]),
        ("ANA", [ANA]),
        ("  dias ", [BRUNO]),
        ("bruno@", [BRUNO]),
        ("empresa.ficticia", [ANA, BRUNO]),
        ("", [ANA, BRUNO]),
        ("zzz", []),
    ],
)
def test_search_keeps_who_has_the_text_in_name_or_email_ignoring_case(client, busca, esperado):
    payload = _team(client, HELENA, pessoa=busca)
    assert [p["email"] for p in payload["pessoas"]] == esperado


def test_without_search_everyone_comes(client):
    assert [p["email"] for p in _team(client, HELENA)["pessoas"]] == [ANA, BRUNO]


def test_search_does_not_change_vazio_which_is_about_the_whole_team(client):
    _turn(client, ANA)
    assert _team(client, HELENA, pessoa="bruno")["vazio"] is False
    assert _team(client, HELENA, pessoa="zzz") == {"pessoas": [], "vazio": False}


def test_search_stays_inside_the_managers_sector(client):
    assert _team(client, HELENA, pessoa="carla")["pessoas"] == []


def test_a_sector_without_collaborators_stays_empty_with_or_without_search(client):
    assert _team(client, LUCIA) == {"pessoas": [], "vazio": True}
    assert _team(client, LUCIA, pessoa="ana") == {"pessoas": [], "vazio": True}


def test_contem_is_the_rule_and_present_team_applies_it():
    pessoa = {"nome": "Ana Lima", "email": "ana@empresa.ficticia"}
    assert contem(pessoa, None) and contem(pessoa, "LIMA") and not contem(pessoa, "bruno")
    people = [{"id": 1, "email": "ana@empresa.ficticia", "name": "Ana Lima", "deactivated_at": None}]
    assert present_team(people, [], "lima")["pessoas"][0]["email"] == "ana@empresa.ficticia"
    assert present_team(people, [], "x")["pessoas"] == []
