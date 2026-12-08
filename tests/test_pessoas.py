"""Cadastro de pessoas, S1: o administrador cria uma pessoa e o gestor do setor a encontra sem limite (critérios 1 a 10)."""

import sqlite3

import pytest
from fastapi.testclient import TestClient

from switch.api import create_app
from switch.pessoas import PessoaInputError, build, parse_nova
from tests.sessao import como

SENHA = "senha-sintetica-da-demo"
ADMIN = "admin@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
IGOR = "gestor.juridico@empresa.ficticia"
ANA = "ana@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"
ELISA = "elisa@empresa.ficticia"
MARCOS = "marcos@empresa.ficticia"
SETORES = {"financeiro", "juridico", "rh"}
NO_SESSION = "Entre com seu e-mail e senha."
ONLY_ADMIN = "Só o administrador cadastra pessoas."
FORMATO = {"email", "nome", "perfil", "setor", "setor_slug", "limite", "desativada", "desativada_em", "voce"}


class Gateway:
    def complete(self, model_id, messages):  # pragma: no cover - o cadastro não chama modelo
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


def _count(db, table):
    return _rows(db, f"SELECT COUNT(*) FROM {table}")[0][0]


def _criar(client, **campos):
    corpo = {"nome": "Elisa Rocha", "email": ELISA, "perfil": "colaborador", "setor": "financeiro"}
    corpo.update(campos)
    return como(client, ADMIN).post("/api/pessoas", json=corpo)


def _cap(client, tokens, slug="financeiro"):
    assert como(client, ADMIN).put(f"/api/setores/{slug}/teto", json={"monthly_cap_tokens": tokens}).status_code == 200


def _limit(client, email, tokens, gestor=HELENA):
    return como(client, gestor).put(f"/api/pessoas/{email}/limite", json={"monthly_limit_tokens": tokens})


# ---------------------------------------------------------------- critério 1: a lista e o resumo
def test_banco_novo_lista_as_oito_com_o_resumo(client):
    response = como(client, ADMIN).get("/api/pessoas")
    assert response.status_code == 200
    body = response.json()
    assert len(body["pessoas"]) == 8
    assert all(set(p) == FORMATO for p in body["pessoas"])
    assert body["resumo"] == {"podem_entrar": 8, "desativadas": 0, "sem_limite": 7}
    admin = next(p for p in body["pessoas"] if p["email"] == ADMIN)
    assert admin["voce"] is True and admin["setor"] is None and admin["limite"] is None
    assert [p["email"] for p in body["pessoas"] if p["voce"]] == [ADMIN]
    assert body["setores"] == [
        {"slug": "financeiro", "nome": "Financeiro"},
        {"slug": "juridico", "nome": "Jurídico"},
        {"slug": "rh", "nome": "RH"},
    ]
    assert all(p["desativada"] is False and p["desativada_em"] is None for p in body["pessoas"])


def test_a_lista_vem_por_nome_sem_diferenciar_maiusculas(client):
    assert _criar(client, nome="bruna Alves", email="bruna@empresa.ficticia").status_code == 201
    nomes = [p["nome"] for p in como(client, ADMIN).get("/api/pessoas").json()["pessoas"]]
    assert nomes == sorted(nomes, key=str.casefold)
    # "bruna" minúsculo fica entre "Ana" e "Bruno", não depois de todas as maiúsculas.
    assert nomes.index("Ana Lima") < nomes.index("bruna Alves") < nomes.index("Bruno Dias")


def test_mesmo_nome_desempata_pelo_email():
    rows = [
        {"email": "z@x.ficticia", "name": "Sara", "role": "colaborador", "monthly_limit_tokens": None},
        {"email": "a@x.ficticia", "name": "sara", "role": "colaborador", "monthly_limit_tokens": None},
    ]
    assert [p["email"] for p in build(rows, [], "z@x.ficticia")["pessoas"]] == ["a@x.ficticia", "z@x.ficticia"]


def test_desativadas_vem_depois_e_o_resumo_conta_cada_grupo():
    # A coluna é da S2; a regra da ordem e do resumo já fica provada aqui, na camada que o teste alcança.
    rows = [
        {"email": "a@x.ficticia", "name": "Alice", "role": "colaborador", "monthly_limit_tokens": None, "deactivated_at": "2026-11-30T12:00:00-03:00"},
        {"email": "z@x.ficticia", "name": "Zeca", "role": "colaborador", "monthly_limit_tokens": None},
        {"email": "m@x.ficticia", "name": "Mara", "role": "gestor", "monthly_limit_tokens": 1000},
        {"email": "r@x.ficticia", "name": "Root", "role": "admin", "monthly_limit_tokens": None},
    ]
    body = build(rows, [], "r@x.ficticia")
    assert [p["nome"] for p in body["pessoas"]] == ["Mara", "Root", "Zeca", "Alice"]
    assert body["resumo"] == {"podem_entrar": 3, "desativadas": 1, "sem_limite": 1}


# ---------------------------------------------------------------- critério 2: só o administrador
@pytest.mark.parametrize("email", [HELENA, ANA])
def test_outro_perfil_recebe_403_sem_evento(client, db, email):
    response = como(client, email).get("/api/pessoas")
    assert response.status_code == 403
    assert response.json()["detail"] == ONLY_ADMIN
    assert _count(db, "usage_events") == 0


def test_sem_sessao_recebe_401(client):
    client.cookies.clear()
    for response in (client.get("/api/pessoas"), client.post("/api/pessoas", json={})):
        assert response.status_code == 401
        assert response.json()["detail"] == NO_SESSION


def test_gestor_nao_cria_mesmo_com_corpo_valido(client, db):
    corpo = {"nome": "Elisa Rocha", "email": ELISA, "perfil": "colaborador", "setor": "financeiro"}
    response = como(client, HELENA).post("/api/pessoas", json=corpo)
    assert response.status_code == 403
    assert response.json()["detail"] == ONLY_ADMIN
    assert _count(db, "users") == 8
    assert _count(db, "usage_events") == 0


# ---------------------------------------------------------------- critério 3: criar
def test_cria_com_nome_e_email_normalizados(client, db):
    response = _criar(client, nome=" Elisa Rocha ", email="Elisa@Empresa.Ficticia")
    assert response.status_code == 201
    assert response.json() == {
        "email": ELISA,
        "nome": "Elisa Rocha",
        "perfil": "colaborador",
        "setor": "Financeiro",
        "setor_slug": "financeiro",
        "limite": None,
        "desativada": False,
        "desativada_em": None,
        "voce": False,
    }
    assert _rows(db, "SELECT name, email, role, monthly_limit_tokens FROM users WHERE email = ?", (ELISA,)) == [
        ("Elisa Rocha", ELISA, "colaborador", None)
    ]
    assert _count(db, "usage_events") == 0


def test_cria_administrador_sem_setor(client, db):
    response = _criar(client, nome="Rita Sá", email="rita@empresa.ficticia", perfil="admin", setor=None)
    assert response.status_code == 201
    assert response.json()["setor"] is None and response.json()["setor_slug"] is None
    assert _rows(db, "SELECT sector_id FROM users WHERE email = ?", ("rita@empresa.ficticia",)) == [(None,)]


# ---------------------------------------------------------------- critério 4: entrada inválida
@pytest.mark.parametrize(
    ("campos", "detail", "campo"),
    [
        ({"nome": ""}, "Informe o nome.", "nome"),
        ({"nome": "   "}, "Informe o nome.", "nome"),
        ({"nome": None}, "Informe o nome.", "nome"),
        ({"nome": "x" * 81}, "O nome tem até 80 caracteres.", "nome"),
        ({"email": "elisa.empresa.ficticia"}, "Informe um e-mail válido.", "email"),
        ({"email": "elisa rocha@empresa.ficticia"}, "Informe um e-mail válido.", "email"),
        ({"email": "elisa@empresa"}, "Informe um e-mail válido.", "email"),
        ({"email": "e" * 240 + "@empresa.ficticia"}, "Informe um e-mail válido.", "email"),
        ({"email": "@empresa.ficticia"}, "Informe um e-mail válido.", "email"),
        ({"perfil": "dono"}, "Escolha um perfil.", "perfil"),
        ({"perfil": None}, "Escolha um perfil.", "perfil"),
        ({"perfil": "colaborador", "setor": None}, "Escolha o setor.", "setor"),
        ({"perfil": "gestor", "setor": ""}, "Escolha o setor.", "setor"),
        ({"setor": "marketing"}, "Este setor não existe.", "setor"),
        ({"perfil": "admin", "setor": "financeiro"}, "O administrador não tem setor.", "setor"),
    ],
)
def test_entrada_invalida_recebe_422_e_nao_cria(client, db, campos, detail, campo):
    response = _criar(client, **campos)
    assert response.status_code == 422
    assert response.json() == {"detail": detail, "campo": campo}
    assert _count(db, "users") == 8


def test_nome_de_80_caracteres_passa():
    assert parse_nova({"nome": "x" * 80, "email": ELISA, "perfil": "colaborador", "setor": "rh"}, SETORES)["nome"] == "x" * 80


def test_email_de_254_caracteres_passa():
    email = "e" * (254 - len("@empresa.ficticia")) + "@empresa.ficticia"
    assert parse_nova({"nome": "Elisa", "email": email, "perfil": "colaborador", "setor": "rh"}, SETORES)["email"] == email


@pytest.mark.parametrize("corpo", [[], "texto", 3, None])
def test_corpo_que_nao_e_objeto_pede_o_nome(corpo):
    with pytest.raises(PessoaInputError) as info:
        parse_nova(corpo, SETORES)
    assert (str(info.value), info.value.campo) == ("Informe o nome.", "nome")


def test_corpo_que_nao_e_json_pede_o_nome(client, db):
    response = como(client, ADMIN).post("/api/pessoas", content=b"isto nao e json", headers={"Content-Type": "application/json"})
    assert response.status_code == 422
    assert response.json() == {"detail": "Informe o nome.", "campo": "nome"}
    assert _count(db, "users") == 8


# ---------------------------------------------------------------- critério 5: e-mail repetido
def test_email_repetido_sem_diferenciar_maiusculas_recebe_409(client, db):
    response = _criar(client, email="ANA@empresa.ficticia")
    assert response.status_code == 409
    assert response.json() == {"detail": "Já existe uma pessoa com este e-mail.", "campo": "email"}
    assert _count(db, "users") == 8


def test_email_de_pessoa_desativada_tambem_recebe_409(client, db):
    # A coluna de desativada é da S2; a linha da pessoa continua na tabela, e é ela que ocupa o e-mail.
    assert _criar(client).status_code == 201
    response = _criar(client, nome="Outra Elisa")
    assert response.status_code == 409
    assert _count(db, "users") == 9


# ---------------------------------------------------------------- critério 6: a senha da demo
def test_criada_entra_com_a_senha_da_demo_sem_reiniciar(client):
    assert _criar(client).status_code == 201
    client.cookies.clear()
    response = client.post("/api/entrar", json={"email": ELISA, "senha": SENHA})
    assert response.status_code == 200
    assert response.json()["pessoa"]["email"] == ELISA
    assert client.get("/api/conta").status_code == 200


def test_sem_a_variavel_a_criada_nao_entra(db, monkeypatch):
    client = TestClient(create_app(db_path=db, gateway=Gateway(), api_key="k"))
    monkeypatch.delenv("SWITCH_DEMO_PASSWORD")
    assert _criar(client).status_code == 201
    assert _rows(db, "SELECT password_hash FROM users WHERE email = ?", (ELISA,)) == [(None,)]
    client.cookies.clear()
    for senha in (SENHA, ""):
        response = client.post("/api/entrar", json={"email": ELISA, "senha": senha})
        assert response.status_code == 401
        assert response.json()["detail"] == "O e-mail ou a senha não conferem."


# ---------------------------------------------------------------- critério 7: o gestor a encontra sem limite
def _pessoa_uso(client, gestor, email):
    sector = como(client, gestor).get("/api/uso").json()["sectors"][0]
    return sector, next((p for p in sector["people"] if p["email"] == email), None)


def test_gestor_do_setor_encontra_a_criada_sem_limite_e_define(client):
    _cap(client, 10_000)
    assert _limit(client, ANA, 3_000).status_code == 200
    assert _limit(client, BRUNO, 2_000).status_code == 200
    antes, _ = _pessoa_uso(client, HELENA, ELISA)
    assert antes["reserve_tokens"] == 5_000

    assert _criar(client).status_code == 201
    sector, elisa = _pessoa_uso(client, HELENA, ELISA)
    assert elisa is not None and elisa["monthly_limit_tokens"] is None
    assert sector["reserve_tokens"] == 5_000
    inicio = como(client, HELENA).get("/api/inicio").json()["setor"]
    assert ELISA in [p["email"] for p in inicio["sem_limite"]]
    assert inicio["reserva"] == 5_000

    assert _limit(client, ELISA, 1_000).status_code == 200
    sector, elisa = _pessoa_uso(client, HELENA, ELISA)
    assert elisa["monthly_limit_tokens"] == 1_000
    assert sector["reserve_tokens"] == 4_000
    inicio = como(client, HELENA).get("/api/inicio").json()["setor"]
    assert ELISA not in [p["email"] for p in inicio["sem_limite"]]
    assert inicio["reserva"] == 4_000


def test_gestor_de_outro_setor_nao_ve_nem_define(client):
    _cap(client, 10_000)
    assert _criar(client).status_code == 201
    _, elisa = _pessoa_uso(client, IGOR, ELISA)
    assert elisa is None
    assert _limit(client, ELISA, 1_000, gestor=IGOR).status_code == 403


# ---------------------------------------------------------------- critério 8: gestor criado vê o setor
def test_gestor_criado_recebe_o_setor_em_inicio(client):
    assert _criar(client, nome="Marcos Teles", email=MARCOS, perfil="gestor", setor="rh").status_code == 201
    response = como(client, MARCOS).get("/api/inicio")
    assert response.status_code == 200
    assert response.json()["setor"]["slug"] == "rh"


# ---------------------------------------------------------------- critério 9: troca de pessoa
def test_criada_aparece_no_elenco_e_na_troca(client):
    assert _criar(client).status_code == 201
    elenco = como(client, ADMIN).get("/api/elenco").json()["elenco"]
    assert ELISA in [p["email"] for p in elenco]
    response = client.post("/api/trocar", json={"email": ELISA})
    assert response.status_code == 200
    assert response.json()["pessoa"]["email"] == ELISA
    assert response.json()["pessoa"]["inicio"] == "inicio"
    assert client.get("/api/sessao").json()["pessoa"]["email"] == ELISA


# ---------------------------------------------------------------- critério 10: pessoas ativas no mês
def _ativas(client):
    panel = como(client, ADMIN).get("/api/indicadores").json()
    return next(card for card in panel["indicadores"] if card["id"] == "pessoas_ativas")


def test_criada_conta_no_total_de_pessoas_ativas(client):
    assert _ativas(client)["total"] == 7
    assert _criar(client).status_code == 201
    card = _ativas(client)
    assert card["total"] == 8
    assert card["meta"] == "6 de 8"


def test_administrador_criado_nao_muda_o_total(client):
    assert _criar(client, nome="Rita Sá", email="rita@empresa.ficticia", perfil="admin", setor=None).status_code == 201
    assert _ativas(client)["total"] == 7
