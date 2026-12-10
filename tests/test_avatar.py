"""R3a, S3: o avatar, a cor e o nome (critérios 20 a 23 do plano `versao-banca-r3`)."""

import sqlite3

import pytest
from fastapi.testclient import TestClient

from switch.api import create_app
from switch.avatar import CORES, avatar, cor_padrao
from tests.sessao import como

SENHA = "senha-sintetica-da-demo"
ADMIN = "admin@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
ANA = "ana@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"


class Gateway:
    def complete(self, model_id, messages):  # pragma: no cover - nada aqui chama modelo
        raise AssertionError("o avatar não chama modelo")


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


def _turno(client, email, month="2026-11"):
    from datetime import datetime, timedelta, timezone

    store = client.app.state.store
    pessoa = store.user_by_email(email)
    quando = datetime(int(month[:4]), int(month[5:]), 20, 10, tzinfo=timezone(timedelta(hours=-3)))
    store.add_event(user_id=pessoa["id"], sector_id=pessoa["sector_id"], event_type="turn", route="simples",
                    route_reason="pergunta curta", model_id="cheap-gemini", prompt_tokens=10, completion_tokens=20,
                    cost_usd=0.001, at=quando)


def _avatares(payload):
    """Todos os objetos com `avatar` numa resposta, com o e-mail ao lado."""
    achados = []
    if isinstance(payload, list):
        for item in payload:
            achados += _avatares(item)
    elif isinstance(payload, dict):
        if "avatar" in payload:
            achados.append(payload)
        for valor in payload.values():
            achados += _avatares(valor)
    return achados


# ---------------------------------------------------------------- critério 21: a cor padrão
def test_cor_padrao_e_uma_das_cinco_e_estavel():
    emails = [f"pessoa{n}@empresa.ficticia" for n in range(200)]
    for email in emails:
        assert cor_padrao(email) in CORES
        assert cor_padrao(email) == cor_padrao(email)
    # Com 200 e-mails as cinco aparecem: a cor não é constante.
    assert {cor_padrao(email) for email in emails} == set(CORES)


def test_cor_padrao_nao_diferencia_maiusculas():
    assert cor_padrao("Ana@Empresa.Ficticia") == cor_padrao(ANA)
    assert avatar("Ana@Empresa.Ficticia", None) == avatar(ANA, None)


def test_cores_na_ordem_da_porta_5():
    assert CORES == ("amarelo", "laranja", "ambar", "ardosia", "preto")


def test_sem_escolha_a_api_devolve_a_cor_padrao_nas_duas_chamadas(client):
    como(client, ANA)
    primeira = client.get("/api/sessao").json()["pessoa"]["avatar"]
    segunda = client.get("/api/sessao").json()["pessoa"]["avatar"]
    assert primeira == segunda == {"semente": ANA, "cor": cor_padrao(ANA), "imagem": None}


# ---------------------------------------------------------------- critério 22: escolher a cor
def test_escolher_laranja_grava_e_devolve_o_avatar_novo(client, db):
    como(client, ANA)
    response = client.put("/api/perfil/cor", json={"cor": "laranja"})
    assert response.status_code == 200
    assert response.json()["pessoa"]["avatar"] == {"semente": ANA, "cor": "laranja", "imagem": None}
    assert client.get("/api/sessao").json()["pessoa"]["avatar"]["cor"] == "laranja"
    con = sqlite3.connect(db)
    try:
        assert con.execute("SELECT avatar_color FROM users WHERE email = ?", (ANA,)).fetchone()[0] == "laranja"
    finally:
        con.close()


@pytest.mark.parametrize("cor", ["azul", "#FFD60A", "", None, 3, "Laranja"])
def test_cor_fora_da_lista_e_422_e_nada_muda(client, db, cor):
    como(client, ANA)
    response = client.put("/api/perfil/cor", json={"cor": cor})
    assert response.status_code == 422
    assert response.json()["detail"] == "Cor desconhecida."
    assert client.get("/api/sessao").json()["pessoa"]["avatar"]["cor"] == cor_padrao(ANA)


def test_corpo_sem_cor_e_422(client):
    como(client, ANA)
    assert client.put("/api/perfil/cor", content=b"nada").status_code == 422


def test_sem_sessao_e_401(client):
    client.cookies.clear()
    assert client.put("/api/perfil/cor", json={"cor": "laranja"}).status_code == 401


def test_a_cor_e_so_da_pessoa_da_sessao(client):
    como(client, ANA).put("/api/perfil/cor", json={"cor": "preto"})
    elenco = {p["email"]: p["avatar"]["cor"] for p in como(client, ADMIN).get("/api/elenco").json()["elenco"]}
    assert elenco[ANA] == "preto"
    assert elenco[BRUNO] == cor_padrao(BRUNO)


# ---------------------------------------------------------------- critério 20: o avatar em toda pessoa
def test_avatar_em_cada_rota_que_devolve_pessoa(client):
    _turno(client, ANA)
    _turno(client, HELENA)
    como(client, ANA).put("/api/perfil/cor", json={"cor": "ardosia"})
    esperado_ana = {"semente": ANA, "cor": "ardosia", "imagem": None}

    client.cookies.clear()
    entrada = client.post("/api/entrar", json={"email": ANA, "senha": SENHA}).json()
    assert entrada["pessoa"]["avatar"] == esperado_ana

    leituras = {
        "sessao": como(client, ANA).get("/api/sessao").json(),
        "uso colaborador": como(client, ANA).get("/api/uso").json(),
        "registros colaborador": como(client, ANA).get("/api/registros").json(),
        "elenco": como(client, ADMIN).get("/api/elenco").json(),
        "pessoas": como(client, ADMIN).get("/api/pessoas").json(),
        "uso admin": como(client, ADMIN).get("/api/uso").json(),
        "indicadores": como(client, ADMIN).get("/api/indicadores").json(),
        "registros admin": como(client, ADMIN).get("/api/registros").json(),
        "equipe": como(client, HELENA).get("/api/equipe").json(),
        "uso gestor (lista de limites)": como(client, HELENA).get("/api/uso").json(),
    }
    for rota, corpo in leituras.items():
        achados = _avatares(corpo)
        assert achados, rota
        for item in achados:
            email = (item.get("email") or "").lower()
            assert item["avatar"]["semente"] == email, rota
            assert item["avatar"]["imagem"] is None, rota
            assert item["avatar"]["cor"] in CORES, rota
            if email == ANA:
                assert item["avatar"] == esperado_ana, rota
        assert any((item.get("email") or "") == ANA for item in achados), rota


def test_cada_evento_do_registro_traz_o_avatar_de_quem_gerou(client):
    _turno(client, ANA)
    eventos = como(client, ADMIN).get("/api/registros").json()["events"]
    assert eventos and all(e["avatar"] == avatar(e["email"], None) for e in eventos)


def test_pessoa_do_indicador_traz_o_avatar(client):
    _turno(client, ANA)
    card = next(c for c in _cartoes(como(client, ADMIN).get("/api/indicadores").json()) if c.get("pessoas"))
    assert card["pessoas"][0]["avatar"] == avatar(ANA, None)


def _cartoes(payload):
    achados = []
    if isinstance(payload, dict):
        if "pessoas" in payload:
            achados.append(payload)
        for valor in payload.values():
            achados += _cartoes(valor)
    elif isinstance(payload, list):
        for item in payload:
            achados += _cartoes(item)
    return achados


# ---------------------------------------------------------------- critério 23: o nome
def test_admin_troca_o_nome_aparado_e_uso_e_registros_mostram_o_novo_nos_meses(client):
    _turno(client, ANA, "2026-11")
    _turno(client, ANA, "2026-10")
    response = como(client, ADMIN).put(f"/api/pessoas/{ANA}", json={"nome": "  Ana Lima Souza  "})
    assert response.status_code == 200 and response.json()["nome"] == "Ana Lima Souza"
    for mes in ("2026-11", "2026-10"):
        uso = como(client, ADMIN).get(f"/api/uso?month={mes}").json()
        nomes = {p["email"]: p["name"] for s in uso["sectors"] for p in s["people"]}
        assert nomes[ANA] == "Ana Lima Souza", mes
        eventos = como(client, ADMIN).get(f"/api/registros?month={mes}").json()["events"]
        assert {e["name"] for e in eventos if e["email"] == ANA} == {"Ana Lima Souza"}, mes


@pytest.mark.parametrize("nome", ["   ", "", "x" * 81, None])
def test_nome_vazio_ou_longo_e_422_no_campo_nome(client, nome):
    response = como(client, ADMIN).put(f"/api/pessoas/{ANA}", json={"nome": nome})
    assert response.status_code == 422
    assert response.json()["campo"] == "nome"
    assert next(p for p in como(client, ADMIN).get("/api/pessoas").json()["pessoas"] if p["email"] == ANA)["nome"] == "Ana Lima"


def test_nome_com_80_caracteres_e_aceito(client):
    assert como(client, ADMIN).put(f"/api/pessoas/{ANA}", json={"nome": "x" * 80}).json()["nome"] == "x" * 80


@pytest.mark.parametrize("email", [ANA, "outra@empresa.ficticia", ""])
def test_email_no_corpo_e_422_e_nada_muda(client, db, email):
    response = como(client, ADMIN).put(f"/api/pessoas/{ANA}", json={"email": email, "nome": "Outro Nome"})
    assert response.status_code == 422
    assert response.json() == {"detail": "O e-mail não muda.", "campo": "email"}
    con = sqlite3.connect(db)
    try:
        assert con.execute("SELECT name FROM users WHERE email = ?", (ANA,)).fetchone()[0] == "Ana Lima"
    finally:
        con.close()


def test_nome_e_cargo_juntos(client):
    body = como(client, ADMIN).put(f"/api/pessoas/{ANA}", json={"nome": "Ana L.", "cargo": "Analista"}).json()
    assert (body["nome"], body["cargo"]) == ("Ana L.", "Analista")


def test_gestor_nao_troca_nome(client):
    assert como(client, HELENA).put(f"/api/pessoas/{ANA}", json={"nome": "Outro"}).status_code == 403
