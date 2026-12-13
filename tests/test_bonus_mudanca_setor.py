"""Validação externa, S4: o bônus fica no setor que o concedeu (critérios 15 a 19; AD-079).

Dados sintéticos, banco temporário. O relógio da suíte está em 30/11/2026: o mês corrente é 2026-11,
2026-10 é mês passado e 2026-12 e 2027-01 são meses seguintes.
"""

import sqlite3

import pytest
from fastapi.testclient import TestClient

from switch.api import create_app
from tests.sessao import como

ADMIN = "admin@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
IGOR = "gestor.juridico@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"
PASSADO, CORRENTE, SEGUINTE, DEPOIS = "2026-10", "2026-11", "2026-12", "2027-01"
FRASE_FUTURO = "O bônus de 1.000 tokens de meses seguintes também volta para a reserva do Financeiro."


class Gateway:
    def complete(self, model_id, messages):  # pragma: no cover - nada aqui chama modelo
        raise AssertionError("o bônus não chama modelo")


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.delenv("SWITCH_USD_BRL", raising=False)
    return TestClient(create_app(db_path=tmp_path / "switch.db", gateway=Gateway(), api_key="k"))


def _ok(response):
    assert response.status_code == 200, response.text
    return response.json()


def _cap(client, slug, tokens):
    _ok(como(client, ADMIN).put(f"/api/setores/{slug}/teto", json={"monthly_cap_tokens": tokens}))


def _limit(client, email, tokens, gestor):
    return como(client, gestor).put(f"/api/pessoas/{email}/limite", json={"monthly_limit_tokens": tokens})


def _bonus(client, email, tokens, month, gestor=HELENA):
    response = como(client, gestor).post(f"/api/pessoas/{email}/bonus", json={"tokens": tokens, "month": month})
    assert response.status_code in (200, 201), response.text


def _mover(client, email, setor):
    return _ok(como(client, ADMIN).put(f"/api/pessoas/{email}", json={"setor": setor}))


def _linhas(client, email):
    con = sqlite3.connect(client.app.state.store.path)
    try:
        return [
            row[0]
            for row in con.execute(
                """
                SELECT b.month_key FROM user_month_bonuses b JOIN users u ON u.id = b.user_id
                WHERE u.email = ? ORDER BY b.month_key
                """,
                (email,),
            )
        ]
    finally:
        con.close()


def _setor(client, slug, month, gestor):
    uso = _ok(como(client, gestor).get("/api/uso", params={"month": month}))
    return next(s for s in uso["sectors"] if s["slug"] == slug)


def _linha(client, slug, month, gestor, email=BRUNO):
    return next(p for p in _setor(client, slug, month, gestor)["people"] if p["email"] == email)


def _bruno_com_bonus_nos_quatro_meses(client):
    _cap(client, "financeiro", 10_000)
    _cap(client, "juridico", 1_000)
    _ok(_limit(client, BRUNO, 1_000, HELENA))
    for month in (PASSADO, CORRENTE, SEGUINTE, DEPOIS):
        _bonus(client, BRUNO, 500, month)


def _account(client, email, month):
    store = client.app.state.store
    return store.account(store.user_by_email(email)["id"], month)


# ---------------------------------------------------------------- critério 15


def test_moving_sector_deletes_the_current_and_later_bonus_and_keeps_the_past_one(client):
    _bruno_com_bonus_nos_quatro_meses(client)
    _mover(client, BRUNO, "juridico")
    assert _linhas(client, BRUNO) == [PASSADO]


# ---------------------------------------------------------------- critério 16


def test_the_limit_adds_only_the_bonus_of_the_current_sector(client):
    _bruno_com_bonus_nos_quatro_meses(client)
    _mover(client, BRUNO, "juridico")
    _ok(_limit(client, BRUNO, 1_000, IGOR))
    for month in (PASSADO, SEGUINTE, DEPOIS):
        assert _account(client, BRUNO, month)["limit"] == 1_000, month
        linha = _linha(client, "juridico", month, IGOR)
        assert (linha["bonus_tokens"], linha["effective_limit_tokens"]) == (0, 1_000), month
    assert _ok(como(client, BRUNO).get("/api/conta"))["limite"] == 1_000


def test_back_in_the_old_sector_the_past_bonus_counts_again_and_the_later_one_is_gone(client):
    _bruno_com_bonus_nos_quatro_meses(client)
    _mover(client, BRUNO, "juridico")
    _mover(client, BRUNO, "financeiro")
    _ok(_limit(client, BRUNO, 2_000, HELENA))
    assert _account(client, BRUNO, PASSADO)["limit"] == 2_500
    assert _account(client, BRUNO, SEGUINTE)["limit"] == 2_000
    assert _account(client, BRUNO, DEPOIS)["limit"] == 2_000
    assert _linha(client, "financeiro", PASSADO, HELENA)["effective_limit_tokens"] == 2_500
    assert _linha(client, "financeiro", DEPOIS, HELENA)["effective_limit_tokens"] == 2_000


# ---------------------------------------------------------------- critério 17


def test_uso_distribution_matches_the_guard_in_every_month(client):
    _bruno_com_bonus_nos_quatro_meses(client)
    _mover(client, BRUNO, "juridico")
    _ok(_limit(client, BRUNO, 1_000, IGOR))
    for month in (PASSADO, SEGUINTE):
        juridico = _setor(client, "juridico", month, IGOR)
        assert (juridico["distributed_tokens"], juridico["reserve_tokens"]) == (1_000, 0), month
    financeiro = _setor(client, "financeiro", SEGUINTE, HELENA)
    assert financeiro["reserve_tokens"] == financeiro["effective_cap_tokens"] - financeiro["distributed_tokens"]
    assert all(p["email"] != BRUNO or p["mudou_de_setor"] for p in financeiro["people"])
    # A guarda de `set_limit` conta o mesmo: com o teto inteiro distribuído, um token a mais é recusado.
    assert _limit(client, BRUNO, 1_001, IGOR).status_code == 422


# ---------------------------------------------------------------- critério 18


def _previa(client, email, setor):
    return _ok(como(client, ADMIN).get(f"/api/pessoas/{email}/mudanca", params={"setor": setor}))["consequencias"]


def test_the_preview_says_the_later_bonus_goes_back_too(client):
    _bruno_com_bonus_nos_quatro_meses(client)
    frases = _previa(client, BRUNO, "juridico")
    assert FRASE_FUTURO in frases
    assert (
        "O limite de 1.000 tokens e o bônus de 500 tokens deste mês voltam para a reserva do Financeiro." in frases
    )


def test_without_later_bonus_the_preview_has_no_new_sentence(client):
    _cap(client, "financeiro", 10_000)
    _ok(_limit(client, BRUNO, 1_000, HELENA))
    _bonus(client, BRUNO, 500, CORRENTE)
    _bonus(client, BRUNO, 500, PASSADO)
    frases = _previa(client, BRUNO, "juridico")
    assert not any("meses seguintes" in frase for frase in frases)
    pessoa = _mover(client, BRUNO, "juridico")
    assert pessoa["limite_devolvido"] == 1_500


# ---------------------------------------------------------------- critério 19


def test_changing_only_the_role_keeps_every_bonus(client):
    _bruno_com_bonus_nos_quatro_meses(client)
    _ok(como(client, ADMIN).post(f"/api/pessoas/{HELENA}/desativar"))
    _ok(como(client, ADMIN).put(f"/api/pessoas/{BRUNO}", json={"perfil": "gestor"}))
    assert _linhas(client, BRUNO) == [PASSADO, CORRENTE, SEGUINTE, DEPOIS]


def test_the_bonus_answer_in_the_new_sector_adds_only_its_own_bonus(client):
    _bruno_com_bonus_nos_quatro_meses(client)
    _cap(client, "juridico", 2_000)
    _mover(client, BRUNO, "juridico")
    _ok(_limit(client, BRUNO, 1_000, IGOR))
    response = como(client, IGOR).post(f"/api/pessoas/{BRUNO}/bonus", json={"tokens": 200, "month": PASSADO})
    assert response.status_code in (200, 201), response.text
    assert response.json()["effective_limit_tokens"] == 1_200
    assert _linha(client, "juridico", PASSADO, IGOR)["effective_limit_tokens"] == 1_200
