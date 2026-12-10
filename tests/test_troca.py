"""S4 da R3a: só quem entrou como administrador troca de pessoa, e a troca fica no registro (critérios 30 a 39 e 45)."""

import sqlite3
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from switch.api import create_app
from switch.store import Store
from tests.sessao import como
from tests.test_cargo import _ESQUEMA_DE_HOJE

SENHA = "senha-sintetica-da-demo"
ADMIN = "admin@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
ANA = "ana@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"
SO_ADMIN = "Só quem entrou como administrador troca de pessoa."
TZ = timezone(timedelta(hours=-3))
MES = "2026-11"


class Gateway:
    def complete(self, model_id, messages):  # pragma: no cover - nada aqui chama modelo
        raise AssertionError("a troca não chama modelo")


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


def _entrar(client, email):
    client.cookies.clear()
    return client.post("/api/entrar", json={"email": email, "senha": SENHA})


def _trocar(client, email):
    return client.post("/api/trocar", json={"email": email})


def _id(client, email):
    return client.app.state.store.user_by_email(email)["id"]


def _trocas(db):
    return _rows(db, "SELECT actor_user_id, target_user_id, month_key FROM person_swaps ORDER BY id")


def _registros(client, **params):
    response = client.get("/api/registros", params={"month": MES, **params})
    assert response.status_code == 200, response.text
    return response.json()


# ---------------------------------------------------------------- critérios 30 e 31: a origem e a volta


def test_admin_troca_e_a_sessao_diz_quem_entrou(client, db):
    assert _entrar(client, ADMIN).json()["entrou_como"] is None
    response = _trocar(client, ANA)
    assert response.status_code == 200, response.text
    assert response.json()["pessoa"]["email"] == ANA
    assert response.json()["entrou_como"] == {"nome": "Administrador", "email": ADMIN}
    assert response.json()["demo"] is True
    sessao = client.get("/api/sessao").json()
    assert sessao["pessoa"]["email"] == ANA
    assert sessao["pessoa"]["perfil"] == "colaborador"
    assert sessao["entrou_como"] == {"nome": "Administrador", "email": ADMIN}
    assert sessao["demo"] is True
    assert _rows(db, "SELECT user_id, origin_user_id FROM sessions") == [(_id(client, ANA), _id(client, ADMIN))]


def test_admin_escolhe_a_si_mesmo_e_volta_a_ser_ele(client, db):
    _entrar(client, ADMIN)
    _trocar(client, ANA)
    response = _trocar(client, ADMIN)
    assert response.status_code == 200
    assert response.json()["entrou_como"] is None
    sessao = client.get("/api/sessao").json()
    assert sessao["pessoa"]["email"] == ADMIN
    assert sessao["entrou_como"] is None
    assert sessao["demo"] is True
    assert _rows(db, "SELECT user_id, origin_user_id FROM sessions") == [(_id(client, ADMIN), None)]


# ---------------------------------------------------------------- critério 32: demo só para quem entrou como administrador


@pytest.mark.parametrize("email", [ANA, HELENA])
def test_gestor_e_colaborador_recebem_demo_falso(client, email):
    assert _entrar(client, email).json()["demo"] is False
    assert client.get("/api/sessao").json()["demo"] is False
    assert client.get("/api/sessao").json()["entrou_como"] is None


def test_administrador_recebe_demo_verdadeiro(client):
    assert _entrar(client, ADMIN).json()["demo"] is True
    assert client.get("/api/sessao").json()["demo"] is True


def test_sem_switch_demo_ninguem_recebe_demo(db, monkeypatch):
    monkeypatch.delenv("SWITCH_DEMO")
    client = TestClient(create_app(db_path=db, gateway=Gateway(), api_key="k"))
    assert _entrar(client, ADMIN).json()["demo"] is False
    assert client.get("/api/sessao").json()["demo"] is False


# ---------------------------------------------------------------- critério 33: a recusa


@pytest.mark.parametrize("email", [ANA, HELENA])
def test_gestor_e_colaborador_recebem_403_sem_trocar_nem_gravar(client, db, email):
    _entrar(client, email)
    elenco = client.get("/api/elenco")
    assert elenco.status_code == 403
    assert elenco.json()["detail"] == SO_ADMIN
    troca = _trocar(client, ADMIN)
    assert troca.status_code == 403
    assert troca.json()["detail"] == SO_ADMIN
    assert client.get("/api/sessao").json()["pessoa"]["email"] == email
    assert _trocas(db) == []
    assert _rows(db, "SELECT COUNT(*) FROM usage_events") == [(0,)]


def test_admin_vendo_como_a_colaboradora_lista_e_troca_com_a_mesma_origem(client, db):
    _entrar(client, ADMIN)
    _trocar(client, ANA)
    assert client.get("/api/elenco").status_code == 200
    assert _trocar(client, HELENA).status_code == 200
    assert client.get("/api/sessao").json()["entrou_como"]["email"] == ADMIN
    assert _rows(db, "SELECT user_id, origin_user_id FROM sessions") == [(_id(client, HELENA), _id(client, ADMIN))]


def test_sem_switch_demo_404_para_todos(db, monkeypatch):
    monkeypatch.delenv("SWITCH_DEMO")
    client = TestClient(create_app(db_path=db, gateway=Gateway(), api_key="k"))
    for email in (ADMIN, ANA):
        _entrar(client, email)
        assert client.get("/api/elenco").status_code == 404
        assert _trocar(client, HELENA).status_code == 404


def test_sem_sessao_401(client, db):
    assert client.get("/api/elenco").status_code == 401
    assert _trocar(client, ANA).status_code == 401
    assert _trocas(db) == []


# ---------------------------------------------------------------- critério 34: a troca gravada


def test_cada_troca_que_da_certo_grava_uma_linha(client, db):
    _entrar(client, ADMIN)
    for email in (ANA, HELENA, ADMIN):
        assert _trocar(client, email).status_code == 200
    admin = _id(client, ADMIN)
    assert _trocas(db) == [
        (admin, _id(client, ANA), MES),
        (admin, _id(client, HELENA), MES),
        (admin, admin, MES),
    ]


def test_troca_recusada_nao_grava(client, db):
    _entrar(client, ADMIN)
    assert _trocar(client, "ninguem@empresa.ficticia").status_code == 404
    client.app.state.store.deactivate_person(BRUNO)
    assert _trocar(client, BRUNO).status_code == 404
    assert _trocas(db) == []


# ---------------------------------------------------------------- critério 35: o administrador vê as trocas


def _mundo(client):
    store = client.app.state.store
    ana = store.user_by_email(ANA)
    store.add_event(user_id=ana["id"], sector_id=ana["sector_id"], event_type="access_denied", at=datetime(2026, 11, 30, 10, tzinfo=TZ))
    store.add_event(user_id=ana["id"], sector_id=ana["sector_id"], event_type="blocked_by_limit", at=datetime(2026, 11, 30, 13, tzinfo=TZ))
    # O relógio da suíte está em 30/11, 12h: as trocas caem entre os dois eventos.
    _entrar(client, ADMIN)
    _trocar(client, ANA)
    _trocar(client, HELENA)
    _trocar(client, ADMIN)


def test_admin_ve_as_trocas_na_lista_na_ordem_do_momento(client):
    _mundo(client)
    body = _registros(client)
    assert [e["event_type"] for e in body["events"]] == ["blocked_by_limit", "person_swap", "person_swap", "person_swap", "access_denied"]
    trocas = [e for e in body["events"] if e["event_type"] == "person_swap"]
    assert [t["visto"]["email"] for t in trocas] == [ADMIN, HELENA, ANA]
    for troca in trocas:
        assert troca["event_label"] == "troca de pessoa"
        assert troca["name"] == "Administrador"
        assert troca["email"] == ADMIN
        assert troca["avatar"]["semente"] == ADMIN
        assert troca["visto"]["avatar"]["semente"] == troca["visto"]["email"]
        for campo in ("sector", "route", "route_reason", "model_id", "tokens_label", "cost_usd", "cost_label"):
            assert troca[campo] is None, campo
    assert body["summary"]["person_swap"] == 3
    assert body["summary"]["total"] == 5
    assert body["empty"] is False


def test_filtro_de_tipo_devolve_so_as_trocas(client):
    _mundo(client)
    body = _registros(client, event_type="person_swap")
    assert [e["event_type"] for e in body["events"]] == ["person_swap"] * 3
    assert body["summary"]["person_swap"] == 3


def test_busca_por_pessoa_casa_quem_entrou_ou_quem_foi_visto(client):
    _mundo(client)
    helena = _registros(client, pessoa="gestor.financeiro")
    assert [e["visto"]["email"] for e in helena["events"]] == [HELENA]
    assert helena["summary"]["person_swap"] == 1
    ana = _registros(client, pessoa="ana lima")
    assert sorted(e["event_type"] for e in ana["events"]) == ["access_denied", "blocked_by_limit", "person_swap"]
    admin = _registros(client, pessoa="administrador")
    assert [e["event_type"] for e in admin["events"]] == ["person_swap"] * 3


def test_so_trocas_no_mes_nao_e_mes_vazio_para_o_admin(client):
    _entrar(client, ADMIN)
    _trocar(client, ANA)
    _trocar(client, ADMIN)
    body = _registros(client)
    assert body["empty"] is False
    assert body["summary"]["person_swap"] == 2


# ---------------------------------------------------------------- critério 36: gestor e colaborador nunca veem troca


@pytest.mark.parametrize("email", [ANA, HELENA])
def test_gestor_e_colaborador_nao_veem_troca(client, email):
    _mundo(client)
    _entrar(client, email)
    body = _registros(client)
    assert all(e["event_type"] != "person_swap" for e in body["events"])
    assert "person_swap" not in body["summary"]
    assert _registros(client, event_type="person_swap")["events"] == []


def test_admin_vendo_como_a_gestora_nao_ve_troca(client):
    _mundo(client)
    _trocar(client, HELENA)
    body = _registros(client)
    assert all(e["event_type"] != "person_swap" for e in body["events"])
    assert "person_swap" not in body["summary"]
    assert _registros(client, event_type="person_swap")["events"] == []


def test_a_pagina_da_v1_continua_sem_troca(client):
    _mundo(client)
    page = client.get("/registros", params={"month": MES})
    assert page.status_code == 200
    assert "troca de pessoa" not in page.text


# ---------------------------------------------------------------- critério 37: a troca não é uso


def test_troca_nao_conta_como_uso_nem_como_primeira_entrada(client, db):
    store = client.app.state.store
    ana = store.user_by_email(ANA)
    store.add_event(user_id=ana["id"], sector_id=ana["sector_id"], event_type="turn", route="simples",
                    route_reason="pergunta curta", model_id="cheap-gemini", prompt_tokens=10, completion_tokens=20,
                    cost_usd=0.00003, at=datetime(2026, 11, 30, 9, tzinfo=TZ))

    def leitura():
        como(client, ADMIN)
        uso = client.get("/api/uso", params={"month": MES}).json()
        indicadores = client.get("/api/indicadores", params={"month": MES}).json()
        como(client, ANA)
        conta = client.get("/api/conta").json()
        return uso, indicadores, conta

    antes = leitura()
    primeira = _rows(db, "SELECT email, first_login_at FROM users ORDER BY id")
    eventos = _rows(db, "SELECT * FROM usage_events ORDER BY id")
    como(client, ADMIN)
    for email in (ANA, HELENA, ADMIN):
        assert _trocar(client, email).status_code == 200
    assert leitura() == antes
    assert _rows(db, "SELECT email, first_login_at FROM users ORDER BY id") == primeira
    assert _rows(db, "SELECT * FROM usage_events ORDER BY id") == eventos


# ---------------------------------------------------------------- critério 38: a subida sobre o esquema de hoje


def test_subida_sobre_o_esquema_de_hoje_cria_a_tabela_e_a_origem(tmp_path):
    db = tmp_path / "antigo.db"
    con = sqlite3.connect(db)
    con.executescript(_ESQUEMA_DE_HOJE)
    con.commit()
    eventos = con.execute("SELECT * FROM usage_events ORDER BY id").fetchall()
    sql_eventos = con.execute("SELECT sql FROM sqlite_master WHERE name = 'usage_events'").fetchone()[0]
    con.close()

    Store(db).init()

    assert _rows(db, "SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'person_swaps'") == [("person_swaps",)]
    colunas = {row[1] for row in _rows(db, "PRAGMA table_info(person_swaps)")}
    assert colunas == {"id", "created_at", "month_key", "actor_user_id", "target_user_id"}
    assert "origin_user_id" in {row[1] for row in _rows(db, "PRAGMA table_info(sessions)")}
    assert _rows(db, "SELECT * FROM usage_events ORDER BY id") == eventos
    assert _rows(db, "SELECT sql FROM sqlite_master WHERE name = 'usage_events'")[0][0] == sql_eventos


# ---------------------------------------------------------------- critério 39: o administrador desativado


def test_admin_desativado_perde_as_sessoes_que_abriu(client, db):
    _entrar(client, ADMIN)
    _trocar(client, ANA)
    assert client.get("/api/sessao").status_code == 200
    client.app.state.store.deactivate_person(ADMIN)
    assert client.get("/api/sessao").status_code == 401
    assert _rows(db, "SELECT COUNT(*) FROM sessions") == [(0,)]


def test_sessao_do_atalho_nao_vale_com_a_origem_desativada_mesmo_que_sobre(client, db):
    _entrar(client, ADMIN)
    _trocar(client, ANA)
    # Uma sessão que sobrou: a origem foi desativada sem passar pela rota que apaga as sessões.
    con = sqlite3.connect(db)
    con.execute("UPDATE users SET deactivated_at = '2026-11-30T12:00:00-03:00' WHERE email = ?", (ADMIN,))
    con.commit()
    con.close()
    assert client.get("/api/sessao").status_code == 401


def test_desativar_outra_pessoa_nao_derruba_a_sessao_do_atalho(client):
    _entrar(client, ADMIN)
    _trocar(client, ANA)
    client.app.state.store.deactivate_person(BRUNO)
    assert client.get("/api/sessao").json()["pessoa"]["email"] == ANA


# ---------------------------------------------------------------- critério 45: a ajuda diz que a troca fica no registro


def test_a_ajuda_e_o_passo_do_registro_falam_da_troca(client):
    _entrar(client, ANA)
    body = client.get("/api/como-funciona").json()
    ajuda = body["ajuda"]["registros"]["texto"]
    registro = next(passo for passo in body["passos"] if passo["id"] == "registro")
    for texto in (ajuda, " ".join(registro["pontos"])):
        assert "troca de pessoa pelo atalho da demonstração" in texto
        assert "fica no registro" in texto
        assert "só o administrador a vê" in texto
