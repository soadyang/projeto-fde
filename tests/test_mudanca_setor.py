"""R3c, S1: o administrador muda uma pessoa de setor (critérios 1 a 9).

Dados sintéticos, banco temporário. O relógio da suíte está em 30/11/2026: o mês corrente é 2026-11.
"""

import sqlite3
from datetime import datetime, timedelta, timezone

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
TZ = timezone(timedelta(hours=-3))
NOV = datetime(2026, 11, 10, 12, tzinfo=TZ)
DEZ = datetime(2026, 12, 2, 12, tzinfo=TZ)


class Gateway:
    def complete(self, model_id, messages):  # pragma: no cover - mudar de setor não chama modelo
        raise AssertionError("não chama modelo")


@pytest.fixture
def db(tmp_path):
    return tmp_path / "switch.db"


@pytest.fixture
def client(db):
    return TestClient(create_app(db_path=db, gateway=Gateway(), api_key="k"))


def _store(client):
    return client.app.state.store


def _cap(client, slug, tokens):
    assert como(client, ADMIN).put(f"/api/setores/{slug}/teto", json={"monthly_cap_tokens": tokens}).status_code == 200


def _limit(client, email, tokens, actor):
    response = como(client, actor).put(f"/api/pessoas/{email}/limite", json={"monthly_limit_tokens": tokens})
    assert response.status_code == 200, response.text
    return response


def _bonus(client, email, tokens, actor):
    response = como(client, actor).post(f"/api/pessoas/{email}/bonus", json={"tokens": tokens, "month": "2026-11"})
    assert response.status_code == 200, response.text


def _turn(client, email, slug, *, tokens=100, route="simples", at=NOV):
    store = _store(client)
    store.add_event(
        user_id=store.user_by_email(email)["id"],
        sector_id=store.sector_by_slug(slug)["id"],
        event_type="turn",
        route=route,
        route_reason="sintético",
        model_id="local-qwen",
        prompt_tokens=tokens,
        completion_tokens=0,
        cost_usd=tokens / 1_000_000,
        at=at,
    )


def _mudar(client, email, **body):
    return como(client, ADMIN).put(f"/api/pessoas/{email}", json=body)


def _uso(client, actor=ADMIN, month="2026-11"):
    response = como(client, actor).get("/api/uso", params={"month": month})
    assert response.status_code == 200, response.text
    return {sector["slug"]: sector for sector in response.json()["sectors"]}


def _pessoa(sector, email):
    found = [person for person in sector["people"] if person["email"] == email]
    return found[0] if found else None


def _rows(db, sql, args=()):
    con = sqlite3.connect(db)
    try:
        return con.execute(sql, args).fetchall()
    finally:
        con.close()


# ---------------------------------------------------------------- critério 1


def test_moving_returns_limit_plus_month_bonus_to_the_old_reserve(client, db):
    _cap(client, "financeiro", 50_000)
    _limit(client, BRUNO, 6_200, HELENA)
    _bonus(client, BRUNO, 1_000, HELENA)
    antes = _uso(client)["financeiro"]["reserve_tokens"]

    response = _mudar(client, BRUNO, setor="juridico")

    assert response.status_code == 200, response.text
    body = response.json()
    assert (body["setor"], body["setor_slug"], body["limite"]) == ("Jurídico", "juridico", None)
    assert body["limite_devolvido"] == 7_200
    assert _uso(client)["financeiro"]["reserve_tokens"] == antes + 7_200
    # Porta 3: o bônus do mês sai de `user_month_bonuses`.
    assert _rows(db, "SELECT COUNT(*) FROM user_month_bonuses WHERE month_key = '2026-11'") == [(0,)]


def test_moving_a_person_without_limit_returns_zero(client):
    response = _mudar(client, ANA, setor="juridico")
    assert response.status_code == 200
    assert response.json()["limite_devolvido"] == 0


def test_the_same_sector_changes_nothing(client, db):
    _cap(client, "financeiro", 50_000)
    _limit(client, BRUNO, 6_200, HELENA)
    _bonus(client, BRUNO, 1_000, HELENA)

    response = _mudar(client, BRUNO, setor="financeiro")

    assert response.status_code == 200
    assert response.json()["limite"] == 6_200
    assert "limite_devolvido" not in response.json()
    assert _rows(db, "SELECT COUNT(*) FROM user_month_bonuses") == [(1,)]


def test_a_sector_that_does_not_exist_is_refused_on_the_field(client):
    response = _mudar(client, ANA, setor="marketing")
    assert response.status_code == 422
    assert response.json() == {"detail": "Este setor não existe.", "campo": "setor"}
    assert _store(client).user_by_email(ANA)["sector_slug"] == "financeiro"


def test_only_the_admin_moves_a_person(client):
    for actor in (HELENA, ANA):
        response = como(client, actor).put(f"/api/pessoas/{ANA}", json={"setor": "juridico"})
        assert response.status_code == 403
    assert _store(client).user_by_email(ANA)["sector_slug"] == "financeiro"


# ---------------------------------------------------------------- critério 2


def test_the_new_limit_comes_without_the_old_bonus_and_coming_back_brings_nothing(client):
    _cap(client, "financeiro", 50_000)
    _cap(client, "juridico", 50_000)
    _limit(client, BRUNO, 6_200, HELENA)
    _bonus(client, BRUNO, 1_000, HELENA)

    assert _mudar(client, BRUNO, setor="juridico").status_code == 200
    _limit(client, BRUNO, 3_000, IGOR)
    assert como(client, BRUNO).get("/api/conta").json()["limite"] == 3_000

    voltou = _mudar(client, BRUNO, setor="financeiro")
    assert voltou.json()["limite"] is None
    assert como(client, BRUNO).get("/api/conta").json()["limite"] is None


# ---------------------------------------------------------------- critério 3


def test_the_month_strong_spend_follows_the_person(client):
    _cap(client, "juridico", 50_000)
    _turn(client, ANA, "financeiro", tokens=1_906, route="forte")
    assert _mudar(client, ANA, setor="juridico").status_code == 200

    _limit(client, ANA, 5_000, IGOR)
    conta = como(client, ANA).get("/api/conta").json()
    assert (conta["gasto"], conta["limite"], conta["percentual"], conta["faixa"]) == (1_906, 5_000, 38, "baixa")
    # O gestor novo vê a mesma barra, contada nos dois setores.
    linha = _pessoa(_uso(client, IGOR)["juridico"], ANA)
    assert (linha["spent_strong_tokens"], linha["percent"]) == (1_906, 38)

    _limit(client, ANA, 1_500, IGOR)
    assert como(client, ANA).get("/api/conta").json()["estado"] == "bloqueio"
    assert _pessoa(_uso(client, IGOR)["juridico"], ANA)["state"] == "bloqueado"


# ---------------------------------------------------------------- critério 4


def test_recorded_turns_stay_in_the_old_sector(client):
    for _ in range(3):
        _turn(client, ANA, "financeiro", tokens=200, route="simples")
    _turn(client, ANA, "financeiro", tokens=500, route="forte")
    antes = _uso(client)["financeiro"]
    registros_antes = como(client, HELENA).get("/api/registros", params={"month": "2026-11"}).json()

    assert _mudar(client, ANA, setor="juridico").status_code == 200

    depois = _uso(client)["financeiro"]
    for key in ("tokens", "cost_usd", "turns"):
        assert depois[key] == antes[key]
    registros_depois = como(client, HELENA).get("/api/registros", params={"month": "2026-11"}).json()
    assert registros_depois["summary"] == registros_antes["summary"]
    assert [e["id"] for e in registros_depois["events"]] == [e["id"] for e in registros_antes["events"]]


# ---------------------------------------------------------------- critério 5


def test_uso_lists_who_moved_in_both_sectors_and_the_people_add_up(client):
    _cap(client, "juridico", 50_000)
    for _ in range(5):
        _turn(client, ANA, "financeiro", tokens=300)
    _turn(client, BRUNO, "financeiro", tokens=50, route="forte")
    assert _mudar(client, ANA, setor="juridico").status_code == 200
    _limit(client, ANA, 4_000, IGOR)
    for _ in range(2):
        _turn(client, ANA, "juridico", tokens=120)

    for actor in (ADMIN, None):
        sectors = _uso(client) if actor else {**_uso(client, HELENA), **_uso(client, IGOR)}
        antiga = _pessoa(sectors["financeiro"], ANA)
        assert antiga["mudou_de_setor"] is True
        assert sum(antiga["turns"].values()) == 5
        assert (antiga["effective_limit_tokens"], antiga["percent"], antiga["faixa"]) == (None, None, None)
        nova = _pessoa(sectors["juridico"], ANA)
        assert nova["mudou_de_setor"] is False
        assert sum(nova["turns"].values()) == 2
        assert nova["effective_limit_tokens"] == 4_000
        for slug in ("financeiro", "juridico"):
            sector = sectors[slug]
            assert sum(p["tokens"] for p in sector["people"]) == sector["tokens"]
            assert sum(float(p["cost_usd"]) for p in sector["people"]) == pytest.approx(float(sector["cost_usd"]))
            for route in ("numero", "simples", "forte"):
                assert sum(p["turns"][route] for p in sector["people"]) == sector["turns"][route]


def test_the_person_who_moved_sees_the_whole_month_in_uso_registros_ranking_and_home(client):
    # Revisão da R3c, P1: o próprio "Uso" da pessoa que mudou bate com Registros, Ranking e Início.
    _cap(client, "juridico", 50_000)
    for _ in range(2):
        _turn(client, ANA, "financeiro", tokens=52)
    assert _mudar(client, ANA, setor="juridico").status_code == 200
    _limit(client, ANA, 4_000, IGOR)
    for _ in range(2):
        _turn(client, ANA, "juridico", tokens=52)

    uso = como(client, ANA).get("/api/uso", params={"month": "2026-11"}).json()
    pessoa = uso["person"]
    assert sum(pessoa["turns"].values()) == 4
    assert pessoa["tokens"] == 208
    assert float(pessoa["cost_usd"]) == pytest.approx(208 / 1_000_000)
    assert pessoa["effective_limit_tokens"] == 4_000
    assert len([e for e in uso["events"] if e["event_type"] == "turn"]) == 4

    registros = como(client, ANA).get("/api/registros", params={"month": "2026-11"}).json()
    assert len([e for e in registros["events"] if e["event_type"] == "turn"]) == 4
    ranking = como(client, ANA).get("/api/uso/ranking", params={"month": "2026-11"}).json()
    assert [linha["total"] for linha in ranking["linhas"]] == [4]


def test_next_month_the_person_is_only_in_the_new_sector(client):
    _turn(client, ANA, "financeiro", tokens=300)
    assert _mudar(client, ANA, setor="juridico").status_code == 200
    _turn(client, ANA, "juridico", tokens=100, at=DEZ)
    december = _uso(client, month="2026-12")
    assert _pessoa(december["financeiro"], ANA) is None
    assert _pessoa(december["juridico"], ANA)["mudou_de_setor"] is False


def test_the_moved_person_does_not_get_a_limit_row_in_the_old_manager_home(client):
    _turn(client, ANA, "financeiro", tokens=300)
    assert _mudar(client, ANA, setor="juridico").status_code == 200
    inicio = como(client, HELENA).get("/api/inicio").json()
    nomes = [p["email"] for p in inicio["setor"]["sem_limite"]]
    assert ANA not in nomes
    assert BRUNO in nomes


# ---------------------------------------------------------------- critério 6


def test_indicators_count_a_person_with_turns_in_two_sectors_once(client):
    _turn(client, ANA, "financeiro", tokens=1_000)
    assert _mudar(client, ANA, setor="juridico").status_code == 200
    _turn(client, ANA, "juridico", tokens=500)

    painel = como(client, ADMIN).get("/api/indicadores", params={"month": "2026-11"}).json()
    cards = {card["id"]: card for card in painel["indicadores"]}
    ativas = cards["pessoas_ativas"]
    assert ativas["ativas"] == 1
    assert ativas["total"] == 7  # as sete pessoas com chat, cada uma uma vez
    pessoas = [p for p in cards["custo_pessoa"]["pessoas"] if p["email"] == ANA]
    assert len(pessoas) == 1
    assert pessoas[0]["cost_usd"] == "0.001500"


# ---------------------------------------------------------------- critério 7


def test_a_manager_cannot_move_to_a_sector_that_has_one(client):
    response = _mudar(client, HELENA, setor="juridico")
    assert response.status_code == 422
    assert response.json() == {"detail": "O setor Jurídico já tem gestor: Igor Bastos.", "campo": "perfil"}
    assert _store(client).user_by_email(HELENA)["sector_slug"] == "financeiro"


def test_a_manager_moves_to_a_sector_whose_manager_is_deactivated_and_old_limits_stay(client):
    _cap(client, "financeiro", 50_000)
    _limit(client, BRUNO, 6_200, HELENA)
    assert como(client, ADMIN).post(f"/api/pessoas/{LUCIA}/desativar").status_code == 200

    response = _mudar(client, HELENA, setor="rh")

    assert response.status_code == 200, response.text
    assert response.json()["setor_slug"] == "rh"
    assert como(client, BRUNO).get("/api/conta").json()["limite"] == 6_200


# ---------------------------------------------------------------- critério 8


def test_a_deactivated_person_does_not_move_but_keeps_name_and_title_editable(client):
    assert como(client, ADMIN).post(f"/api/pessoas/{ANA}/desativar").status_code == 200
    response = _mudar(client, ANA, setor="juridico")
    assert response.status_code == 422
    assert response.json() == {"detail": "Pessoa desativada não muda de setor nem de perfil.", "campo": "setor"}
    assert _mudar(client, ANA, nome="Ana Lima Souza", cargo="Analista").status_code == 200


def test_a_refused_move_writes_nothing_else_from_the_request(client):
    response = _mudar(client, HELENA, nome="Outro Nome", setor="juridico")
    assert response.status_code == 422
    assert _store(client).user_by_email(HELENA)["name"] == "Helena Prado"


# ---------------------------------------------------------------- critério 9


def test_the_preview_says_each_consequence_and_writes_nothing(client, db):
    _cap(client, "financeiro", 50_000)
    _limit(client, ANA, 20_000, HELENA)
    users_before = _rows(db, "SELECT * FROM users ORDER BY id")

    response = como(client, ADMIN).get(f"/api/pessoas/{ANA}/mudanca", params={"setor": "juridico"})

    assert response.status_code == 200
    body = response.json()
    assert body["permitida"] is True
    assert body["recusa"] is None
    assert body["consequencias"] == [
        "O limite de 20.000 tokens volta para a reserva do Financeiro.",
        "Ana Lima chega ao Jurídico sem limite definido, até o gestor de lá definir um.",
        "Os turnos deste mês ficam no uso e no custo do Financeiro.",
        "As conversas que Ana Lima criou no Financeiro continuam com o gestor do Financeiro e ficam só para leitura para Ana Lima.",
        "As conversas novas vão para o gestor do Jurídico.",
    ]
    assert _rows(db, "SELECT * FROM users ORDER BY id") == users_before


def test_the_preview_refuses_a_manager_to_a_sector_with_a_manager(client):
    body = como(client, ADMIN).get(f"/api/pessoas/{HELENA}/mudanca", params={"setor": "juridico"}).json()
    assert body["permitida"] is False
    assert body["recusa"] == {"detail": "O setor Jurídico já tem gestor: Igor Bastos.", "campo": "perfil"}
    assert body["consequencias"] == []


def test_the_preview_and_the_save_refuse_the_same_way(client):
    previa = como(client, ADMIN).get(f"/api/pessoas/{HELENA}/mudanca", params={"setor": "juridico"}).json()
    salvo = _mudar(client, HELENA, setor="juridico").json()
    assert salvo == previa["recusa"]


def test_the_preview_is_only_for_the_admin_and_needs_a_change(client):
    assert client.get(f"/api/pessoas/{ANA}/mudanca", params={"setor": "juridico"}).status_code == 401
    assert como(client, HELENA).get(f"/api/pessoas/{ANA}/mudanca", params={"setor": "juridico"}).status_code == 403
    assert como(client, ADMIN).get("/api/pessoas/ninguem@empresa.ficticia/mudanca", params={"setor": "rh"}).status_code == 404
    assert como(client, ADMIN).get(f"/api/pessoas/{ANA}/mudanca").status_code == 422
