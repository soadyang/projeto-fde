"""R3a, S2: o cargo e quem ainda não entrou (critérios 9 a 15 do plano `versao-banca-r3`)."""

import sqlite3

import pytest
from fastapi.testclient import TestClient

from switch.api import create_app
from switch.pessoas import PessoaInputError, parse_cargo
from switch.store import Store
from tests.sessao import como

SENHA = "senha-sintetica-da-demo"
ADMIN = "admin@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
ANA = "ana@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"
ELISA = "elisa@empresa.ficticia"
LONGO = "Cargo muito longo para caber numa linha da lista do cadastro"  # 60 caracteres
CARGO_LONGO = "O cargo tem no máximo 60 caracteres."


class Gateway:
    def complete(self, model_id, messages):  # pragma: no cover - nada aqui chama modelo
        raise AssertionError("o cadastro não chama modelo")


@pytest.fixture(autouse=True)
def _env(monkeypatch):
    monkeypatch.delenv("SWITCH_USD_BRL", raising=False)
    monkeypatch.setenv("SWITCH_DEMO_PASSWORD", SENHA)
    monkeypatch.setenv("SWITCH_DEMO", "1")


@pytest.fixture
def db(tmp_path):
    return tmp_path / "switch.db"


@pytest.fixture
def client(db):
    return TestClient(create_app(db_path=db, gateway=Gateway(), api_key="k"))


def _rows(db, sql, args=()):
    con = sqlite3.connect(db)
    try:
        return con.execute(sql, args).fetchall()
    finally:
        con.close()


def _criar(client, **campos):
    corpo = {"nome": "Elisa Rocha", "email": ELISA, "perfil": "colaborador", "setor": "financeiro"}
    corpo.update(campos)
    return como(client, ADMIN).post("/api/pessoas", json=corpo)


def _pessoa(client, email):
    pessoas = como(client, ADMIN).get("/api/pessoas").json()["pessoas"]
    return next(p for p in pessoas if p["email"] == email)


def _entrar(client, email):
    client.cookies.clear()
    response = client.post("/api/entrar", json={"email": email, "senha": SENHA})
    assert response.status_code == 200, response.text
    return response


# ---------------------------------------------------------------- critério 9: o cargo na criação
def test_cargo_assume_60_caracteres():
    assert len(LONGO) == 60


@pytest.mark.parametrize(
    ("entrada", "gravado"),
    [("  Analista fiscal  ", "Analista fiscal"), (LONGO, LONGO), ("   ", None), (None, None), ("", None)],
)
def test_parse_cargo(entrada, gravado):
    assert parse_cargo(entrada) == gravado


def test_parse_cargo_recusa_61_caracteres():
    with pytest.raises(PessoaInputError) as erro:
        parse_cargo(LONGO + "x")
    assert str(erro.value) == CARGO_LONGO and erro.value.campo == "cargo"


def test_criar_com_cargo_grava_aparado(client):
    response = _criar(client, cargo="  Analista fiscal  ")
    assert response.status_code == 201
    assert response.json()["cargo"] == "Analista fiscal"
    assert _pessoa(client, ELISA)["cargo"] == "Analista fiscal"


def test_criar_sem_cargo_ou_so_espacos_fica_sem_cargo(client):
    assert _criar(client).json()["cargo"] is None
    assert _criar(client, email="marcos@empresa.ficticia", cargo="   ").json()["cargo"] is None


def test_criar_com_61_caracteres_e_422_e_nada_e_gravado(client, db):
    response = _criar(client, cargo=LONGO + "x")
    assert response.status_code == 422
    assert response.json() == {"detail": CARGO_LONGO, "campo": "cargo"}
    assert _rows(db, "SELECT COUNT(*) FROM users WHERE email = ?", (ELISA,))[0][0] == 0


def test_criar_com_60_caracteres_e_aceito(client):
    assert _criar(client, cargo=LONGO).json()["cargo"] == LONGO


# ---------------------------------------------------------------- critério 10: editar o cargo
def test_admin_troca_so_o_cargo(client, db):
    antes = _rows(db, "SELECT name, role, sector_id, monthly_limit_tokens, deactivated_at FROM users WHERE email = ?", (ANA,))
    response = como(client, ADMIN).put(f"/api/pessoas/{ANA}", json={"cargo": " Analista fiscal "})
    assert response.status_code == 200
    body = response.json()
    assert body["email"] == ANA and body["cargo"] == "Analista fiscal" and body["nome"] == "Ana Lima"
    assert _rows(db, "SELECT name, role, sector_id, monthly_limit_tokens, deactivated_at FROM users WHERE email = ?", (ANA,)) == antes
    assert _pessoa(client, ANA)["cargo"] == "Analista fiscal"


def test_cargo_vazio_tira_o_cargo(client):
    como(client, ADMIN).put(f"/api/pessoas/{ANA}", json={"cargo": "Analista fiscal"})
    response = como(client, ADMIN).put(f"/api/pessoas/{ANA}", json={"cargo": ""})
    assert response.status_code == 200 and response.json()["cargo"] is None


def test_corpo_vazio_e_200_e_nada_muda(client, db):
    como(client, ADMIN).put(f"/api/pessoas/{ANA}", json={"cargo": "Analista fiscal"})
    antes = _rows(db, "SELECT * FROM users WHERE email = ?", (ANA,))
    response = como(client, ADMIN).put(f"/api/pessoas/{ANA}", json={})
    assert response.status_code == 200 and response.json()["cargo"] == "Analista fiscal"
    assert _rows(db, "SELECT * FROM users WHERE email = ?", (ANA,)) == antes


def test_editar_cargo_de_desativada_e_aceito(client):
    como(client, ADMIN).post(f"/api/pessoas/{BRUNO}/desativar")
    response = como(client, ADMIN).put(f"/api/pessoas/{BRUNO}", json={"cargo": "Assistente"})
    assert response.status_code == 200 and response.json()["cargo"] == "Assistente"
    assert response.json()["desativada"] is True


def test_editar_pessoa_inexistente_e_404(client):
    assert como(client, ADMIN).put("/api/pessoas/ninguem@empresa.ficticia", json={"cargo": "x"}).status_code == 404


def test_editar_cargo_longo_e_422(client):
    response = como(client, ADMIN).put(f"/api/pessoas/{ANA}", json={"cargo": LONGO + "x"})
    assert response.status_code == 422
    assert response.json() == {"detail": CARGO_LONGO, "campo": "cargo"}


@pytest.mark.parametrize("quem", [HELENA, ANA])
def test_quem_nao_e_admin_recebe_403_sem_evento(client, db, quem):
    eventos = _rows(db, "SELECT COUNT(*) FROM usage_events")[0][0]
    response = como(client, quem).put(f"/api/pessoas/{ANA}", json={"cargo": "Chefe"})
    assert response.status_code == 403
    assert _rows(db, "SELECT COUNT(*) FROM usage_events")[0][0] == eventos
    assert _rows(db, "SELECT job_title FROM users WHERE email = ?", (ANA,))[0][0] is None


def test_sem_sessao_editar_e_401(client):
    client.cookies.clear()
    assert client.put(f"/api/pessoas/{ANA}", json={"cargo": "x"}).status_code == 401


# ---------------------------------------------------------------- critério 11: o cargo não muda uso nem registro
def test_cargo_nao_muda_uso_nem_registro(client):
    store = client.app.state.store
    ana = store.user_by_email(ANA)
    store.add_event(user_id=ana["id"], sector_id=ana["sector_id"], event_type="turn", route="simples",
                    route_reason="pergunta curta", model_id="cheap-gemini", prompt_tokens=10, completion_tokens=20, cost_usd=0.001)
    leituras = {}
    for quem in (ADMIN, HELENA, ANA):
        como(client, quem)
        leituras[quem] = (client.get("/api/uso").json(), client.get("/api/registros").json())
    como(client, ADMIN).put(f"/api/pessoas/{ANA}", json={"cargo": "Analista fiscal"})
    for quem in (ADMIN, HELENA, ANA):
        como(client, quem)
        uso, registros = client.get("/api/uso").json(), client.get("/api/registros").json()
        assert _sem_cargo(uso) == _sem_cargo(leituras[quem][0])
        assert registros == leituras[quem][1]


def _sem_cargo(payload):
    """O cargo aparece na pessoa da lista do setor (critério 12); o resto da leitura fica igual."""
    if isinstance(payload, list):
        return [_sem_cargo(item) for item in payload]
    if isinstance(payload, dict):
        return {k: _sem_cargo(v) for k, v in payload.items() if k != "cargo"}
    return payload


# ---------------------------------------------------------------- critério 12: o cargo em toda pessoa
def test_cargo_na_sessao_na_entrada_no_elenco_e_no_cadastro(client):
    como(client, ADMIN).put(f"/api/pessoas/{ANA}", json={"cargo": "Analista fiscal"})
    entrada = _entrar(client, ANA).json()
    assert entrada["pessoa"]["cargo"] == "Analista fiscal"
    assert client.get("/api/sessao").json()["pessoa"]["cargo"] == "Analista fiscal"
    elenco = como(client, ADMIN).get("/api/elenco").json()["elenco"]
    assert {p["email"]: p["cargo"] for p in elenco}[ANA] == "Analista fiscal"
    assert {p["email"]: p["cargo"] for p in elenco}[BRUNO] is None
    assert _pessoa(client, ANA)["cargo"] == "Analista fiscal"


def test_cargo_na_equipe_e_na_lista_de_limites_do_setor(client):
    como(client, ADMIN).put(f"/api/pessoas/{ANA}", json={"cargo": "Analista fiscal"})
    equipe = como(client, HELENA).get("/api/equipe").json()["pessoas"]
    assert {p["email"]: p["cargo"] for p in equipe} == {ANA: "Analista fiscal", BRUNO: None}
    setor = como(client, HELENA).get("/api/uso").json()["sectors"][0]
    assert {p["email"]: p["cargo"] for p in setor["people"]}[ANA] == "Analista fiscal"


# ---------------------------------------------------------------- critério 13: a primeira entrada
def test_primeira_entrada_grava_o_momento_e_a_segunda_nao_muda(client, db):
    assert _rows(db, "SELECT first_login_at FROM users WHERE email = ?", (ANA,))[0][0] is None
    _entrar(client, ANA)
    primeira = _rows(db, "SELECT first_login_at FROM users WHERE email = ?", (ANA,))[0][0]
    assert primeira
    client.post("/api/sair")
    con = sqlite3.connect(db)
    con.execute("UPDATE users SET first_login_at = '2026-11-01T09:00:00-03:00' WHERE email = ?", (ANA,))
    con.commit()
    con.close()
    _entrar(client, ANA)
    assert _rows(db, "SELECT first_login_at FROM users WHERE email = ?", (ANA,))[0][0] == "2026-11-01T09:00:00-03:00"


def test_entrada_recusada_nao_grava_primeira_entrada(client, db):
    client.cookies.clear()
    assert client.post("/api/entrar", json={"email": ANA, "senha": "errada"}).status_code == 401
    assert _rows(db, "SELECT first_login_at FROM users WHERE email = ?", (ANA,))[0][0] is None


# ---------------------------------------------------------------- critério 14: primeiro acesso pendente
def test_criada_agora_e_pendente(client):
    _criar(client)
    assert _pessoa(client, ELISA)["primeiro_acesso_pendente"] is True


def test_criada_e_entrou_uma_vez_nao_e_pendente(client):
    _criar(client)
    _entrar(client, ELISA)
    client.post("/api/sair")
    assert _pessoa(client, ELISA)["primeiro_acesso_pendente"] is False


def test_com_turno_gravado_e_sem_entrar_nao_e_pendente(client):
    store = client.app.state.store
    bruno = store.user_by_email(BRUNO)
    store.add_event(user_id=bruno["id"], sector_id=bruno["sector_id"], event_type="turn", route="numero",
                    route_reason="CPF", model_id="local-qwen", prompt_tokens=1, completion_tokens=1)
    assert _pessoa(client, BRUNO)["primeiro_acesso_pendente"] is False


def test_qualquer_evento_no_registro_tira_a_marca(client):
    store = client.app.state.store
    bruno = store.user_by_email(BRUNO)
    store.add_event(user_id=bruno["id"], sector_id=bruno["sector_id"], event_type="access_denied")
    assert _pessoa(client, BRUNO)["primeiro_acesso_pendente"] is False


def test_escolhida_pelo_atalho_continua_pendente(client):
    _criar(client)
    como(client, ADMIN)
    assert client.post("/api/trocar", json={"email": ELISA}).status_code == 200
    assert client.get("/api/sessao").json()["pessoa"]["email"] == ELISA
    assert _pessoa(client, ELISA)["primeiro_acesso_pendente"] is True


def test_desativada_que_nunca_entrou_nao_e_pendente(client):
    _criar(client)
    como(client, ADMIN).post(f"/api/pessoas/{ELISA}/desativar")
    assert _pessoa(client, ELISA)["primeiro_acesso_pendente"] is False


def test_sessao_aberta_por_senha_antes_da_coluna_nao_e_pendente(client):
    # `como` abre a sessão direto no banco, como uma entrada com senha feita antes de `first_login_at` existir.
    como(client, BRUNO)
    assert _pessoa(client, BRUNO)["primeiro_acesso_pendente"] is False
    # Sem rastro nenhum, a pessoa do banco novo é pendente.
    assert _pessoa(client, "carla@empresa.ficticia")["primeiro_acesso_pendente"] is True


# ---------------------------------------------------------------- critério 15: a subida sobre o esquema de hoje
_ESQUEMA_DE_HOJE = """
CREATE TABLE sectors (id INTEGER PRIMARY KEY, slug TEXT NOT NULL UNIQUE, name TEXT NOT NULL,
    monthly_cap_tokens INTEGER CHECK (monthly_cap_tokens IS NULL OR monthly_cap_tokens >= 0));
CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT NOT NULL UNIQUE, name TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('admin', 'gestor', 'colaborador')), sector_id INTEGER REFERENCES sectors(id),
    monthly_limit_tokens INTEGER CHECK (monthly_limit_tokens IS NULL OR monthly_limit_tokens >= 0), deactivated_at TEXT,
    password_hash TEXT);
CREATE TABLE usage_events (id INTEGER PRIMARY KEY, created_at TEXT NOT NULL, month_key TEXT NOT NULL,
    user_id INTEGER NOT NULL REFERENCES users(id), sector_id INTEGER REFERENCES sectors(id),
    event_type TEXT NOT NULL CHECK (event_type IN ('turn', 'access_denied', 'attachment_rejected', 'blocked_by_limit')),
    route TEXT CHECK (route IS NULL OR route IN ('numero', 'simples', 'forte')), route_reason TEXT, model_id TEXT,
    prompt_tokens INTEGER, completion_tokens INTEGER, total_tokens INTEGER, cost_usd REAL);
CREATE TABLE sessions (token_hash TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
    created_at TEXT NOT NULL, expires_at TEXT NOT NULL);
CREATE TABLE conversations (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
    sector_id INTEGER REFERENCES sectors(id), title TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
CREATE TABLE turns (id INTEGER PRIMARY KEY, conversation_id INTEGER NOT NULL REFERENCES conversations(id),
    created_at TEXT NOT NULL, question TEXT NOT NULL, attachment_name TEXT, attachment_text TEXT, answer TEXT NOT NULL,
    usage_event_id INTEGER NOT NULL UNIQUE REFERENCES usage_events(id));
INSERT INTO sectors (id, slug, name) VALUES (1, 'financeiro', 'Financeiro');
INSERT INTO users (id, email, name, role, sector_id) VALUES (1, 'ana@empresa.ficticia', 'Ana Lima', 'colaborador', 1);
INSERT INTO usage_events VALUES (1, '2026-11-30T10:00:00-03:00', '2026-11', 1, 1, 'turn', 'simples', 'pergunta curta',
    'cheap-gemini', 10, 20, 30, 0.00003);
INSERT INTO conversations VALUES (1, 1, 1, 'Pergunta', '2026-11-30T10:00:00-03:00', '2026-11-30T10:00:00-03:00');
INSERT INTO turns VALUES (1, 1, '2026-11-30T10:00:00-03:00', 'Pergunta', NULL, NULL, 'Resposta', 1);
"""


def test_subida_sobre_o_esquema_de_hoje_cria_colunas_nulas_sem_mudar_linhas(tmp_path):
    db = tmp_path / "antigo.db"
    con = sqlite3.connect(db)
    con.executescript(_ESQUEMA_DE_HOJE)
    con.commit()
    # `conversations` compara as colunas deste esquema: a R3c acrescenta `author_role`, preenchida na subida
    # pelo critério 15, que tem teste próprio (decisão do autor em 10/12/2026, plano `versao-banca-r3c`).
    colunas_conversa = "id, user_id, sector_id, title, created_at, updated_at"
    consultas = {
        "usage_events": "SELECT * FROM usage_events ORDER BY id",
        "turns": "SELECT * FROM turns ORDER BY id",
        "conversations": f"SELECT {colunas_conversa} FROM conversations ORDER BY id",
    }
    antes = {t: con.execute(sql).fetchall() for t, sql in consultas.items()}
    sql_eventos = con.execute("SELECT sql FROM sqlite_master WHERE name = 'usage_events'").fetchone()[0]
    con.close()

    Store(db).init()

    con = sqlite3.connect(db)
    try:
        colunas = {row[1] for row in con.execute("PRAGMA table_info(users)")}
        assert {"job_title", "avatar_color", "first_login_at"} <= colunas
        assert con.execute("SELECT job_title, avatar_color, first_login_at FROM users WHERE id = 1").fetchone() == (None, None, None)
        assert con.execute("SELECT COUNT(*) FROM users WHERE job_title IS NOT NULL OR avatar_color IS NOT NULL OR first_login_at IS NOT NULL").fetchone()[0] == 0
        for tabela, linhas in antes.items():
            assert con.execute(consultas[tabela]).fetchall() == linhas
        assert con.execute("SELECT sql FROM sqlite_master WHERE name = 'usage_events'").fetchone()[0] == sql_eventos
    finally:
        con.close()
