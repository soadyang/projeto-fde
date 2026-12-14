"""Plano `revisao-3-8-10`, S1: 24 meses com volume e curva de empresa média (critérios 1 a 15; AD-094).

O banco de exemplo é gerado uma vez por sessão com a data que a suíte fixa, 30/11/2026
(`tests/conftest.py`). A janela vai de 2024-12 a 2026-11; "mês completo" é um mês da janela que
não é o primeiro nem o corrente.
"""

import re
import sqlite3
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from switch import exemplo
from switch.api import create_app
from switch.conversa import history
from switch.pricing import cost_usd
from switch.router import decide
from tests.sessao import como

ROOT = Path(__file__).resolve().parent.parent
ADMIN = "renata.campos@empresa.ficticia"
SENHA = "senha-sintetica"


def _chaves(primeiro: tuple[int, int], ultimo: tuple[int, int]) -> list[str]:
    ano, mes = primeiro
    saida = []
    while (ano, mes) <= ultimo:
        saida.append(f"{ano:04d}-{mes:02d}")
        mes += 1
        if mes == 13:
            ano, mes = ano + 1, 1
    return saida


JANELA = _chaves((2024, 12), (2026, 11))
COMPLETOS = JANELA[1:-1]
TRES_ULTIMOS = ["2026-08", "2026-09", "2026-10"]
TRES_PRIMEIROS = ["2025-01", "2025-02", "2025-03"]
TRES_PRIMEIROS_DA_TELA = ["2025-12", "2026-01", "2026-02"]


def _ro(path) -> sqlite3.Connection:
    con = sqlite3.connect(f"{Path(path).resolve().as_uri()}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    return con


@pytest.fixture(scope="module")
def turnos(exemplo_gerado) -> list[dict]:
    con = _ro(exemplo_gerado)
    try:
        return [
            dict(row)
            for row in con.execute(
                """
                SELECT e.created_at, e.month_key, e.route, e.route_reason, e.model_id, e.prompt_tokens,
                       e.completion_tokens, e.cost_usd, e.user_id, s.slug AS setor
                FROM usage_events e JOIN sectors s ON s.id = e.sector_id
                WHERE e.event_type = 'turn'
                """
            )
        ]
    finally:
        con.close()


def _dia(turno) -> date:
    return date.fromisoformat(turno["created_at"][:10])


def _dias_uteis(chave: str) -> list[date]:
    ano, mes = int(chave[:4]), int(chave[5:7])
    d = date(ano, mes, 1)
    dias = []
    while d.month == mes:
        if d.weekday() < 5:
            dias.append(d)
        d += timedelta(days=1)
    return dias


# ---------------------------------------------------------------- critério 2


def test_company_cost_of_the_last_three_complete_months_is_100_to_250(turnos):
    custo = Counter()
    for t in turnos:
        custo[t["month_key"]] += Decimal(str(t["cost_usd"]))
    for mes in TRES_ULTIMOS:
        assert Decimal(100) <= custo[mes] <= Decimal(250), (mes, custo[mes])


# ---------------------------------------------------------------- critério 3


@pytest.mark.parametrize("mes", TRES_ULTIMOS)
def test_turns_per_active_person_per_workday_and_the_strong_route(turnos, mes):
    uteis = set(_dias_uteis(mes))
    do_mes = [t for t in turnos if t["month_key"] == mes]
    nos_uteis = [t for t in do_mes if _dia(t) in uteis]
    pessoa_dia = {(t["user_id"], _dia(t)) for t in nos_uteis}
    media = len(nos_uteis) / len(pessoa_dia)
    assert 10 <= media <= 20, media
    fortes = [t for t in do_mes if t["route"] == "forte"]
    assert 0.40 <= len(fortes) / len(do_mes) <= 0.60
    entrada = sum(t["prompt_tokens"] for t in fortes) / len(fortes)
    saida = sum(t["completion_tokens"] for t in fortes) / len(fortes)
    assert 2000 <= entrada <= 4000, entrada
    # Critério 23 do plano `pontos-abertos-20261214`: a saída do forte perto de 800 substitui a faixa de 500 a 1.200.
    assert 750 <= saida <= 850, saida


# ---------------------------------------------------------------- critério 4


def test_adoption_grows_in_the_24_months_and_in_the_12_the_month_view_shows(turnos):
    por_mes = Counter(t["month_key"] for t in turnos)
    ultimos = sum(por_mes[m] for m in TRES_ULTIMOS)
    assert ultimos >= 2 * sum(por_mes[m] for m in TRES_PRIMEIROS)
    assert ultimos >= 1.3 * sum(por_mes[m] for m in TRES_PRIMEIROS_DA_TELA)


# ---------------------------------------------------------------- critério 5


def test_weekends_are_quiet_and_no_workday_of_a_complete_month_is_empty(turnos):
    fim_de_semana = [t for t in turnos if _dia(t).weekday() >= 5]
    assert 0 < len(fim_de_semana) < 0.10 * len(turnos)
    com_turno = {_dia(t) for t in turnos}
    vazios = [d for mes in COMPLETOS for d in _dias_uteis(mes) if d not in com_turno]
    assert vazios == []


# ---------------------------------------------------------------- critério 6


@pytest.mark.parametrize("mes", COMPLETOS)
def test_finance_closes_the_month_with_more_turns(turnos, mes):
    uteis = _dias_uteis(mes)
    fechamento, resto = set(uteis[-5:]), set(uteis[:-5])
    por_dia = Counter(_dia(t) for t in turnos if t["setor"] == "financeiro" and t["month_key"] == mes)
    media_fechamento = sum(por_dia[d] for d in fechamento) / len(fechamento)
    media_resto = sum(por_dia[d] for d in resto) / len(resto)
    assert media_fechamento >= 1.5 * media_resto, (media_fechamento, media_resto)


# ---------------------------------------------------------------- critério 7


def test_each_turn_costs_and_routes_as_the_chat_would(exemplo_gerado):
    con = _ro(exemplo_gerado)
    try:
        rows = con.execute(
            """
            SELECT t.conversation_id, t.question, t.attachment_text, t.answer, e.route, e.route_reason,
                   e.model_id, e.prompt_tokens, e.completion_tokens, e.cost_usd
            FROM turns t JOIN usage_events e ON e.id = t.usage_event_id
            ORDER BY t.conversation_id, t.id
            """
        ).fetchall()
    finally:
        con.close()
    assert len(rows) > 50000
    anteriores: list[dict] = []
    conversa = None
    for row in rows:
        if row["conversation_id"] != conversa:
            conversa, anteriores = row["conversation_id"], []
        decisao = decide(row["question"], row["attachment_text"], history(anteriores))
        assert (row["route"], row["route_reason"], row["model_id"]) == (decisao.route, decisao.reason, decisao.model_id)
        assert row["cost_usd"] == float(cost_usd(row["model_id"], row["prompt_tokens"], row["completion_tokens"]))
        anteriores.append(dict(row))


# ---------------------------------------------------------------- critério 8 (o que `test_exemplo.py` não cobre)


def test_hr_has_no_event_in_the_24_months(exemplo_gerado):
    con = _ro(exemplo_gerado)
    try:
        n = con.execute(
            "SELECT COUNT(*) FROM usage_events e JOIN sectors s ON s.id = e.sector_id WHERE s.slug = 'rh'"
        ).fetchone()[0]
    finally:
        con.close()
    assert n == 0


# ---------------------------------------------------------------- critério 9


@pytest.fixture
def cliente(exemplo_copia, monkeypatch):
    monkeypatch.setenv("SWITCH_EXEMPLO", "1")
    monkeypatch.setenv("SWITCH_DEMO", "1")
    monkeypatch.setenv("SWITCH_DEMO_PASSWORD", SENHA)
    monkeypatch.delenv("SWITCH_USD_BRL", raising=False)
    return TestClient(create_app(db_path=exemplo_copia, gateway=None, api_key="k"))


def test_only_the_two_situations_pass_80_percent_this_month(cliente):
    uso = como(cliente, ADMIN).get("/api/uso").json()
    assert uso["month"] == "2026-11"
    pessoas = [p for s in uso["sectors"] for p in s["people"]]
    assert len(pessoas) > 30
    for p in pessoas:
        local = p["email"].split("@")[0]
        if local in (exemplo.BLOQUEADA, exemplo.ACIMA_80):
            continue
        assert p["percent"] is None or p["percent"] < 80, (p["email"], p["percent"])


def test_each_sector_cap_is_its_limits_plus_ten_percent_rounded_up_to_a_thousand(exemplo_gerado):
    con = _ro(exemplo_gerado)
    try:
        setores = con.execute("SELECT id, slug, monthly_cap_tokens FROM sectors").fetchall()
        for setor in setores:
            soma = con.execute(
                "SELECT COALESCE(SUM(monthly_limit_tokens), 0) FROM users WHERE sector_id = ?", (setor["id"],)
            ).fetchone()[0]
            # Mais 10%, arredondado para cima ao milhar, em inteiro (sem a imprecisão do float).
            assert setor["monthly_cap_tokens"] == -(-soma * 11 // 10_000) * 1000, setor["slug"]
    finally:
        con.close()


# ---------------------------------------------------------------- critério 11


def test_the_usage_series_has_turns_in_each_period_and_2026_beats_2025(cliente, exemplo_gerado):
    admin = como(cliente, ADMIN)
    con = _ro(exemplo_gerado)
    try:
        criados = [row[0] for row in con.execute("SELECT created_at FROM usage_events WHERE event_type = 'turn'")]
    finally:
        con.close()
    por_dia = Counter(c[:10] for c in criados)
    por_mes = Counter(c[:7] for c in criados)
    for periodo in ("dia", "semana", "mes", "ano"):
        body = admin.get("/api/uso/serie", params={"periodo": periodo}).json()
        total = Counter()
        for ponto in body["pontos"]:
            total[ponto["chave"]] += ponto["turnos"]
        if periodo == "dia":
            for chave, n in total.items():
                assert n == por_dia[chave], chave
        if periodo == "mes":
            assert sorted(total) == JANELA[-12:]
            for chave, n in total.items():
                assert n == por_mes[chave] > 0, chave
        if periodo == "semana":
            assert all(n > 0 for n in total.values())
        if periodo == "ano":
            assert sorted(total) == ["2025", "2026"]
            assert total["2026"] > total["2025"] > 0


# ---------------------------------------------------------------- critério 12


@pytest.mark.parametrize("mes", ["2026-11", "2026-10", "2025-12"])
def test_usage_records_and_indicators_agree_on_cost_and_turns(cliente, mes):
    admin = como(cliente, ADMIN)
    uso = admin.get("/api/uso", params={"month": mes}).json()
    registros = admin.get("/api/registros", params={"month": mes}).json()
    indicadores = admin.get("/api/indicadores", params={"month": mes}).json()
    turnos_uso = sum(uso["company"]["turns"].values())
    assert turnos_uso > 0
    assert registros["summary"]["turn"] == turnos_uso
    custo_uso = Decimal(uso["company"]["cost_usd"])
    custo_registros = sum(Decimal(e["cost_usd"]) for e in registros["events"] if e["event_type"] == "turn")
    custo_pessoa = next(c for c in indicadores["indicadores"] if c["id"] == "custo_pessoa")
    custo_indicadores = sum(Decimal(p["cost_usd"]) for p in custo_pessoa["pessoas"])
    assert custo_registros == custo_uso == custo_indicadores


# ---------------------------------------------------------------- critério 15


def test_generation_takes_under_30_seconds(exemplo_segundos):
    assert exemplo_segundos < 30, exemplo_segundos


def test_the_suite_generates_the_example_bank_once_and_copies_it():
    # Só o `conftest.py` gera o banco que os testes usam; a geração de novo fica com os testes que
    # provam a própria geração (subida num arquivo ausente ou vazio e a semente fixa).
    chamadas = {}
    for arquivo in sorted((ROOT / "tests").glob("*.py")):
        n = len(re.findall(r"exemplo\.gerar\(", arquivo.read_text(encoding="utf-8")))
        if n:
            chamadas[arquivo.name] = n
    assert chamadas == {"conftest.py": 1, "test_exemplo.py": 1, "test_exemplo_volume.py": 1}


# ---------------------------------------------------------------- critério 17


def test_no_document_says_the_example_has_12_months():
    arquivos = ["README.md", "CHANGELOG.md", "docs/03-sistema.md", "docs/glossario-e-decisoes.md"]
    docstring = exemplo.__doc__ or ""
    assert "24 meses" in docstring and "12 meses" not in docstring
    textos = {nome: (ROOT / nome).read_text(encoding="utf-8") for nome in arquivos}
    textos["switch/exemplo.py (docstring)"] = docstring
    for nome, texto in textos.items():
        for linha in texto.splitlines():
            if "exemplo" in linha.casefold():
                assert not re.search(r"\b12 meses\b", linha), (nome, linha[:200])
    assert any("24 meses" in textos[nome] for nome in arquivos)


# ---------------------------------------------------------------- passe de correção da revisão (achado 1)


@pytest.mark.parametrize(
    "hoje",
    [date(2026, 8, 1), date(2026, 12, 1), date(2027, 1, 4), date(2027, 2, 1)],
    ids=["sabado-dia-1", "terca-dia-1", "segunda-dia-4", "segunda-dia-1"],
)
def test_the_situations_hold_on_any_day_of_the_month(hoje, tmp_path):
    # Critério 8 em qualquer data: a subida gera com o dia em que roda, também no começo do mês e num sábado.
    path = tmp_path / "exemplo.db"
    exemplo.gerar(path, hoje)  # gera do zero: é a geração em outra data que está em prova
    mes = hoje.strftime("%Y-%m")
    con = _ro(path)
    try:
        def forte(local):
            return con.execute(
                """SELECT COALESCE(SUM(e.total_tokens), 0) FROM usage_events e JOIN users u ON u.id = e.user_id
                   WHERE u.email = ? AND e.month_key = ? AND e.event_type = 'turn' AND e.route = 'forte'""",
                (f"{local}@empresa.ficticia", mes),
            ).fetchone()[0]

        def limite(local):
            return con.execute("SELECT monthly_limit_tokens FROM users WHERE email = ?", (f"{local}@empresa.ficticia",)).fetchone()[0]

        assert forte(exemplo.BLOQUEADA) >= limite(exemplo.BLOQUEADA) > 0
        assert 0.80 <= forte(exemplo.ACIMA_80) / limite(exemplo.ACIMA_80) < 0.99
        setores = {
            row[0]
            for row in con.execute(
                """SELECT s.slug FROM usage_events e JOIN users u ON u.id = e.user_id JOIN sectors s ON s.id = e.sector_id
                   WHERE u.email = ? AND e.month_key = ? AND e.event_type = 'turn'""",
                (f"{exemplo.MUDOU_DE_SETOR}@empresa.ficticia", mes),
            )
        }
        assert setores == {"comercial", "operacoes"}
        desativada = con.execute(
            """SELECT COUNT(*) FROM usage_events e JOIN users u ON u.id = e.user_id
               WHERE u.email = ? AND e.month_key = ? AND e.event_type = 'turn'""",
            (f"{exemplo.DESATIVADA}@empresa.ficticia", mes),
        ).fetchone()[0]
        assert desativada > 0
    finally:
        con.close()
