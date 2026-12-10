"""R3c, S2: cada conversa fica no setor em que nasceu, escrita no perfil de quem a criou (critérios 14 a 20).

Dados sintéticos, banco temporário. O gateway devolve um texto fixo e conta as chamadas.
"""

import sqlite3

import pytest
from fastapi.testclient import TestClient

from switch.api import create_app
from switch.store import Store
from tests.pdf_bytes import pdf_with_text
from tests.sessao import como

ADMIN = "admin@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
IGOR = "gestor.juridico@empresa.ficticia"
LUCIA = "gestor.rh@empresa.ficticia"
ANA = "ana@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"
NOT_TEAM = "Esta conversa não é da sua equipe."
AVISO_SETOR = "Esta conversa é do setor Financeiro, em que você estava. Ela fica só para leitura."
AVISO_GESTOR = "Esta conversa é de quando você era gestor. Ela fica só para leitura."


class Gateway:
    def __init__(self):
        self.calls = 0

    def complete(self, model_id, messages):
        self.calls += 1
        return "resposta sintética", 4, 6


@pytest.fixture
def world(tmp_path):
    gateway = Gateway()
    db = tmp_path / "switch.db"
    client = TestClient(create_app(db_path=db, gateway=gateway, api_key="k"))
    return client, gateway, db


def _rows(db, sql, args=()):
    con = sqlite3.connect(db)
    con.row_factory = sqlite3.Row
    try:
        return [dict(row) for row in con.execute(sql, args)]
    finally:
        con.close()


def _conversa(client, email, pergunta="Qual o prazo?"):
    como(client, email)
    conv = client.post("/api/conversas").json()["id"]
    response = client.post(f"/api/conversas/{conv}/turnos", json={"mensagem": pergunta})
    assert response.status_code == 200 and '"tipo": "resposta"' in response.text, response.text
    return conv


def _mudar(client, email, **body):
    response = como(client, ADMIN).put(f"/api/pessoas/{email}", json=body)
    assert response.status_code == 200, response.text
    return response.json()


def _equipe(client, email):
    response = como(client, email).get("/api/equipe")
    assert response.status_code == 200, response.text
    return response.json()


def _ids(payload, email):
    return [c["id"] for p in payload["pessoas"] if p["email"] == email for c in p["conversas"]]


def _ler(client, gestor, conv):
    return como(client, gestor).get(f"/api/equipe/conversas/{conv}")


# ---------------------------------------------------------------- critério 14


def test_a_conversation_records_the_sector_and_role_of_its_author(world):
    client, _, db = world
    ana = _conversa(client, ANA)
    helena = _conversa(client, HELENA)
    rows = {r["id"]: r for r in _rows(db, "SELECT c.id, c.author_role, s.slug FROM conversations c JOIN sectors s ON s.id = c.sector_id")}
    assert (rows[ana]["slug"], rows[ana]["author_role"]) == ("financeiro", "colaborador")
    assert (rows[helena]["slug"], rows[helena]["author_role"]) == ("financeiro", "gestor")


# ---------------------------------------------------------------- critério 15

_OLD_SCHEMA = """
CREATE TABLE sectors (id INTEGER PRIMARY KEY, slug TEXT NOT NULL UNIQUE, name TEXT NOT NULL);
CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT NOT NULL UNIQUE, name TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('admin', 'gestor', 'colaborador')), sector_id INTEGER REFERENCES sectors(id));
CREATE TABLE usage_events (id INTEGER PRIMARY KEY, created_at TEXT NOT NULL, month_key TEXT NOT NULL,
    user_id INTEGER NOT NULL REFERENCES users(id), sector_id INTEGER REFERENCES sectors(id),
    event_type TEXT NOT NULL CHECK (event_type IN ('turn', 'access_denied', 'attachment_rejected', 'blocked_by_limit')),
    route TEXT CHECK (route IS NULL OR route IN ('numero', 'simples', 'forte')), route_reason TEXT, model_id TEXT,
    prompt_tokens INTEGER, completion_tokens INTEGER, total_tokens INTEGER, cost_usd REAL);
CREATE TABLE conversations (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
    sector_id INTEGER REFERENCES sectors(id), title TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
CREATE TABLE turns (id INTEGER PRIMARY KEY, conversation_id INTEGER NOT NULL REFERENCES conversations(id),
    created_at TEXT NOT NULL, question TEXT NOT NULL, attachment_name TEXT, attachment_text TEXT, answer TEXT NOT NULL,
    usage_event_id INTEGER NOT NULL UNIQUE REFERENCES usage_events(id));
INSERT INTO sectors (id, slug, name) VALUES (1, 'financeiro', 'Financeiro');
INSERT INTO users (id, email, name, role, sector_id) VALUES
    (1, 'gestor.financeiro@empresa.ficticia', 'Helena Prado', 'gestor', 1),
    (2, 'ana@empresa.ficticia', 'Ana Lima', 'colaborador', 1),
    (3, 'admin@empresa.ficticia', 'Administrador', 'admin', NULL);
INSERT INTO usage_events (id, created_at, month_key, user_id, sector_id, event_type, route, route_reason, model_id,
    prompt_tokens, completion_tokens, total_tokens, cost_usd) VALUES
    (1, '2026-11-20T10:00:00-03:00', '2026-11', 1, 1, 'turn', 'simples', 'pedido curto e direto', 'local-qwen', 3, 4, 7, 0),
    (2, '2026-11-20T11:00:00-03:00', '2026-11', 2, 1, 'turn', 'simples', 'pedido curto e direto', 'local-qwen', 5, 6, 11, 0);
INSERT INTO conversations (id, user_id, sector_id, title, created_at, updated_at) VALUES
    (1, 1, 1, 'Da gestora', '2026-11-20T10:00:00-03:00', '2026-11-20T10:00:05-03:00'),
    (2, 2, 1, 'Da colaboradora', '2026-11-20T11:00:00-03:00', '2026-11-20T11:00:05-03:00'),
    (3, 3, NULL, 'De quem hoje é administrador', '2026-11-20T12:00:00-03:00', '2026-11-20T12:00:05-03:00');
INSERT INTO turns (id, conversation_id, created_at, question, answer, usage_event_id) VALUES
    (1, 1, '2026-11-20T10:00:00-03:00', 'pergunta sintética', 'resposta sintética', 1),
    (2, 2, '2026-11-20T11:00:00-03:00', 'outra pergunta sintética', 'outra resposta sintética', 2);
"""


def _snapshot(db):
    return {
        "conversations": _rows(db, "SELECT id, user_id, sector_id, title, created_at, updated_at FROM conversations ORDER BY id"),
        "turns": _rows(db, "SELECT * FROM turns ORDER BY id"),
        "usage_events": _rows(db, "SELECT * FROM usage_events ORDER BY id"),
    }


def test_starting_on_an_old_database_fills_author_role_once_and_touches_nothing_else(tmp_path):
    db = tmp_path / "antigo.db"
    con = sqlite3.connect(db)
    con.executescript(_OLD_SCHEMA)
    con.close()
    before = _snapshot(db)

    Store(db).init()

    roles = {r["id"]: r["author_role"] for r in _rows(db, "SELECT id, author_role FROM conversations")}
    assert roles == {1: "gestor", 2: "colaborador", 3: "colaborador"}
    assert _snapshot(db) == before

    # A segunda subida não reescreve: um valor mudado à mão continua como estava.
    con = sqlite3.connect(db)
    con.execute("UPDATE conversations SET author_role = 'gestor' WHERE id = 2")
    con.commit()
    con.close()
    Store(db).init()
    roles = {r["id"]: r["author_role"] for r in _rows(db, "SELECT id, author_role FROM conversations")}
    assert roles == {1: "gestor", 2: "gestor", 3: "colaborador"}
    assert _snapshot(db) == before


# ---------------------------------------------------------------- critério 16


def test_after_a_sector_move_the_old_manager_reads_the_old_and_the_new_reads_the_new(world):
    client, _, _ = world
    antiga = _conversa(client, ANA)
    _mudar(client, ANA, setor="juridico")
    nova = _conversa(client, ANA, "Pergunta no Jurídico")

    assert _ids(_equipe(client, HELENA), ANA) == [antiga]
    assert _ler(client, HELENA, antiga).status_code == 200
    assert _ler(client, HELENA, nova).status_code == 403
    assert _ids(_equipe(client, IGOR), ANA) == [nova]
    assert _ler(client, IGOR, nova).status_code == 200
    recusa = _ler(client, IGOR, antiga)
    assert recusa.status_code == 403
    assert recusa.json()["detail"] == NOT_TEAM


def test_what_someone_wrote_as_manager_stays_theirs_after_they_become_a_collaborator(world):
    client, _, _ = world
    como_gestora = _conversa(client, HELENA, "Pergunta da gestora")
    _mudar(client, HELENA, perfil="colaborador")
    _mudar(client, LUCIA, setor="financeiro")
    como_colaboradora = _conversa(client, HELENA, "Pergunta da colaboradora")

    assert _ids(_equipe(client, LUCIA), HELENA) == [como_colaboradora]
    assert _ler(client, LUCIA, como_gestora).status_code == 403
    assert _ler(client, LUCIA, como_colaboradora).status_code == 200


def test_the_manager_keeps_reading_a_collaborator_who_became_admin(world):
    client, _, _ = world
    conv = _conversa(client, BRUNO)
    _mudar(client, BRUNO, perfil="admin")
    assert _ids(_equipe(client, HELENA), BRUNO) == [conv]
    assert _ler(client, HELENA, conv).status_code == 200


def test_nobody_reads_the_old_conversations_of_a_collaborator_promoted_to_manager_of_the_same_sector(world):
    client, _, _ = world
    conv = _conversa(client, ANA)
    _mudar(client, HELENA, perfil="colaborador")
    _mudar(client, ANA, perfil="gestor")
    assert _ids(_equipe(client, ANA), ANA) == []
    assert _ler(client, ANA, conv).status_code == 403
    # Helena, agora colaboradora, não é gestora de ninguém.
    assert como(client, HELENA).get(f"/api/equipe/conversas/{conv}").status_code == 403


# ---------------------------------------------------------------- critério 17


def test_the_team_lists_who_left_with_a_readable_conversation_and_why(world):
    client, _, _ = world
    _conversa(client, ANA)
    _conversa(client, BRUNO)
    _mudar(client, ANA, setor="juridico")
    _mudar(client, BRUNO, perfil="admin")

    pessoas = {p["email"]: p for p in _equipe(client, HELENA)["pessoas"]}
    assert pessoas[ANA]["situacao"] == "mudou de setor"
    assert pessoas[BRUNO]["situacao"] == "agora é administrador"
    # Quem está no setor como colaborador vem sem situação.
    igor = {p["email"]: p for p in _equipe(client, IGOR)["pessoas"]}
    assert igor["carla@empresa.ficticia"]["situacao"] is None
    assert igor[ANA]["situacao"] is None


def test_who_left_without_a_readable_conversation_is_not_listed(world):
    client, _, _ = world
    _mudar(client, ANA, setor="juridico")
    assert ANA not in [p["email"] for p in _equipe(client, HELENA)["pessoas"]]


def test_a_collaborator_promoted_elsewhere_shows_now_manager(world):
    client, _, _ = world
    _conversa(client, ANA)
    assert como(client, ADMIN).post(f"/api/pessoas/{LUCIA}/desativar").status_code == 200
    _mudar(client, ANA, perfil="gestor", setor="rh")
    pessoas = {p["email"]: p for p in _equipe(client, HELENA)["pessoas"]}
    assert pessoas[ANA]["situacao"] == "agora é gestor"


# ---------------------------------------------------------------- critério 18


def _perguntar(client, email, conv, mensagem="Mais uma pergunta"):
    return como(client, email).post(f"/api/conversas/{conv}/turnos", json={"mensagem": mensagem})


def test_an_old_conversation_after_a_move_is_read_only_and_refuses_without_model_turn_or_event(world):
    client, gateway, db = world
    antiga = _conversa(client, ANA)
    _mudar(client, ANA, setor="juridico")
    calls, turns, events = gateway.calls, _rows(db, "SELECT COUNT(*) n FROM turns")[0]["n"], _rows(db, "SELECT COUNT(*) n FROM usage_events")[0]["n"]
    conta = como(client, ANA).get("/api/conta").json()

    aberta = como(client, ANA).get(f"/api/conversas/{antiga}").json()
    assert (aberta["somente_leitura"], aberta["aviso"]) == (True, AVISO_SETOR)
    lista = {c["id"]: c for c in como(client, ANA).get("/api/conversas").json()["conversas"]}
    assert (lista[antiga]["somente_leitura"], lista[antiga]["aviso"]) == (True, AVISO_SETOR)

    recusa = _perguntar(client, ANA, antiga)
    assert recusa.status_code == 409
    assert recusa.json()["detail"] == AVISO_SETOR
    anexo = como(client, ANA).put(
        f"/api/conversas/{antiga}/anexo",
        headers={"Content-Type": "application/pdf", "X-Filename": "a.pdf"},
        content=pdf_with_text("texto sintético"),
    )
    assert anexo.status_code == 409
    assert anexo.json()["detail"] == AVISO_SETOR
    assert gateway.calls == calls
    assert _rows(db, "SELECT COUNT(*) n FROM turns")[0]["n"] == turns
    assert _rows(db, "SELECT COUNT(*) n FROM usage_events")[0]["n"] == events
    assert como(client, ANA).get("/api/conta").json() == conta


def test_a_new_conversation_after_a_move_answers_in_the_new_sector(world):
    client, _, db = world
    _conversa(client, ANA)
    _mudar(client, ANA, setor="juridico")
    nova = _conversa(client, ANA, "Pergunta nova")
    aberta = como(client, ANA).get(f"/api/conversas/{nova}").json()
    assert (aberta["somente_leitura"], aberta["aviso"]) == (False, None)
    # Critério 19: o turno novo entra no registro e no custo do Jurídico.
    juridico = _rows(db, "SELECT id FROM sectors WHERE slug = 'juridico'")[0]["id"]
    ultimo = _rows(db, "SELECT sector_id FROM usage_events ORDER BY id DESC LIMIT 1")[0]
    assert ultimo["sector_id"] == juridico
    assert _rows(db, "SELECT sector_id FROM conversations WHERE id = ?", (nova,))[0]["sector_id"] == juridico


def test_a_former_manager_cannot_ask_in_what_they_wrote_as_manager(world):
    client, _, _ = world
    conv = _conversa(client, HELENA)
    _mudar(client, HELENA, perfil="colaborador")
    recusa = _perguntar(client, HELENA, conv)
    assert recusa.status_code == 409
    assert recusa.json()["detail"] == AVISO_GESTOR


def test_coming_back_to_the_same_sector_and_role_reopens_the_conversation(world):
    client, _, _ = world
    conv = _conversa(client, ANA)
    _mudar(client, ANA, setor="juridico")
    assert _perguntar(client, ANA, conv).status_code == 409
    _mudar(client, ANA, setor="financeiro")
    assert como(client, ANA).get(f"/api/conversas/{conv}").json()["somente_leitura"] is False
    assert _perguntar(client, ANA, conv).status_code == 200


def test_someone_elses_conversation_is_still_the_403_of_today(world):
    client, _, _ = world
    conv = _conversa(client, ANA)
    _mudar(client, ANA, setor="juridico")
    response = _perguntar(client, BRUNO, conv)
    assert response.status_code == 403


# ---------------------------------------------------------------- critério 20


def test_search_still_finds_text_in_read_only_conversations(world):
    client, _, _ = world
    conv = _conversa(client, ANA, "Prazo do balancete trimestral")
    _mudar(client, ANA, setor="juridico")
    resultado = como(client, ANA).post("/api/pesquisa", json={"texto": "balancete"}).json()
    assert [r["id"] for r in resultado["resultados"]] == [conv]
    assert como(client, ANA).get(f"/api/conversas/{conv}").status_code == 200
