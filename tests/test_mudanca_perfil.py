"""R3c, S3: o administrador muda o perfil de uma pessoa (critérios 24 a 31).

Dados sintéticos, banco temporário. O relógio da suíte está em 30/11/2026: o mês corrente é 2026-11.
"""

import sqlite3
import threading

import pytest
from fastapi.testclient import TestClient

from switch.api import create_app
from tests.sessao import como

ADMIN = "admin@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
IGOR = "gestor.juridico@empresa.ficticia"
LUCIA = "gestor.rh@empresa.ficticia"
ANA = "ana@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"
CARLA = "carla@empresa.ficticia"
OUTRA_ADMIN = "outra.admin@empresa.ficticia"
ULTIMO_ADMIN = "É o último administrador ativo."
ONLY_MANAGER = "Só o gestor lê as conversas da equipe."
ONLY_MANAGER_LIMIT = "Só o gestor do setor define o limite."
SO_LEITURA = "Dados de exemplo: só leitura."


class Gateway:
    def complete(self, model_id, messages):
        return "resposta sintética", 4, 6


@pytest.fixture
def db(tmp_path):
    return tmp_path / "switch.db"


@pytest.fixture
def client(db):
    return TestClient(create_app(db_path=db, gateway=Gateway(), api_key="k"))


def _store(client):
    return client.app.state.store


def _mudar(client, email, ator=ADMIN, **body):
    return como(client, ator).put(f"/api/pessoas/{email}", json=body)


def _ok(response):
    assert response.status_code == 200, response.text
    return response.json()


def _criar(client, **campos):
    return como(client, ADMIN).post("/api/pessoas", json=campos)


def _desativar(client, email):
    assert como(client, ADMIN).post(f"/api/pessoas/{email}/desativar").status_code == 200


def _rows(db, sql, args=()):
    con = sqlite3.connect(db)
    con.row_factory = sqlite3.Row
    try:
        return [dict(row) for row in con.execute(sql, args)]
    finally:
        con.close()


def _pessoa(db, email):
    return _rows(
        db,
        "SELECT u.role, s.slug, u.monthly_limit_tokens FROM users u LEFT JOIN sectors s ON s.id = u.sector_id WHERE u.email = ?",
        (email,),
    )[0]


def _cap(client, slug, tokens):
    assert como(client, ADMIN).put(f"/api/setores/{slug}/teto", json={"monthly_cap_tokens": tokens}).status_code == 200


def _limit(client, email, tokens, ator):
    return como(client, ator).put(f"/api/pessoas/{email}/limite", json={"monthly_limit_tokens": tokens})


def _segundo_admin(client):
    response = _criar(client, nome="Outra Admin", email=OUTRA_ADMIN, perfil="admin")
    assert response.status_code == 201, response.text


# ---------------------------------------------------------------- critério 24


def test_a_manager_turned_collaborator_keeps_sector_limit_and_loses_team_and_limits(client, db):
    _cap(client, "financeiro", 50_000)
    assert _limit(client, HELENA, 4_000, HELENA).status_code == 200
    pessoa = _ok(_mudar(client, HELENA, perfil="colaborador"))
    assert (pessoa["perfil"], pessoa["setor_slug"], pessoa["limite"]) == ("colaborador", "financeiro", 4_000)
    assert pessoa["limite_devolvido"] == 0

    equipe = como(client, HELENA).get("/api/equipe")
    assert equipe.status_code == 403 and equipe.json()["detail"] == ONLY_MANAGER
    limite = _limit(client, ANA, 1_000, HELENA)
    assert limite.status_code == 403 and limite.json()["detail"] == ONLY_MANAGER_LIMIT
    sessao = como(client, HELENA).get("/api/sessao").json()["pessoa"]
    assert (sessao["perfil"], sessao["inicio"]) == ("colaborador", como(client, ANA).get("/api/sessao").json()["pessoa"]["inicio"])


# ---------------------------------------------------------------- critério 25


def test_a_sector_without_an_active_manager_is_listed_and_its_limits_keep_working(client):
    _cap(client, "financeiro", 50_000)
    assert _limit(client, ANA, 3_000, HELENA).status_code == 200
    assert como(client, ADMIN).get("/api/pessoas").json()["setores_sem_gestor"] == []

    _ok(_mudar(client, HELENA, perfil="colaborador"))
    assert como(client, ADMIN).get("/api/pessoas").json()["setores_sem_gestor"] == [{"slug": "financeiro", "nome": "Financeiro"}]
    assert _store(client).user_by_email(ANA)["monthly_limit_tokens"] == 3_000
    # Ninguém muda limite nem dá bônus no setor sem gestor: nem a antiga gestora, nem o administrador.
    assert _limit(client, ANA, 5_000, HELENA).status_code == 403
    assert _limit(client, ANA, 5_000, ADMIN).status_code == 403
    bonus = como(client, ADMIN).post(f"/api/pessoas/{ANA}/bonus", json={"tokens": 1_000, "month": "2026-11"})
    assert bonus.status_code == 403

    _desativar(client, LUCIA)
    setores = como(client, ADMIN).get("/api/pessoas").json()["setores_sem_gestor"]
    assert setores == [{"slug": "financeiro", "nome": "Financeiro"}, {"slug": "rh", "nome": "RH"}]


# ---------------------------------------------------------------- critério 26


def test_promoting_in_a_sector_with_an_active_manager_is_refused(client, db):
    response = _mudar(client, BRUNO, perfil="gestor")
    assert response.status_code == 422
    assert response.json()["detail"] == "O setor Financeiro já tem gestor: Helena Prado."
    assert response.json()["campo"] == "perfil"
    assert _pessoa(db, BRUNO)["role"] == "colaborador"


def test_promoting_where_the_manager_is_deactivated_is_accepted(client, db):
    _desativar(client, HELENA)
    pessoa = _ok(_mudar(client, BRUNO, perfil="gestor"))
    assert (pessoa["perfil"], pessoa["setor_slug"]) == ("gestor", "financeiro")


def test_creating_a_manager_where_there_is_one_is_refused(client, db):
    antes = len(_rows(db, "SELECT id FROM users"))
    response = _criar(client, nome="Marcos Teles", email="marcos@empresa.ficticia", perfil="gestor", setor="rh")
    assert response.status_code == 422
    assert response.json() == {"detail": "O setor RH já tem gestor: Lúcia Mendes.", "campo": "perfil"}
    assert len(_rows(db, "SELECT id FROM users")) == antes


def test_two_promotions_at_the_same_time_to_the_same_empty_sector_accept_one(client, db):
    _desativar(client, HELENA)
    store = _store(client)
    barreira = threading.Barrier(2)
    resultados = []

    def promover(email):
        barreira.wait()
        try:
            store.update_person(email, {}, {"perfil": "gestor"})
            resultados.append(("aceito", email))
        except Exception as exc:  # a recusa da porta 4
            resultados.append(("recusado", getattr(exc, "recusa", {}).get("detail")))

    fios = [threading.Thread(target=promover, args=(email,)) for email in (ANA, BRUNO)]
    for fio in fios:
        fio.start()
    for fio in fios:
        fio.join()

    assert sorted(r[0] for r in resultados) == ["aceito", "recusado"]
    aceito = next(r[1] for r in resultados if r[0] == "aceito")
    recusa = next(r[1] for r in resultados if r[0] == "recusado")
    nome = {ANA: "Ana Lima", BRUNO: "Bruno Dias"}[aceito]
    assert recusa == f"O setor Financeiro já tem gestor: {nome}."
    ativos = _rows(db, "SELECT email FROM users u JOIN sectors s ON s.id = u.sector_id WHERE s.slug = 'financeiro' AND role = 'gestor' AND deactivated_at IS NULL")
    assert ativos == [{"email": aceito}]


# ---------------------------------------------------------------- critério 27


def test_becoming_admin_leaves_the_sector_returns_limit_and_bonus_and_keeps_turns(client, db):
    _cap(client, "financeiro", 50_000)
    assert _limit(client, ANA, 2_000, HELENA).status_code == 200
    assert como(client, HELENA).post(f"/api/pessoas/{ANA}/bonus", json={"tokens": 500, "month": "2026-11"}).status_code == 200
    conv = como(client, ANA).post("/api/conversas").json()["id"]
    assert '"tipo": "resposta"' in client.post(f"/api/conversas/{conv}/turnos", json={"mensagem": "Qual o prazo?"}).text
    eventos = _rows(db, "SELECT id, sector_id FROM usage_events ORDER BY id")

    pessoa = _ok(_mudar(client, ANA, perfil="admin"))
    assert (pessoa["perfil"], pessoa["setor_slug"], pessoa["limite"]) == ("admin", None, None)
    assert pessoa["limite_devolvido"] == 2_500
    assert _rows(db, "SELECT COUNT(*) AS n FROM user_month_bonuses WHERE user_id = (SELECT id FROM users WHERE email = ?)", (ANA,))[0]["n"] == 0
    assert _rows(db, "SELECT id, sector_id FROM usage_events ORDER BY id") == eventos

    # As conversas continuam com a gestora do setor em que nasceram.
    assert como(client, HELENA).get(f"/api/equipe/conversas/{conv}").status_code == 200
    # O chat recusa como recusa o administrador de hoje.
    recusa_de_hoje = como(client, ADMIN).post("/api/conversas")
    recusa = como(client, ANA).post("/api/conversas")
    assert recusa.status_code == recusa_de_hoje.status_code == 403
    assert recusa.json() == recusa_de_hoje.json()
    assert como(client, ANA).get("/api/sessao").json()["pessoa"]["inicio"] == como(client, ADMIN).get("/api/sessao").json()["pessoa"]["inicio"]


# ---------------------------------------------------------------- critério 28


def test_leaving_admin_needs_a_sector_and_arrives_without_limit(client, db):
    _segundo_admin(client)
    sem_setor = _mudar(client, OUTRA_ADMIN, perfil="colaborador")
    assert sem_setor.status_code == 422 and sem_setor.json()["campo"] == "setor"
    assert _pessoa(db, OUTRA_ADMIN)["role"] == "admin"

    pessoa = _ok(_mudar(client, OUTRA_ADMIN, perfil="colaborador", setor="juridico"))
    assert (pessoa["perfil"], pessoa["setor_slug"], pessoa["limite"]) == ("colaborador", "juridico", None)


def test_an_admin_can_demote_themselves_and_the_next_request_is_the_new_role(client):
    _segundo_admin(client)
    _ok(_mudar(client, ADMIN, perfil="colaborador", setor="rh"))
    # Mesma sessão, pedido seguinte: já como colaborador.
    assert client.get("/api/pessoas").status_code == 403
    assert client.get("/api/sessao").json()["pessoa"]["perfil"] == "colaborador"


def test_the_last_active_admin_does_not_leave(client, db):
    _segundo_admin(client)
    _desativar(client, OUTRA_ADMIN)
    response = _mudar(client, ADMIN, perfil="gestor", setor="rh")
    assert response.status_code == 422
    assert response.json() == {"detail": ULTIMO_ADMIN, "campo": "perfil"}
    assert _pessoa(db, ADMIN)["role"] == "admin"


# ---------------------------------------------------------------- critério 29


def test_profile_and_sector_together_are_all_or_nothing(client, db):
    _cap(client, "financeiro", 50_000)
    assert _limit(client, ANA, 2_000, HELENA).status_code == 200
    recusa = _mudar(client, ANA, perfil="gestor", setor="juridico")
    assert recusa.status_code == 422 and recusa.json()["campo"] == "perfil"
    assert _pessoa(db, ANA) == {"role": "colaborador", "slug": "financeiro", "monthly_limit_tokens": 2_000}

    _desativar(client, LUCIA)
    pessoa = _ok(_mudar(client, ANA, perfil="gestor", setor="rh"))
    assert (pessoa["perfil"], pessoa["setor_slug"], pessoa["limite"], pessoa["limite_devolvido"]) == ("gestor", "rh", None, 2_000)


# ---------------------------------------------------------------- critério 30


def test_the_sessions_of_someone_whose_role_changed_go_on_with_the_new_role(client):
    helena = TestClient(client.app)
    como(helena, HELENA)
    assert helena.get("/api/equipe").status_code == 200

    _ok(_mudar(client, HELENA, perfil="colaborador"))
    assert helena.get("/api/sessao").status_code == 200
    assert helena.get("/api/sessao").json()["pessoa"]["perfil"] == "colaborador"
    assert helena.get("/api/equipe").status_code == 403


def test_the_swap_shortcut_follows_the_current_role_of_who_logged_in(tmp_path, monkeypatch):
    monkeypatch.setenv("SWITCH_DEMO", "1")
    app = create_app(db_path=tmp_path / "demo.db", gateway=Gateway(), api_key="k")
    admin = TestClient(app)
    outra = TestClient(app)
    _segundo_admin(admin)
    como(outra, OUTRA_ADMIN)
    assert outra.post("/api/trocar", json={"email": ANA}).status_code == 200

    _ok(_mudar(admin, OUTRA_ADMIN, perfil="colaborador", setor="rh"))
    # A sessão aberta pelo atalho segue quem entrou: agora colaboradora, ela não troca mais.
    response = outra.post("/api/trocar", json={"email": BRUNO})
    assert response.status_code == 403
    assert response.json()["detail"] == "Só quem entrou como administrador troca de pessoa."


# ---------------------------------------------------------------- critério 31


def test_the_profile_preview_says_each_consequence_and_writes_nothing(client, db):
    _cap(client, "financeiro", 50_000)
    assert _limit(client, HELENA, 4_000, HELENA).status_code == 200
    antes = _rows(db, "SELECT * FROM users ORDER BY id")
    response = como(client, ADMIN).get(f"/api/pessoas/{HELENA}/mudanca", params={"perfil": "colaborador"})
    assert response.status_code == 200, response.text
    previa = response.json()
    assert previa["permitida"] is True and previa["recusa"] is None
    texto = " ".join(previa["consequencias"])
    assert "Equipe" in texto and "Limites" in texto
    assert "O Financeiro fica sem gestor até outro ser nomeado." in previa["consequencias"]
    # Revisão da R3c, P4: o setor fica sem gestor, então as conversas novas vão para o próximo.
    assert "As conversas novas vão para o próximo gestor do Financeiro." in previa["consequencias"]
    assert _rows(db, "SELECT * FROM users ORDER BY id") == antes

    admin = _ok(como(client, ADMIN).get(f"/api/pessoas/{BRUNO}/mudanca", params={"perfil": "admin"}))
    assert admin["permitida"] is True
    assert any("chat" in frase.lower() for frase in admin["consequencias"])


def test_the_profile_preview_refuses_a_second_manager(client):
    previa = _ok(como(client, ADMIN).get(f"/api/pessoas/{BRUNO}/mudanca", params={"perfil": "gestor"}))
    assert previa["permitida"] is False
    assert previa["recusa"] == {"detail": "O setor Financeiro já tem gestor: Helena Prado.", "campo": "perfil"}


# ---------------------------------------------------------------- produto de exemplo: só leitura


def test_the_example_product_refuses_profile_sector_and_creation_with_403(tmp_path, monkeypatch):
    monkeypatch.setenv("SWITCH_EXEMPLO", "1")
    app = create_app(db_path=tmp_path / "exemplo.db", gateway=Gateway(), api_key="k")
    exemplo = TestClient(app)
    store = app.state.store
    admin = next(row for row in store.people()[0] if row["role"] == "admin" and row["deactivated_at"] is None)
    alvo = next(row for row in store.people()[0] if row["role"] == "colaborador" and row["deactivated_at"] is None)
    como(exemplo, admin["email"])
    antes = store.user_by_email(alvo["email"])
    for corpo in ({"perfil": "gestor"}, {"setor": "rh"}, {"perfil": "admin"}):
        response = exemplo.put(f"/api/pessoas/{alvo['email']}", json=corpo)
        assert response.status_code == 403, corpo
        assert response.json()["detail"] == SO_LEITURA
    assert store.user_by_email(alvo["email"]) == antes
