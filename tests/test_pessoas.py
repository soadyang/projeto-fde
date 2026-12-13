"""Cadastro de pessoas. S1: o administrador cria uma pessoa e o gestor do setor a encontra sem limite (critérios 1 a 10).
S2: o administrador desativa uma pessoa; ela não entra, o limite volta e os turnos ficam (critérios 16 a 27)."""

import sqlite3
from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from switch.api import create_app
from switch.avatar import avatar
from switch.pessoas import PessoaInputError, build, parse_nova
from tests.conftest import FROZEN_NOW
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
FORMATO = {"email", "nome", "perfil", "setor", "setor_slug", "setor_do", "setor_no", "limite", "desativada", "desativada_em", "voce", "cargo", "primeiro_acesso_pendente", "avatar"}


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
        "setor_do": "do Financeiro",
        "setor_no": "no Financeiro",
        "limite": None,
        "desativada": False,
        "desativada_em": None,
        "voce": False,
        "cargo": None,
        "primeiro_acesso_pendente": True,
        "avatar": avatar(ELISA, None),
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
    # A linha da desativada continua na tabela, e é ela que ocupa o e-mail.
    assert _criar(client).status_code == 201
    assert _desativar(client, ELISA).status_code == 200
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
    # R3c, critério 26: um gestor ativo por setor; o RH fica sem gestor antes de o Marcos ser criado.
    assert _desativar(client, "gestor.rh@empresa.ficticia").status_code == 200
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


# ================================================================ S2: desativar (critérios 16 a 27)
CARLA = "carla@empresa.ficticia"
DENIED = "O e-mail ou a senha não conferem."
DESATIVADA = "Esta pessoa está desativada."
NOV = datetime(2026, 11, 10, 10, 0).astimezone()


def _mes(offset=0):
    now = FROZEN_NOW  # o relógio da suíte (tests/conftest.py)
    index = now.year * 12 + now.month - 1 + offset
    return f"{index // 12:04d}-{index % 12 + 1:02d}"


def _desativar(client, email, ator=ADMIN):
    return como(client, ator).post(f"/api/pessoas/{email}/desativar")


def _bonus(client, email, tokens, month=None, gestor=HELENA):
    body = {"tokens": tokens}
    if month:
        body["month"] = month
    return como(client, gestor).post(f"/api/pessoas/{email}/bonus", json=body)


def _setor_uso(client, month=None, gestor=HELENA):
    params = {"month": month} if month else {}
    return como(client, gestor).get("/api/uso", params=params).json()["sectors"][0]


def _turno(client, email, *, route="forte", tokens=100, cost=0.01, at=None):
    store = client.app.state.store
    person = store.user_by_email(email)
    store.add_event(
        user_id=person["id"],
        sector_id=person["sector_id"],
        event_type="turn",
        route=route,
        route_reason="nenhum dos dois",
        model_id="strong-gemini" if route == "forte" else "local-qwen",
        prompt_tokens=tokens,
        completion_tokens=0,
        cost_usd=cost,
        at=at,
    )


def _sessoes(db, email):
    return _rows(db, "SELECT COUNT(*) FROM sessions s JOIN users u ON u.id = s.user_id WHERE u.email = ?", (email,))[0][0]


def _financeiro_com_limites(client):
    """Financeiro com teto 10.000, Ana 3.000 mais bônus de 500 no mês e Bruno 2.000 (os exemplos dos critérios 16 e 17)."""
    _cap(client, 10_000)
    assert _limit(client, ANA, 3_000).status_code == 200
    assert _limit(client, BRUNO, 2_000).status_code == 200
    assert _bonus(client, ANA, 500).status_code == 200


# ---------------------------------------------------------------- critério 16: a desativação
def test_desativar_grava_zera_o_limite_apaga_as_sessoes_e_devolve(client, db):
    _financeiro_com_limites(client)
    como(client, ANA)
    assert _sessoes(db, ANA) == 1

    response = _desativar(client, ANA)
    assert response.status_code == 200
    body = response.json()
    assert set(body) == FORMATO | {"limite_devolvido"}
    assert body["email"] == ANA
    assert body["desativada"] is True
    assert body["desativada_em"]
    assert body["limite"] is None
    assert body["limite_devolvido"] == 3_500
    deactivated_at, limit = _rows(db, "SELECT deactivated_at, monthly_limit_tokens FROM users WHERE email = ?", (ANA,))[0]
    assert deactivated_at == body["desativada_em"]
    assert limit is None
    assert _sessoes(db, ANA) == 0


@pytest.mark.parametrize(
    "email,devolvido",
    [(BRUNO, 2_000), (CARLA, 0)],
    ids=["com limite sem bonus", "sem limite"],
)
def test_limite_devolvido_conta_o_que_havia(client, email, devolvido):
    _financeiro_com_limites(client)
    response = _desativar(client, email)
    assert response.status_code == 200
    assert response.json()["limite_devolvido"] == devolvido


def test_desativar_outro_administrador_devolve_zero(client):
    rita = "rita@empresa.ficticia"
    assert _criar(client, nome="Rita Sá", email=rita, perfil="admin", setor=None).status_code == 201
    response = _desativar(client, rita)
    assert response.status_code == 200
    assert response.json()["limite_devolvido"] == 0
    assert response.json()["desativada"] is True


@pytest.mark.parametrize("email", [HELENA, ANA])
def test_outro_perfil_nao_desativa(client, db, email):
    response = _desativar(client, BRUNO, ator=email)
    assert response.status_code == 403
    assert response.json()["detail"] == ONLY_ADMIN
    assert _rows(db, "SELECT deactivated_at FROM users WHERE email = ?", (BRUNO,))[0][0] is None
    assert _count(db, "usage_events") == 0


def test_desativar_sem_sessao_recebe_401(client, db):
    client.cookies.clear()
    response = client.post(f"/api/pessoas/{BRUNO}/desativar")
    assert response.status_code == 401
    assert response.json()["detail"] == NO_SESSION
    assert _rows(db, "SELECT deactivated_at FROM users WHERE email = ?", (BRUNO,))[0][0] is None


# ---------------------------------------------------------------- critério 17: a reserva sobe
def test_reserva_sobe_o_limite_e_o_bonus_e_o_distribuido_cai(client):
    _financeiro_com_limites(client)
    antes = _setor_uso(client)
    assert antes["reserve_tokens"] == 4_500
    seguinte = _setor_uso(client, _mes(1))
    assert seguinte["reserve_tokens"] == 5_000

    assert _desativar(client, ANA).status_code == 200
    depois = _setor_uso(client)
    assert depois["reserve_tokens"] == 8_000
    assert depois["distributed_tokens"] == antes["distributed_tokens"] - 3_500
    assert _setor_uso(client, _mes(1))["reserve_tokens"] == 8_000


def test_bonus_de_outro_mes_tambem_volta(client):
    _financeiro_com_limites(client)
    assert _bonus(client, ANA, 700, month=_mes(-1)).status_code == 200
    assert _setor_uso(client, _mes(-1))["reserve_tokens"] == 10_000 - 3_000 - 700 - 2_000
    assert _desativar(client, ANA).status_code == 200
    assert _setor_uso(client, _mes(-1))["reserve_tokens"] == 8_000


def test_pessoa_sem_limite_nao_muda_a_reserva(client):
    _financeiro_com_limites(client)
    assert _criar(client).status_code == 201
    antes = _setor_uso(client)["reserve_tokens"]
    assert _desativar(client, ELISA).status_code == 200
    assert _setor_uso(client)["reserve_tokens"] == antes


def test_sem_limite_e_com_bonus_no_mes_desativar_devolve_zero_e_a_reserva_nao_muda(client):
    # desativar-sem-limite: a confirmação diz que a reserva não muda quando `limite` é nulo, mesmo com bônus no mês.
    _financeiro_com_limites(client)
    assert _criar(client).status_code == 201
    assert _limit(client, ELISA, 1_000).status_code == 200
    assert _bonus(client, ELISA, 400).status_code == 200
    assert _limit(client, ELISA, None).status_code == 200
    antes = _setor_uso(client)["reserve_tokens"]
    response = _desativar(client, ELISA)
    assert response.status_code == 200
    assert response.json()["limite_devolvido"] == 0
    assert _setor_uso(client)["reserve_tokens"] == antes


def test_setor_sem_teto_segue_sem_reserva(client):
    assert _desativar(client, ANA).status_code == 200
    assert _setor_uso(client)["reserve_tokens"] is None


# ---------------------------------------------------------------- critério 18: a entrada
def test_desativada_nao_entra_com_a_senha_certa(client, db):
    errada = client.post("/api/entrar", json={"email": ANA, "senha": "outra-senha"})
    assert _desativar(client, ANA).status_code == 200
    client.cookies.clear()
    eventos = _count(db, "usage_events")

    response = client.post("/api/entrar", json={"email": ANA, "senha": SENHA})
    assert response.status_code == 401
    assert response.json() == errada.json() == {"detail": DENIED}
    assert "set-cookie" not in response.headers
    assert _sessoes(db, ANA) == 0
    assert _count(db, "usage_events") == eventos


def test_quem_pode_entrar_segue_entrando(client):
    assert _desativar(client, ANA).status_code == 200
    client.cookies.clear()
    assert client.post("/api/entrar", json={"email": BRUNO, "senha": SENHA}).status_code == 200


# ---------------------------------------------------------------- critério 19: a sessão aberta cai
ROTAS_DA_SESSAO = ["/api/conta", "/api/sessao", "/api/conversas", "/api/inicio", "/api/uso", "/api/registros", "/uso", "/registros"]


def test_sessao_aberta_antes_cai_em_toda_rota(client):
    ana = TestClient(client.app)
    ana.cookies.set("switch_sessao", client.app.state.store.open_session(client.app.state.store.user_by_email(ANA)["id"]))
    assert ana.get("/api/conta").status_code == 200

    assert _desativar(client, ANA).status_code == 200
    for rota in ROTAS_DA_SESSAO:
        response = ana.get(rota)
        assert response.status_code == 401, rota
        if rota.startswith("/api/"):
            assert response.json()["detail"] == NO_SESSION, rota


def test_sessao_criada_depois_da_desativacao_tambem_cai(client, db):
    assert _desativar(client, ANA).status_code == 200
    como(client, ANA)  # insere uma linha nova em `sessions` direto no banco
    assert _sessoes(db, ANA) == 1
    response = client.get("/api/conta")
    assert response.status_code == 401
    assert response.json()["detail"] == NO_SESSION


def test_session_user_nao_devolve_a_desativada(client):
    store = client.app.state.store
    token = store.open_session(store.user_by_email(ANA)["id"])
    assert store.session_user(token)["email"] == ANA
    con = sqlite3.connect(store.path)
    con.execute("UPDATE users SET deactivated_at = '2026-12-07T10:00:00-03:00' WHERE email = ?", (ANA,))
    con.commit()
    con.close()
    assert store.session_user(token) is None


# ---------------------------------------------------------------- critério 20: a troca de pessoa
def test_desativada_sai_do_elenco_e_da_troca(client):
    assert _desativar(client, ANA).status_code == 200
    elenco = como(client, ADMIN).get("/api/elenco").json()["elenco"]
    assert ANA not in [p["email"] for p in elenco]
    assert BRUNO in [p["email"] for p in elenco]
    response = client.post("/api/trocar", json={"email": ANA})
    assert response.status_code == 404
    assert response.json()["detail"] == "Esta pessoa não existe."
    assert client.get("/api/sessao").json()["pessoa"]["email"] == ADMIN


# ---------------------------------------------------------------- critério 21: o chat da V1
def _v1(email):
    return {"Authorization": "Bearer k", "X-OpenWebUI-User-Email": email}


def test_chat_da_v1_recusa_a_desativada_sem_chamar_o_modelo(client, db):
    assert _desativar(client, ANA).status_code == 200
    eventos = _count(db, "usage_events")
    response = client.post(
        "/v1/chat/completions",
        headers=_v1(ANA),
        json={"model": "setor-financeiro", "messages": [{"role": "user", "content": "oi"}]},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Não reconheço este usuário."
    upload = client.put("/process", headers={**_v1(ANA), "content-type": "text/plain"}, content=b"texto")
    assert upload.status_code == 401
    assert upload.json()["detail"] == "Não reconheço este usuário."
    assert _count(db, "usage_events") == eventos


def test_chat_da_v1_segue_reconhecendo_quem_pode_entrar(client):
    assert _desativar(client, ANA).status_code == 200
    response = client.post(
        "/v1/chat/completions",
        headers=_v1(BRUNO),
        json={"model": "setor-juridico", "messages": [{"role": "user", "content": "oi"}]},
    )
    assert response.status_code == 403  # passou do reconhecimento e parou no setor


# ---------------------------------------------------------------- critério 22: nenhum número muda
NUMEROS = ("tokens", "cost_usd", "cost_label", "turns")


def _numeros(bloco):
    return {chave: bloco.get(chave) for chave in NUMEROS}


def test_desativar_nao_muda_registro_nem_custo(client):
    _cap(client, 10_000)
    assert _limit(client, ANA, 3_000).status_code == 200
    _turno(client, ANA, tokens=1_000, cost=0.02)
    _turno(client, ANA, tokens=500, cost=0.01)
    _turno(client, ANA, route="simples", tokens=300, cost=0.0003)
    _turno(client, BRUNO, route="simples", tokens=200, cost=0.0002)

    def ler():
        uso = como(client, ADMIN).get("/api/uso").json()
        financeiro = next(s for s in uso["sectors"] if s["slug"] == "financeiro")
        registros = {ator: como(client, ator).get("/api/registros").json() for ator in (ADMIN, HELENA)}
        painel = como(client, ADMIN).get("/api/indicadores").json()
        custo = next(c for c in painel["indicadores"] if c["id"] == "custo_pessoa")
        return uso, financeiro, registros, custo

    uso, financeiro, registros, custo = ler()
    assert financeiro["tokens"] == 2_000 and financeiro["turns"] == {"numero": 0, "simples": 2, "forte": 2}
    assert _desativar(client, ANA).status_code == 200
    uso2, financeiro2, registros2, custo2 = ler()

    assert _numeros(uso2["company"]) == _numeros(uso["company"])
    assert _numeros(financeiro2) == _numeros(financeiro)
    for ator in (ADMIN, HELENA):
        assert registros2[ator]["summary"] == registros[ator]["summary"]
        assert registros2[ator]["events"] == registros[ator]["events"]
        assert len([e for e in registros2[ator]["events"] if "Ana Lima" in str(e.values())]) == 3
    assert custo2["pessoas"] == custo["pessoas"]
    assert "Ana Lima" in str(custo2["pessoas"])


# ---------------------------------------------------------------- critério 23: a si mesmo, inexistente, de novo
def test_administrador_nao_desativa_a_si_mesmo(client, db):
    response = _desativar(client, "Admin@Empresa.Ficticia")
    assert response.status_code == 422
    assert response.json()["detail"] == "Você não pode desativar a própria conta."
    assert _rows(db, "SELECT deactivated_at FROM users WHERE email = ?", (ADMIN,))[0][0] is None


def test_desativar_quem_nao_existe_recebe_404(client):
    response = _desativar(client, "ninguem@empresa.ficticia")
    assert response.status_code == 404
    assert response.json()["detail"] == "Esta pessoa não existe."


def test_desativar_de_novo_devolve_o_estado_da_primeira_vez(client, db):
    _financeiro_com_limites(client)
    primeira = _desativar(client, ANA).json()
    assert primeira["limite_devolvido"] == 3_500
    con = sqlite3.connect(db)
    con.execute("UPDATE users SET deactivated_at = '2026-12-01T09:00:00-03:00' WHERE email = ?", (ANA,))
    con.commit()
    con.close()
    segunda = _desativar(client, ANA)
    assert segunda.status_code == 200
    assert segunda.json()["limite_devolvido"] == 0
    assert segunda.json()["desativada_em"] == "2026-12-01T09:00:00-03:00"
    assert _setor_uso(client)["reserve_tokens"] == 8_000


# ---------------------------------------------------------------- critério 24: limite e bônus da desativada
def test_gestor_nao_define_limite_nem_bonus_da_desativada(client, db):
    _financeiro_com_limites(client)
    assert _desativar(client, ANA).status_code == 200
    reserva = _setor_uso(client)["reserve_tokens"]
    bonus = _count(db, "user_month_bonuses")

    limite = _limit(client, ANA, 1_000)
    assert limite.status_code == 422
    assert limite.json()["detail"] == DESATIVADA
    extra = _bonus(client, ANA, 100)
    assert extra.status_code == 422
    assert extra.json()["detail"] == DESATIVADA

    assert _rows(db, "SELECT monthly_limit_tokens FROM users WHERE email = ?", (ANA,))[0][0] is None
    assert _count(db, "user_month_bonuses") == bonus
    assert _setor_uso(client)["reserve_tokens"] == reserva


def test_gestor_de_outro_setor_segue_recebendo_403(client):
    assert _desativar(client, ANA).status_code == 200
    assert _limit(client, ANA, 1_000, gestor=IGOR).status_code == 403


# ---------------------------------------------------------------- critério 25: quando a desativada aparece em `people`
def _people(client, month):
    sector = _setor_uso(client, month)
    return sector, {p["email"]: p for p in sector["people"]}


def test_desativada_aparece_so_no_mes_em_que_tem_turno(client):
    _turno(client, ANA, tokens=1_000, cost=0.02, at=NOV)
    _turno(client, CARLA, tokens=100, cost=0.001, at=NOV)
    assert _desativar(client, ANA).status_code == 200
    assert _desativar(client, BRUNO).status_code == 200

    novembro, people = _people(client, "2026-11")
    assert people[ANA]["desativada"] is True
    assert BRUNO not in people
    assert people[HELENA]["desativada"] is False
    assert sum(float(p["cost_usd"]) for p in novembro["people"]) == pytest.approx(float(novembro["cost_usd"]))

    _, outubro = _people(client, "2026-10")
    assert ANA not in outubro
    assert BRUNO not in outubro
    assert outubro[HELENA]["desativada"] is False


def test_quem_pode_entrar_aparece_sempre_marcado_falso(client):
    _, people = _people(client, "2026-10")
    assert set(people) == {HELENA, ANA, BRUNO}
    assert all(p["desativada"] is False for p in people.values())


# ---------------------------------------------------------------- critério 26: fora dos grupos de "Início"
def _grupos(client):
    setor = como(client, HELENA).get("/api/inicio").json()["setor"]
    emails = [p["email"] for grupo in ("acima_80", "bloqueados", "sem_limite") for p in setor[grupo]]
    return setor, emails


def test_desativada_com_turno_sai_dos_grupos_de_inicio(client):
    _cap(client, 10_000)
    assert _limit(client, ANA, 1_000).status_code == 200
    assert _limit(client, BRUNO, 2_000).status_code == 200
    _turno(client, ANA, tokens=900)
    setor, emails = _grupos(client)
    assert ANA in [p["email"] for p in setor["acima_80"]]
    assert setor["em_dia"] == 1

    assert _desativar(client, ANA).status_code == 200
    setor, emails = _grupos(client)
    assert ANA not in emails
    assert setor["em_dia"] == 1

    assert _desativar(client, BRUNO).status_code == 200
    setor, emails = _grupos(client)
    assert BRUNO not in emails
    assert setor["em_dia"] == 0


def test_desativada_sem_limite_nao_entra_em_sem_limite(client):
    _turno(client, ANA, tokens=100)
    assert _desativar(client, ANA).status_code == 200
    _, emails = _grupos(client)
    assert ANA not in emails
    assert BRUNO in emails


# ---------------------------------------------------------------- critério 27: pessoas ativas no mês
def test_desativada_sem_turno_sai_do_total_de_ativas(client):
    assert _desativar(client, BRUNO).status_code == 200
    assert _ativas(client)["total"] == 6


def test_desativada_com_turno_conta_no_total_e_entre_as_ativas(client):
    _turno(client, ANA, tokens=100)
    assert _desativar(client, ANA).status_code == 200
    card = _ativas(client)
    assert card["total"] == 7
    assert card["ativas"] == 1


# ---------------------------------------------------------------- a lista do cadastro e a subida (critério 1, A8)
def test_desativada_vai_para_o_fim_da_lista_e_o_resumo_conta(client):
    assert _desativar(client, ANA).status_code == 200
    body = como(client, ADMIN).get("/api/pessoas").json()
    assert body["pessoas"][-1]["email"] == ANA
    assert body["pessoas"][-1]["desativada"] is True
    assert body["resumo"] == {"podem_entrar": 7, "desativadas": 1, "sem_limite": 6}


def test_a_subida_seguinte_nao_reativa(client, db):
    assert _desativar(client, ANA).status_code == 200
    again = TestClient(create_app(db_path=db, gateway=Gateway(), api_key="k"))
    assert _rows(db, "SELECT deactivated_at IS NOT NULL FROM users WHERE email = ?", (ANA,))[0][0] == 1
    assert again.post("/api/entrar", json={"email": ANA, "senha": SENHA}).status_code == 401
