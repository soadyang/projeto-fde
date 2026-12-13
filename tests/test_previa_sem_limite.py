"""Quem não tem limite e tem bônus futuro (rodada `previa-sem-limite`, A1; AD-084).

Sem limite, o bônus não ocupa a reserva do setor (`month_distributed` pula limite nulo): apagá-lo na
mudança de setor não muda a reserva. A prévia diz "nada volta", sem a frase do bônus futuro, e a resposta
traz `bonus_futuro_devolvido` 0. Com limite, a reserva cresce pelo limite e pelo bônus, e a frase fica.

Dados sintéticos, banco temporário. O relógio da suíte está em 30/11/2026: 2026-12 é mês seguinte.
"""

from tests.sessao import como
from tests.test_bonus_mudanca_setor import (  # noqa: F401 - `client` é a fixture
    ADMIN,
    BRUNO,
    HELENA,
    SEGUINTE,
    _bonus,
    _cap,
    _limit,
    _ok,
    _previa,
    _setor,
    client,
)

NADA_VOLTA = "Bruno Dias não tinha limite definido no Financeiro: nada volta para a reserva."
FUTURO = "O bônus de 400 tokens de meses seguintes também volta para a reserva do Financeiro."


def _reserva(client, month):
    return _setor(client, "financeiro", month, HELENA)["reserve_tokens"]


def _bruno_com_bonus_futuro(client, limite):
    _cap(client, "financeiro", 10_000)
    _ok(_limit(client, BRUNO, 1_000, HELENA))
    _bonus(client, BRUNO, 400, SEGUINTE)
    if limite is None:
        _ok(_limit(client, BRUNO, None, HELENA))


def test_without_a_limit_the_later_bonus_does_not_hold_the_reserve_so_nothing_returns(client):
    _bruno_com_bonus_futuro(client, None)
    antes = _reserva(client, SEGUINTE)
    frases = _previa(client, BRUNO, "juridico")
    assert NADA_VOLTA in frases
    assert not any("meses seguintes" in frase for frase in frases)
    pessoa = _ok(como(client, ADMIN).put(f"/api/pessoas/{BRUNO}", json={"setor": "juridico"}))
    assert pessoa["limite_devolvido"] == 0
    assert pessoa["bonus_futuro_devolvido"] == 0
    assert _reserva(client, SEGUINTE) == antes


def test_with_a_limit_the_later_bonus_returns_to_the_reserve(client):
    _bruno_com_bonus_futuro(client, 1_000)
    antes = _reserva(client, SEGUINTE)
    assert FUTURO in _previa(client, BRUNO, "juridico")
    pessoa = _ok(como(client, ADMIN).put(f"/api/pessoas/{BRUNO}", json={"setor": "juridico"}))
    assert pessoa["bonus_futuro_devolvido"] == 400
    assert _reserva(client, SEGUINTE) == antes + 1_000 + 400


def test_without_a_limit_and_without_a_later_bonus_nothing_returns(client):
    frases = _previa(client, BRUNO, "juridico")
    assert NADA_VOLTA in frases
    assert not any("meses seguintes" in frase for frase in frases)
