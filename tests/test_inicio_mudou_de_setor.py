"""Validação externa, S3: o Início de quem mudou de setor conta o mês inteiro (critérios 10 a 13; AD-081).

Dados sintéticos, banco temporário. O relógio da suíte está em 30/11/2026: o mês corrente é 2026-11.
"""

from tests.sessao import como
from tests.test_inicio import (  # noqa: F401 - fixtures e ajudantes do Início
    ADMIN,
    ANA,
    HELENA,
    LUCIA,
    NOVEMBRO,
    _env,
    _event,
    _inicio,
    client,
)

from datetime import datetime


def _mover(client, email, setor):
    response = como(client, ADMIN).put(f"/api/pessoas/{email}", json={"setor": setor})
    assert response.status_code == 200, response.text


def _helena_no_rh(client):
    assert como(client, ADMIN).post(f"/api/pessoas/{LUCIA}/desativar").status_code == 200
    _mover(client, HELENA, "rh")


def _com_total(turns):
    return {**turns, "total": sum(turns.values())}


def test_a_moved_manager_sees_the_turn_made_in_the_old_sector(client):
    _event(client, HELENA, route="simples", tokens=100)
    _helena_no_rh(client)
    data = _inicio(client, HELENA)
    assert data["turnos"] == {"numero": 0, "simples": 1, "forte": 0, "total": 1}
    assert data["vazio"] is False


def test_turns_before_and_after_the_move_add_up(client):
    _event(client, HELENA, route="simples", tokens=100)
    _helena_no_rh(client)
    _event(client, HELENA, route="forte", tokens=100)
    _event(client, HELENA, route="numero", tokens=100)
    data = _inicio(client, HELENA)
    assert data["turnos"] == {"numero": 1, "simples": 1, "forte": 1, "total": 3}


def test_blocked_others_and_last_month_still_do_not_count_for_the_moved_manager(client):
    _event(client, HELENA, route="simples", tokens=100)
    _event(client, HELENA, "blocked_by_limit")
    _event(client, HELENA, "attachment_rejected")
    _event(client, ANA, route="forte", tokens=100)
    _event(client, HELENA, route="forte", tokens=100, at=datetime(2026, 10, 20, 12, tzinfo=NOVEMBRO.tzinfo))
    _helena_no_rh(client)
    assert _inicio(client, HELENA)["turnos"]["total"] == 1


def test_turnos_equal_the_month_in_conta_for_every_case(client):
    _event(client, ANA, route="numero", tokens=100)
    _event(client, HELENA, route="simples", tokens=100)
    _helena_no_rh(client)
    _event(client, HELENA, route="forte", tokens=100)
    _mover(client, ANA, "juridico")
    _event(client, ANA, route="simples", tokens=100)
    for email in (ANA, HELENA):
        data = _inicio(client, email)
        assert data["turnos"] == _com_total(data["conta"]["mes"]["turns"]), email


def test_the_moved_manager_still_gets_the_current_sector_block(client):
    _event(client, HELENA, route="simples", tokens=100)
    _helena_no_rh(client)
    setor = _inicio(client, HELENA)["setor"]
    assert setor is not None
    assert setor["slug"] == "rh"


def test_uso_of_the_moved_manager_stays_on_the_current_sector(client):
    _event(client, HELENA, route="simples", tokens=100)
    _helena_no_rh(client)
    uso = como(client, HELENA).get("/api/uso").json()
    assert [s["slug"] for s in uso["sectors"]] == ["rh"]
    assert all(p["turns"]["simples"] == 0 for p in uso["sectors"][0]["people"] if p["email"] == HELENA)

    admin = como(client, ADMIN).get("/api/uso").json()
    financeiro = next(s for s in admin["sectors"] if s["slug"] == "financeiro")
    linha = next(p for p in financeiro["people"] if p["email"] == HELENA)
    assert linha["turns"]["simples"] == 1
    assert linha["mudou_de_setor"] is True
