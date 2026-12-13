"""Pendências antes da tag, S2: o bônus de meses seguintes que volta na mudança de setor (critérios 8 a 12).

Dados sintéticos, banco temporário. O relógio da suíte está em 30/11/2026: o mês corrente é 2026-11,
2026-10 é mês passado e 2026-12 e 2027-01 são meses seguintes.
"""

import re

from switch.mudanca import decidir
from tests.sessao import como
from tests.test_bonus_mudanca_setor import (  # noqa: F401 - `client` é a fixture
    ADMIN,
    BRUNO,
    CORRENTE,
    DEPOIS,
    HELENA,
    PASSADO,
    SEGUINTE,
    _bonus,
    _cap,
    _limit,
    _linhas,
    _ok,
    _previa,
    client,
)


def _put(client, email, body):
    return _ok(como(client, ADMIN).put(f"/api/pessoas/{email}", json=body))


def _bruno_com_limite(client, limite=1_000):
    _cap(client, "financeiro", 10_000)
    _ok(_limit(client, BRUNO, limite, HELENA))


def _futuro_da_previa(frases):
    """O número da frase "O bônus de N tokens de meses seguintes ..." da prévia, ou 0 sem ela."""
    for frase in frases:
        achado = re.match(r"O bônus de ([\d.]+) tokens de meses seguintes", frase)
        if achado:
            return int(achado.group(1).replace(".", ""))
    return 0


# ---------------------------------------------------------------- critério 8


def test_moving_sector_returns_the_later_bonus_beside_the_returned_limit(client):
    _bruno_com_limite(client)
    _bonus(client, BRUNO, 500, CORRENTE)
    _bonus(client, BRUNO, 500, SEGUINTE)
    previa = _futuro_da_previa(_previa(client, BRUNO, "juridico"))
    pessoa = _put(client, BRUNO, {"setor": "juridico"})
    assert pessoa["limite_devolvido"] == 1_500
    assert pessoa["bonus_futuro_devolvido"] == 500 == previa


def test_the_later_bonus_of_two_months_is_summed(client):
    _bruno_com_limite(client)
    _bonus(client, BRUNO, 300, SEGUINTE)
    _bonus(client, BRUNO, 200, DEPOIS)
    previa = _futuro_da_previa(_previa(client, BRUNO, "juridico"))
    pessoa = _put(client, BRUNO, {"setor": "juridico"})
    assert pessoa["limite_devolvido"] == 1_000
    assert pessoa["bonus_futuro_devolvido"] == 500 == previa


def test_a_past_bonus_only_returns_no_later_bonus(client):
    _bruno_com_limite(client)
    _bonus(client, BRUNO, 500, PASSADO)
    pessoa = _put(client, BRUNO, {"setor": "juridico"})
    assert pessoa["limite_devolvido"] == 1_000
    assert pessoa["bonus_futuro_devolvido"] == 0


# ---------------------------------------------------------------- critério 9


def test_changing_only_the_role_returns_zero_later_bonus_and_keeps_the_rows(client):
    _bruno_com_limite(client)
    for month in (PASSADO, CORRENTE, SEGUINTE, DEPOIS):
        _bonus(client, BRUNO, 500, month)
    _ok(como(client, ADMIN).post(f"/api/pessoas/{HELENA}/desativar"))
    pessoa = _put(client, BRUNO, {"perfil": "gestor"})
    assert pessoa["limite_devolvido"] == 0
    assert pessoa["bonus_futuro_devolvido"] == 0
    assert _linhas(client, BRUNO) == [PASSADO, CORRENTE, SEGUINTE, DEPOIS]


# ---------------------------------------------------------------- critério 10


def test_without_a_sector_or_role_change_neither_key_comes(client):
    _bruno_com_limite(client)
    _bonus(client, BRUNO, 500, SEGUINTE)
    pessoa = _put(client, BRUNO, {"nome": "Bruno Sintético"})
    assert "limite_devolvido" not in pessoa
    assert "bonus_futuro_devolvido" not in pessoa
    pessoa = _put(client, BRUNO, {"setor": "financeiro"})
    assert "limite_devolvido" not in pessoa
    assert "bonus_futuro_devolvido" not in pessoa


# ---------------------------------------------------------------- critério 11, mudado pela AD-084


def test_without_a_limit_no_later_bonus_returns(client):
    # Sem limite, o bônus não ocupa a reserva: nada volta (rodada `previa-sem-limite`, A1).
    _bruno_com_limite(client)
    _bonus(client, BRUNO, 400, SEGUINTE)
    _ok(_limit(client, BRUNO, None, HELENA))
    previa = _futuro_da_previa(_previa(client, BRUNO, "juridico"))
    pessoa = _put(client, BRUNO, {"setor": "juridico"})
    assert pessoa["limite_devolvido"] == 0
    assert pessoa["bonus_futuro_devolvido"] == 0 == previa


# ---------------------------------------------------------------- critério 12


def test_deactivating_keeps_its_body_without_the_new_key(client):
    _bruno_com_limite(client)
    _bonus(client, BRUNO, 500, SEGUINTE)
    pessoa = _ok(como(client, ADMIN).post(f"/api/pessoas/{BRUNO}/desativar"))
    assert pessoa["limite_devolvido"] == 1_000
    assert "bonus_futuro_devolvido" not in pessoa


# ---------------------------------------------------------------- `decidir`, unidade


_SETORES = {"financeiro": {"id": 1, "name": "Financeiro"}, "juridico": {"id": 2, "name": "Jurídico"}}


def _pessoa(**extra):
    pessoa = {
        "id": 9,
        "name": "Bruno",
        "role": "colaborador",
        "sector_id": 1,
        "sector_name": "Financeiro",
        "monthly_limit_tokens": 1_000,
        "deactivated_at": None,
    }
    pessoa.update(extra)
    return pessoa


def _decide(pedido, pessoa=None, bonus_futuro=700):
    return decidir(
        pessoa or _pessoa(),
        pedido,
        setores=_SETORES,
        gestor_de={},
        bonus_mes=100,
        admins_ativos=1,
        bonus_futuro=bonus_futuro,
    )


def test_decidir_returns_the_later_bonus_only_when_the_sector_changes():
    assert _decide({"setor": "juridico"}).devolve_futuro == 700
    assert _decide({"setor": "juridico"}).devolve == 1_100
    assert _decide({"setor": "juridico"}, _pessoa(monthly_limit_tokens=None)).devolve_futuro == 0
    assert _decide({"perfil": "gestor"}).devolve_futuro == 0
    assert _decide({"setor": "financeiro"}).devolve_futuro == 0
