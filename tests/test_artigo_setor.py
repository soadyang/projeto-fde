"""Rodada `artigo-operacoes`, S1: a preposição do setor vem pronta da API (critérios 1 a 4, portas 1 e 2).

O banco dos testes tem Financeiro, Jurídico e RH. Para ter um setor sem artigo, o Financeiro passa a se
chamar "Operações" no banco temporário de cada teste (dado sintético); o slug continua `financeiro`.
"""

import sqlite3

import pytest
from fastapi.testclient import TestClient

from switch.api import create_app
from switch.pessoas import present_pessoa
from tests.sessao import como

SENHA = "senha-sintetica-da-demo"
ADMIN = "admin@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
IGOR = "gestor.juridico@empresa.ficticia"
ANA = "ana@empresa.ficticia"
CARLA = "carla@empresa.ficticia"
ELISA = "elisa@empresa.ficticia"


class Gateway:
    def complete(self, model_id, messages):  # pragma: no cover - nada aqui chama modelo
        raise AssertionError("nada aqui chama modelo")


@pytest.fixture(autouse=True)
def _env(monkeypatch):
    monkeypatch.delenv("SWITCH_USD_BRL", raising=False)
    monkeypatch.setenv("SWITCH_DEMO_PASSWORD", SENHA)
    monkeypatch.setenv("SWITCH_DEMO", "1")


@pytest.fixture
def client(tmp_path):
    db = tmp_path / "switch.db"
    app = create_app(db_path=db, gateway=Gateway(), api_key="k")
    with sqlite3.connect(db) as con:
        con.execute("UPDATE sectors SET name = 'Operações' WHERE slug = 'financeiro'")
    return TestClient(app)


def _pessoa(client, email):
    pessoas = como(client, ADMIN).get("/api/pessoas").json()["pessoas"]
    return next(p for p in pessoas if p["email"] == email)


# ---------------------------------------------------------------- critério 1: a lista
def test_the_list_brings_de_and_em_for_operacoes(client):
    ana = _pessoa(client, ANA)
    assert ana["setor"] == "Operações"
    assert (ana["setor_do"], ana["setor_no"]) == ("de Operações", "em Operações")


def test_the_list_keeps_do_and_no_for_the_other_sectors(client):
    carla = _pessoa(client, CARLA)
    assert (carla["setor_do"], carla["setor_no"]) == ("do Jurídico", "no Jurídico")


# ---------------------------------------------------------------- critério 2: sem setor
def test_without_a_sector_both_are_null(client):
    admin = _pessoa(client, ADMIN)
    assert admin["setor"] is None
    assert admin["setor_do"] is None and admin["setor_no"] is None


def test_present_pessoa_without_sector_name_gives_null():
    row = {"email": "x@empresa.ficticia", "name": "X", "role": "admin", "sector_name": None, "sector_slug": None}
    shown = present_pessoa(row, ADMIN)
    assert shown["setor_do"] is None and shown["setor_no"] is None


@pytest.mark.parametrize(
    "nome, do, no",
    [("Operações", "de Operações", "em Operações"), ("Financeiro", "do Financeiro", "no Financeiro"), ("RH", "do RH", "no RH")],
)
def test_present_pessoa_follows_the_switch_rule(nome, do, no):
    row = {"email": "x@empresa.ficticia", "name": "X", "role": "colaborador", "sector_name": nome, "sector_slug": "s"}
    shown = present_pessoa(row, ADMIN)
    assert (shown["setor_do"], shown["setor_no"]) == (do, no)


# ---------------------------------------------------------------- critério 1: criar, salvar, desativar
def test_creating_in_operacoes_brings_de_operacoes(client):
    corpo = {"nome": "Elisa Rocha", "email": ELISA, "perfil": "colaborador", "setor": "financeiro"}
    response = como(client, ADMIN).post("/api/pessoas", json=corpo)
    assert response.status_code == 201, response.text
    assert (response.json()["setor_do"], response.json()["setor_no"]) == ("de Operações", "em Operações")


def test_deactivating_someone_from_operacoes_brings_de_operacoes(client):
    response = como(client, ADMIN).post(f"/api/pessoas/{ANA}/desativar")
    assert response.status_code == 200, response.text
    assert response.json()["setor_do"] == "de Operações"


# ---------------------------------------------------------------- critério 3: mudar de setor
def test_moving_out_of_operacoes_brings_the_new_sector_and_the_list_had_the_old_one(client):
    antes = _pessoa(client, ANA)
    assert antes["setor_do"] == "de Operações"
    response = como(client, ADMIN).put(f"/api/pessoas/{ANA}", json={"setor": "juridico"})
    assert response.status_code == 200, response.text
    assert (response.json()["setor_do"], response.json()["setor_no"]) == ("do Jurídico", "no Jurídico")


def test_moving_into_operacoes_brings_em_operacoes(client):
    response = como(client, ADMIN).put(f"/api/pessoas/{CARLA}", json={"setor": "financeiro"})
    assert response.status_code == 200, response.text
    assert response.json()["setor_no"] == "em Operações"


# ---------------------------------------------------------------- critério 4: o Início do gestor
def test_the_gestor_of_operacoes_gets_nome_do_de_operacoes(client):
    response = como(client, HELENA).get("/api/inicio")
    assert response.status_code == 200, response.text
    assert response.json()["setor"]["nome"] == "Operações"
    assert response.json()["setor"]["nome_do"] == "de Operações"


def test_the_gestor_of_juridico_gets_nome_do_do_juridico(client):
    response = como(client, IGOR).get("/api/inicio")
    assert response.status_code == 200, response.text
    assert response.json()["setor"]["nome_do"] == "do Jurídico"
