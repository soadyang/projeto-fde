"""S1 da leitura pelo gestor: GET /api/equipe e GET /api/equipe/conversas/{id} (critérios 1 a 11)."""

import json
import sqlite3

import pytest
from fastapi.testclient import TestClient

from switch.api import create_app
from switch.avatar import avatar
from tests.pdf_bytes import pdf_with_text
from tests.sessao import como

ANA = "ana@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"
CARLA = "carla@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
IGOR = "gestor.juridico@empresa.ficticia"
LUCIA = "gestor.rh@empresa.ficticia"
ADMIN = "admin@empresa.ficticia"

NOT_TEAM = "Esta conversa não é da sua equipe."
ONLY_MANAGER = "Só o gestor lê as conversas da equipe."
ADMIN_NO_READ = "O administrador não lê conversas."
NOT_FOUND = "Esta conversa não existe."
NO_SESSION = "Entre com seu e-mail e senha."


class SpyGateway:
    def __init__(self):
        self.calls = []

    def complete(self, model_id, messages):
        self.calls.append(model_id)
        return "RESPOSTA-SECRETA", 4, 6


@pytest.fixture
def world(tmp_path):
    gateway = SpyGateway()
    db_path = tmp_path / "switch.db"
    client = TestClient(create_app(db_path=db_path, gateway=gateway, api_key="k"))
    return client, gateway, db_path


def _rows(path, sql, params=()):
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    rows = [dict(row) for row in con.execute(sql, params)]
    con.close()
    return rows


def _exec(path, sql, params=()):
    con = sqlite3.connect(path)
    cur = con.execute(sql, params)
    con.commit()
    con.close()
    return cur.lastrowid


def _events(path):
    return _rows(path, "SELECT * FROM usage_events ORDER BY id")


def _sector_id(path, slug):
    return _rows(path, "SELECT id FROM sectors WHERE slug = ?", (slug,))[0]["id"]


def _new(client, email):
    como(client, email)
    response = client.post("/api/conversas")
    assert response.status_code == 201, response.text
    return response.json()["id"]


def _turn(client, email, conversation_id, mensagem="Qual o prazo?"):
    como(client, email)
    response = client.post(f"/api/conversas/{conversation_id}/turnos", json={"mensagem": mensagem})
    assert response.status_code == 200, response.text
    assert '"tipo": "resposta"' in response.text, response.text


def _conversation_with_turn(client, email, mensagem="Qual o prazo?"):
    conv = _new(client, email)
    _turn(client, email, conv, mensagem)
    return conv


def _team(client, email):
    como(client, email)
    response = client.get("/api/equipe")
    assert response.status_code == 200, response.text
    return response.json()


def _ids(payload, nome):
    pessoa = next(p for p in payload["pessoas"] if p["nome"] == nome)
    return [c["id"] for c in pessoa["conversas"]]


def _move_to_juridico(db_path, conversation_id):
    """O caso forte da A1: a conversa da Ana gravada no Jurídico, direto no banco."""
    _exec(
        db_path,
        "UPDATE conversations SET sector_id = ? WHERE id = ?",
        (_sector_id(db_path, "juridico"), conversation_id),
    )


# ------------------------------------------------------------------ critério 1


def test_manager_sees_each_collaborator_of_the_sector_by_name(world):
    client, _, _ = world
    payload = _team(client, HELENA)
    assert [p["nome"] for p in payload["pessoas"]] == ["Ana Lima", "Bruno Dias"]
    assert [p["email"] for p in payload["pessoas"]] == [ANA, BRUNO]
    assert [p["nome"] for p in _team(client, IGOR)["pessoas"]] == ["Carla Nunes", "Diego Paz"]


def test_a_name_tie_is_broken_by_email(world):
    client, _, db_path = world
    _exec(
        db_path,
        "INSERT INTO users (email, name, role, sector_id) VALUES (?, ?, 'colaborador', ?)",
        ("aa@empresa.ficticia", "Ana Lima", _sector_id(db_path, "financeiro")),
    )
    payload = _team(client, HELENA)
    assert [(p["nome"], p["email"]) for p in payload["pessoas"]] == [
        ("Ana Lima", "aa@empresa.ficticia"),
        ("Ana Lima", ANA),
        ("Bruno Dias", BRUNO),
    ]


def test_only_collaborators_conversations_with_a_turn_recorded_in_the_sector_appear(world):
    # R3c, critério 16: a conversa conta pelo setor em que nasceu e pelo perfil de quem a escreveu.
    client, _, db_path = world
    with_turn = _conversation_with_turn(client, ANA)
    without_turn = _new(client, ANA)
    helena_own = _conversation_with_turn(client, HELENA)
    carla = _conversation_with_turn(client, CARLA)
    written_as_manager = _conversation_with_turn(client, ANA, "Escrita como gestora")
    _exec(db_path, "UPDATE conversations SET author_role = 'gestor' WHERE id = ?", (written_as_manager,))

    payload = _team(client, HELENA)
    assert _ids(payload, "Ana Lima") == [with_turn]
    every = [c["id"] for p in payload["pessoas"] for c in p["conversas"]]
    assert without_turn not in every
    assert helena_own not in every
    assert carla not in every
    assert written_as_manager not in every
    assert "Helena Prado" not in [p["nome"] for p in payload["pessoas"]]
    assert payload["pessoas"][0]["conversas"][0].keys() == {"id", "titulo", "atualizada_em"}


def test_a_conversation_recorded_in_another_sector_appears_for_the_manager_of_that_sector(world):
    # R3c, critério 16: a conversa fica no setor em que nasceu, e não no setor de hoje da dona.
    client, _, db_path = world
    kept = _conversation_with_turn(client, ANA)
    moved = _conversation_with_turn(client, ANA, "Outra pergunta")
    _move_to_juridico(db_path, moved)

    assert _ids(_team(client, HELENA), "Ana Lima") == [kept]
    assert _ids(_team(client, IGOR), "Ana Lima") == [moved]


def test_conversations_come_by_updated_at_then_id_descending(world):
    client, _, db_path = world
    first = _conversation_with_turn(client, ANA, "Primeira")
    second = _conversation_with_turn(client, ANA, "Segunda")
    third = _conversation_with_turn(client, ANA, "Terceira")
    # Relógio parado: as três têm o mesmo updated_at, e o empate sai pelo id decrescente.
    assert _ids(_team(client, HELENA), "Ana Lima") == [third, second, first]

    _exec(db_path, "UPDATE conversations SET updated_at = '2026-11-30T13:00:00-03:00' WHERE id = ?", (first,))
    _exec(db_path, "UPDATE conversations SET updated_at = '2026-11-30T11:00:00-03:00' WHERE id = ?", (third,))
    assert _ids(_team(client, HELENA), "Ana Lima") == [first, second, third]


# ------------------------------------------------------------------ critério 2


def test_a_collaborator_without_conversation_comes_with_an_empty_list(world):
    client, _, _ = world
    _conversation_with_turn(client, ANA)
    payload = _team(client, HELENA)
    bruno = next(p for p in payload["pessoas"] if p["nome"] == "Bruno Dias")
    # `conversas_label` entra com o critério 58 do plano `versao-banca`.
    # `situacao` entra com o critério 17 da R3c.
    assert bruno == {"email": BRUNO, "nome": "Bruno Dias", "cargo": None, "avatar": avatar(BRUNO, None), "desativada": False, "situacao": None, "conversas": [], "conversas_label": "nenhuma conversa"}


# ------------------------------------------------------------------ critério 3


def test_a_sector_without_collaborators_is_empty(world):
    client, _, _ = world
    assert _team(client, LUCIA) == {"pessoas": [], "vazio": True}


def test_vazio_follows_whether_anyone_has_a_conversation(world):
    client, _, _ = world
    payload = _team(client, HELENA)
    assert len(payload["pessoas"]) == 2
    assert payload["vazio"] is True

    conv = _new(client, ANA)
    assert _team(client, HELENA)["vazio"] is True

    _turn(client, ANA, conv)
    assert _team(client, HELENA)["vazio"] is False


def test_vazio_follows_the_sector_where_the_conversation_was_recorded(world):
    # R3c, critérios 16 e 17: para o gestor do setor gravado, a equipe deixa de estar vazia.
    client, _, db_path = world
    moved = _conversation_with_turn(client, ANA)
    _move_to_juridico(db_path, moved)
    assert _team(client, HELENA)["vazio"] is True
    assert _team(client, IGOR)["vazio"] is False


# ------------------------------------------------------------------ critério 4


def test_manager_reads_a_collaborators_conversation_turn_by_turn(world, monkeypatch):
    monkeypatch.setenv("SWITCH_USD_BRL", "5,50")
    client, _, _ = world
    # O anexo leva à rota forte, que precisa de teto e limite.
    assert como(client, ADMIN).put("/api/setores/financeiro/teto", json={"monthly_cap_tokens": 100000}).status_code == 200
    assert como(client, HELENA).put(f"/api/pessoas/{ANA}/limite", json={"monthly_limit_tokens": 100000}).status_code == 200
    conv = _new(client, ANA)
    como(client, ANA)
    attached = client.put(
        f"/api/conversas/{conv}/anexo",
        headers={"Content-Type": "application/pdf", "X-Filename": "contrato.pdf"},
        content=pdf_with_text("TEXTO-DO-ANEXO"),
    )
    assert attached.status_code == 200, attached.text
    first = client.post(f"/api/conversas/{conv}/turnos", json={"mensagem": "Primeira", "anexo_id": attached.json()["anexo_id"]})
    assert first.status_code == 200, first.text
    _turn(client, ANA, conv, "Segunda")

    como(client, HELENA)
    response = client.get(f"/api/equipe/conversas/{conv}")
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["id"] == conv
    assert data["pessoa"] == {"email": ANA, "nome": "Ana Lima"}
    assert data["titulo"] == "Primeira"
    assert data["atualizada_em"]
    assert [t["pergunta"] for t in data["turnos"]] == ["Primeira", "Segunda"]
    turno = data["turnos"][0]
    assert turno["anexo"] == "contrato.pdf"
    assert turno["resposta"] == "RESPOSTA-SECRETA"
    for field in ("rota", "motivo", "modelo", "tokens_entrada", "tokens_saida", "tokens_total", "cost_usd", "cost_label", "cost_brl", "cost_brl_label"):
        assert field in turno, field
    assert (turno["tokens_entrada"], turno["tokens_saida"], turno["tokens_total"]) == (4, 6, 10)
    assert data["cotacao"]["label"] == "R$ 5,50"
    assert "TEXTO-DO-ANEXO" not in response.text

    # Os turnos são os mesmos que a dona vê.
    como(client, ANA)
    assert client.get(f"/api/conversas/{conv}").json()["turnos"] == data["turnos"]


def test_a_conversation_without_turn_opens_by_id_with_no_turns(world):
    client, _, _ = world
    conv = _new(client, ANA)
    como(client, HELENA)
    response = client.get(f"/api/equipe/conversas/{conv}")
    assert response.status_code == 200, response.text
    assert response.json()["turnos"] == []


def test_without_rate_the_turn_is_only_in_dollars(world, monkeypatch):
    monkeypatch.delenv("SWITCH_USD_BRL", raising=False)
    client, _, _ = world
    conv = _conversation_with_turn(client, ANA)
    como(client, HELENA)
    data = client.get(f"/api/equipe/conversas/{conv}").json()
    assert data["cotacao"] is None
    assert "cost_brl" not in data["turnos"][0]


# ------------------------------------------------------------------ critério 5


def _denied_since(db_path, before):
    return _events(db_path)[before:]


def _assert_not_team(client, db_path, email, conv):
    before = len(_events(db_path))
    como(client, email)
    response = client.get(f"/api/equipe/conversas/{conv}")
    assert response.status_code == 403, response.text
    assert response.json()["detail"] == NOT_TEAM
    assert "Pergunta-" not in response.text
    added = _denied_since(db_path, before)
    who = client.app.state.store.user_by_email(email)
    assert [(e["event_type"], e["user_id"], e["sector_id"]) for e in added] == [("access_denied", who["id"], who["sector_id"])]
    assert "Pergunta-" not in json.dumps(added)
    assert "RESPOSTA-SECRETA" not in json.dumps(added)


def test_a_manager_of_another_sector_is_refused_and_logged(world):
    client, _, db_path = world
    conv = _conversation_with_turn(client, ANA, "Pergunta-da-Ana")
    turns_before = len(_rows(db_path, "SELECT * FROM turns"))
    _assert_not_team(client, db_path, IGOR, conv)
    assert len(_rows(db_path, "SELECT * FROM turns")) == turns_before


def test_a_manager_cannot_read_their_own_or_another_managers_conversation_here(world):
    client, _, db_path = world
    helena = _conversation_with_turn(client, HELENA, "Pergunta-da-Helena")
    igor = _conversation_with_turn(client, IGOR, "Pergunta-do-Igor")
    _assert_not_team(client, db_path, HELENA, helena)
    _assert_not_team(client, db_path, HELENA, igor)


def test_a_conversation_recorded_in_another_sector_is_read_by_its_manager_and_refused_to_the_other(world):
    # R3c, critério 16: Igor, gestor do setor gravado, lê; Helena recebe 403 com "entrada recusada".
    client, _, db_path = world
    conv = _conversation_with_turn(client, ANA, "Pergunta-movida")
    _move_to_juridico(db_path, conv)
    _assert_not_team(client, db_path, HELENA, conv)
    response = como(client, IGOR).get(f"/api/equipe/conversas/{conv}")
    assert response.status_code == 200, response.text
    assert [t["pergunta"] for t in response.json()["turnos"]] == ["Pergunta-movida"]


# ------------------------------------------------------------------ critério 6


def test_a_missing_id_is_404_for_the_manager_without_event(world):
    client, _, db_path = world
    como(client, HELENA)
    response = client.get("/api/equipe/conversas/9999")
    assert response.status_code == 404
    assert response.json()["detail"] == NOT_FOUND
    assert _events(db_path) == []


# ------------------------------------------------------------------ critérios 7 e 8


@pytest.mark.parametrize(("email", "detail"), [(ANA, ONLY_MANAGER), (ADMIN, ADMIN_NO_READ)])
def test_collaborator_and_admin_are_refused_on_both_routes_whether_the_id_exists_or_not(world, email, detail):
    client, _, db_path = world
    bruno = _conversation_with_turn(client, BRUNO, "Pergunta-do-Bruno")
    before = len(_events(db_path))
    como(client, email)
    calls = [
        client.get("/api/equipe"),
        client.get(f"/api/equipe/conversas/{bruno}"),
        client.get("/api/equipe/conversas/9999"),
    ]
    for response in calls:
        assert response.status_code == 403, response.text
        assert response.json()["detail"] == detail
        assert "Pergunta-do-Bruno" not in response.text
    added = _denied_since(db_path, before)
    who = client.app.state.store.user_by_email(email)
    assert [(e["event_type"], e["user_id"]) for e in added] == [("access_denied", who["id"])] * 3
    assert "Pergunta-do-Bruno" not in json.dumps(added)


# ------------------------------------------------------------------ critério 9


def test_both_routes_need_a_session_and_record_nothing(world):
    client, _, db_path = world
    conv = _conversation_with_turn(client, ANA)
    before = _events(db_path)
    client.cookies.clear()
    for path in ("/api/equipe", f"/api/equipe/conversas/{conv}", "/api/equipe/conversas/9999"):
        response = client.get(path)
        assert response.status_code == 401
        assert response.json()["detail"] == NO_SESSION
    assert _events(db_path) == before


# ------------------------------------------------------------------ critério 10


def test_the_chat_routes_still_refuse_the_manager_on_a_team_conversation(world):
    client, gateway, db_path = world
    conv = _conversation_with_turn(client, ANA)
    calls_before = len(gateway.calls)
    turns_before = len(_rows(db_path, "SELECT * FROM turns"))

    como(client, HELENA)
    calls = [
        client.get(f"/api/conversas/{conv}"),
        client.put(
            f"/api/conversas/{conv}/anexo",
            headers={"Content-Type": "application/pdf", "X-Filename": "a.pdf"},
            content=pdf_with_text("texto"),
        ),
        client.post(f"/api/conversas/{conv}/turnos", json={"mensagem": "Posso perguntar?"}),
    ]
    for response in calls:
        assert response.status_code == 403
        assert response.json()["detail"] == "Esta conversa não é sua."
    assert len(gateway.calls) == calls_before
    assert len(_rows(db_path, "SELECT * FROM turns")) == turns_before


# ------------------------------------------------------------------ critério 11


def test_reading_writes_nothing(world):
    client, _, db_path = world
    conv = _conversation_with_turn(client, ANA)
    _conversation_with_turn(client, BRUNO)

    def state():
        como(client, HELENA)
        return (
            _rows(db_path, "SELECT * FROM usage_events ORDER BY id"),
            _rows(db_path, "SELECT * FROM turns ORDER BY id"),
            _rows(db_path, "SELECT id, updated_at FROM conversations ORDER BY id"),
            client.get("/api/uso").json(),
            client.get("/api/registros").json(),
        )

    before = state()
    como(client, HELENA)
    assert client.get("/api/equipe").status_code == 200
    assert client.get(f"/api/equipe/conversas/{conv}").status_code == 200
    assert client.get("/api/equipe").status_code == 200
    assert state() == before

    # A conversa lida não muda de lugar na lista da dona (A4).
    como(client, ANA)
    assert client.get("/api/conversas").json()["conversas"][0]["id"] == conv


# ---------------------------------------------------------------- S2: o aviso no chat (critério 23)

# O texto acompanha a regra da R3c (critério 49; decisão do autor de 10/12/2026 no plano `versao-banca-r3c`).
NOTICE = "O gestor do setor pode ler as conversas que você escreve como colaborador."


def test_the_collaborator_list_carries_the_notice_even_without_conversations(world):
    client, _, _ = world
    como(client, ANA)
    body = client.get("/api/conversas").json()
    assert body["conversas"] == []
    assert body["aviso"] == NOTICE


def test_the_collaborator_keeps_the_notice_with_conversations(world):
    client, _, _ = world
    conversation = _new(client, ANA)
    _turn(client, ANA, conversation)
    como(client, ANA)
    body = client.get("/api/conversas").json()
    assert [item["id"] for item in body["conversas"]] == [conversation]
    assert body["aviso"] == NOTICE


def test_the_manager_list_has_no_notice(world):
    client, _, _ = world
    conversation = _new(client, HELENA)
    _turn(client, HELENA, conversation)
    for manager in (HELENA, LUCIA):
        como(client, manager)
        response = client.get("/api/conversas")
        assert response.status_code == 200
        assert "aviso" in response.json()
        assert response.json()["aviso"] is None


# ------------------------------------------------------------------ cadastro-pessoas, critério 33 (P4)


def _desativar(client, email):
    response = como(client, ADMIN).post(f"/api/pessoas/{email}/desativar")
    assert response.status_code == 200, response.text


def test_every_person_of_the_team_says_whether_she_is_deactivated(world):
    client, _, _ = world
    _conversation_with_turn(client, ANA)
    _conversation_with_turn(client, BRUNO)
    _desativar(client, ANA)
    payload = _team(client, HELENA)
    assert {p["nome"]: p["desativada"] for p in payload["pessoas"]} == {"Ana Lima": True, "Bruno Dias": False}


def test_a_deactivated_collaborator_with_a_conversation_stays_listed_with_the_same_conversations(world):
    client, _, _ = world
    first = _conversation_with_turn(client, ANA, "Primeira pergunta")
    second = _conversation_with_turn(client, ANA, "Segunda pergunta")
    before = _team(client, HELENA)
    _desativar(client, ANA)
    after = _team(client, HELENA)
    assert [p["nome"] for p in after["pessoas"]] == ["Ana Lima", "Bruno Dias"]
    ana_before = next(p for p in before["pessoas"] if p["nome"] == "Ana Lima")
    ana_after = next(p for p in after["pessoas"] if p["nome"] == "Ana Lima")
    assert ana_after["conversas"] == ana_before["conversas"]
    assert [c["id"] for c in ana_after["conversas"]] == [second, first]
    assert after["vazio"] is False


def test_the_conversations_of_a_deactivated_collaborator_keep_opening(world):
    client, _, _ = world
    conv = _conversation_with_turn(client, ANA)
    before = como(client, HELENA).get(f"/api/equipe/conversas/{conv}").json()
    _desativar(client, ANA)
    response = como(client, HELENA).get(f"/api/equipe/conversas/{conv}")
    assert response.status_code == 200, response.text
    assert response.json() == before
    assert response.json()["pessoa"] == {"email": ANA, "nome": "Ana Lima"}


def test_a_deactivated_collaborator_without_a_conversation_is_left_out(world):
    client, _, _ = world
    _conversation_with_turn(client, ANA)
    _desativar(client, BRUNO)
    payload = _team(client, HELENA)
    assert [p["nome"] for p in payload["pessoas"]] == ["Ana Lima"]


def test_a_conversation_without_a_turn_does_not_keep_a_deactivated_collaborator_listed(world):
    client, _, _ = world
    _new(client, BRUNO)
    _desativar(client, BRUNO)
    payload = _team(client, HELENA)
    assert [p["nome"] for p in payload["pessoas"]] == ["Ana Lima"]
    assert payload["vazio"] is True


def test_a_collaborator_who_can_log_in_stays_listed_without_a_conversation(world):
    client, _, _ = world
    _desativar(client, ANA)
    payload = _team(client, HELENA)
    # `conversas_label` entra com o critério 58 do plano `versao-banca`.
    # `situacao` entra com o critério 17 da R3c.
    assert payload["pessoas"] == [{"email": BRUNO, "nome": "Bruno Dias", "cargo": None, "avatar": avatar(BRUNO, None), "desativada": False, "situacao": None, "conversas": [], "conversas_label": "nenhuma conversa"}]
