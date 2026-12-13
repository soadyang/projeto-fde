"""A prévia de quem não tem limite e tem bônus futuro (rodada `previa-sem-limite`, O1 da `pendencias-pre-tag`).

Dados sintéticos, banco temporário. O relógio da suíte está em 30/11/2026: 2026-12 é mês seguinte.
"""

from tests.test_bonus_mudanca_setor import (  # noqa: F401 - `client` é a fixture
    BRUNO,
    HELENA,
    SEGUINTE,
    _bonus,
    _cap,
    _limit,
    _ok,
    _previa,
    client,
)

NADA_VOLTA = "Bruno Dias não tinha limite definido no Financeiro: nada volta para a reserva."
LIMITE_NAO_VOLTA = "Bruno Dias não tinha limite definido no Financeiro: o limite não volta para a reserva."
FUTURO = "O bônus de 400 tokens de meses seguintes também volta para a reserva do Financeiro."


def test_without_a_limit_and_with_a_later_bonus_the_preview_does_not_say_nothing_returns(client):
    _cap(client, "financeiro", 10_000)
    _ok(_limit(client, BRUNO, 1_000, HELENA))
    _bonus(client, BRUNO, 400, SEGUINTE)
    _ok(_limit(client, BRUNO, None, HELENA))
    frases = _previa(client, BRUNO, "juridico")
    assert NADA_VOLTA not in frases
    assert LIMITE_NAO_VOLTA in frases
    assert frases.index(LIMITE_NAO_VOLTA) + 1 == frases.index(FUTURO)


def test_without_a_limit_and_without_a_later_bonus_nothing_returns(client):
    frases = _previa(client, BRUNO, "juridico")
    assert NADA_VOLTA in frases
    assert LIMITE_NAO_VOLTA not in frases
    assert not any("meses seguintes" in frase for frase in frases)
