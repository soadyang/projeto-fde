"""Plano `pontos-abertos-20261214`, S2: a saída forte perto de 800 e as faixas de volume (critérios 23 e 24).

Na data da suíte (30/11/2026) os três últimos meses completos são agosto, setembro e outubro; o caso
forte é um banco gerado em 15/12/2026, cujos três últimos meses completos são setembro, outubro e novembro.
"""

import sqlite3
from collections import Counter
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import pytest

from switch import exemplo

TRES_ULTIMOS_30_11 = ["2026-08", "2026-09", "2026-10"]
TRES_ULTIMOS_15_12 = ["2026-09", "2026-10", "2026-11"]
SITUACOES = {
    exemplo.BLOQUEADA, exemplo.ACIMA_80, exemplo.SEM_LIMITE, exemplo.DESATIVADA, exemplo.PENDENTE,
    exemplo.MUDOU_DE_SETOR, exemplo.BONUS_PESSOA, exemplo.ANEXO_RECUSADO, exemplo.ENTRADA_RECUSADA,
}


def _turnos(path) -> list[dict]:
    con = sqlite3.connect(f"{Path(path).resolve().as_uri()}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        return [
            dict(row)
            for row in con.execute(
                """
                SELECT e.created_at, e.month_key, e.route, e.prompt_tokens, e.completion_tokens, e.cost_usd,
                       e.user_id, t.conversation_id, u.email
                FROM usage_events e
                JOIN turns t ON t.usage_event_id = e.id
                JOIN conversations c ON c.id = t.conversation_id
                JOIN users u ON u.id = c.user_id
                WHERE e.event_type = 'turn'
                """
            )
        ]
    finally:
        con.close()


def _uteis(chave: str) -> set[date]:
    ano, mes = int(chave[:4]), int(chave[5:7])
    d, saida = date(ano, mes, 1), set()
    while d.month == mes:
        if d.weekday() < 5:
            saida.add(d)
        d += timedelta(days=1)
    return saida


def _confere_faixas(turnos: list[dict], meses: list[str], mes_corrente: str) -> None:
    for mes in meses:
        do_mes = [t for t in turnos if t["month_key"] == mes]
        fortes = [t for t in do_mes if t["route"] == "forte"]
        # Critério 23: a saída média do forte entre 750 e 850; a entrada entre 2.000 e 4.000.
        saida = sum(t["completion_tokens"] for t in fortes) / len(fortes)
        entrada = sum(t["prompt_tokens"] for t in fortes) / len(fortes)
        assert 750 <= saida <= 850, (mes, saida)
        assert 2000 <= entrada <= 4000, (mes, entrada)
        # Critério 24: custo de US$ 100 a 250, forte de 40% a 60%, 10 a 20 turnos por pessoa com turno por dia útil.
        custo = sum(Decimal(str(t["cost_usd"])) for t in do_mes)
        assert Decimal(100) <= custo <= Decimal(250), (mes, custo)
        assert 0.40 <= len(fortes) / len(do_mes) <= 0.60, (mes, len(fortes) / len(do_mes))
        uteis = _uteis(mes)
        nos_uteis = [t for t in do_mes if date.fromisoformat(t["created_at"][:10]) in uteis]
        media = len(nos_uteis) / len({(t["user_id"], t["created_at"][:10]) for t in nos_uteis})
        assert 10 <= media <= 20, (mes, media)
    por_conversa: dict = {}
    for t in turnos:
        por_conversa.setdefault(t["conversation_id"], []).append(t)
    for cid, lista in por_conversa.items():
        if lista[0]["email"].split("@")[0] in SITUACOES and lista[0]["month_key"] == mes_corrente:
            continue
        assert 5 <= len(lista) <= 15, (cid, len(lista))
        assert len({t["created_at"][:10] for t in lista}) == 1, cid
    conversas_no_mes = Counter((uid, mes) for uid, mes, _ in {(t["user_id"], t["month_key"], t["conversation_id"]) for t in turnos})
    assert max(conversas_no_mes.values()) <= 60


def test_the_strong_output_is_near_800_and_the_bands_hold_on_30_11(exemplo_gerado):
    _confere_faixas(_turnos(exemplo_gerado), TRES_ULTIMOS_30_11, "2026-11")


@pytest.fixture(scope="module")
def gerado_15_12(tmp_path_factory):
    # Pela subida, como o contêiner gera: só o `conftest.py` e os testes da própria geração chamam o
    # gerador direto (critério antigo 15, `tests/test_exemplo_volume.py`).
    path = tmp_path_factory.mktemp("exemplo-15-12") / "exemplo.db"
    exemplo.preparar(path, True, date(2026, 12, 15))
    return path


def test_the_strong_case_a_bank_generated_on_15_12(gerado_15_12):
    _confere_faixas(_turnos(gerado_15_12), TRES_ULTIMOS_15_12, "2026-12")
