"""Plano `revisao-3-8-10`, S2: conversas, anexos e busca de empresa (critérios 18 a 25; AD-094).

O banco de exemplo é gerado uma vez por sessão com 30/11/2026 (`tests/conftest.py`).
"""

import re
import sqlite3
import time
from collections import Counter, defaultdict
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from switch import exemplo
from switch.api import create_app
from switch.conversa import history
from switch.router import decide
from switch.store import USERS
from tests.sessao import como

SENHA = "senha-sintetica"
CPF = re.compile(r"\d{3}\.\d{3}\.\d{3}-\d{2}")
CNPJ = re.compile(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}")

# Quem carrega uma situação do mês corrente (critério 8) pode ter conversa fora da regra de 5 a 15 turnos.
SITUACOES = {
    exemplo.BLOQUEADA, exemplo.ACIMA_80, exemplo.SEM_LIMITE, exemplo.DESATIVADA, exemplo.PENDENTE,
    exemplo.MUDOU_DE_SETOR, exemplo.BONUS_PESSOA, exemplo.ANEXO_RECUSADO, exemplo.ENTRADA_RECUSADA,
}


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
                SELECT t.id, t.conversation_id, t.created_at, t.question, t.attachment_name, t.attachment_text,
                       t.answer, e.route, e.route_reason, e.month_key, s.slug AS setor, u.email
                FROM turns t
                JOIN usage_events e ON e.id = t.usage_event_id
                JOIN sectors s ON s.id = e.sector_id
                JOIN conversations c ON c.id = t.conversation_id
                JOIN users u ON u.id = c.user_id
                ORDER BY t.conversation_id, t.id
                """
            )
        ]
    finally:
        con.close()


# ---------------------------------------------------------------- critério 18


def test_each_sector_has_its_own_questions_each_with_its_own_answer(turnos):
    assert not any(t["answer"] == "Resposta fictícia do exemplo." for t in turnos)
    resposta_de: dict = defaultdict(set)
    setores_de: dict = defaultdict(set)
    for t in turnos:
        chave = (t["question"], t["attachment_name"])
        resposta_de[chave].add(t["answer"])
        setores_de[t["question"]].add(t["setor"])
    # Cada pergunta (com o seu anexo) é gravada sempre com a mesma resposta.
    assert all(len(r) == 1 for r in resposta_de.values())
    # E nenhuma resposta serve a duas perguntas.
    donos = Counter(next(iter(r)) for r in resposta_de.values())
    assert [r for r, n in donos.items() if n > 1] == []
    proprias = Counter(next(iter(s)) for s in setores_de.values() if len(s) == 1)
    com_uso = {t["setor"] for t in turnos}
    assert com_uso == {"financeiro", "juridico", "comercial", "operacoes"}
    for setor in com_uso:
        assert proprias[setor] >= 8, (setor, proprias[setor])


def test_a_legal_question_about_a_contract_gets_an_answer_about_a_contract(turnos):
    sobre_contrato = [t for t in turnos if t["setor"] == "juridico" and "contrato" in t["question"].casefold()]
    assert sobre_contrato
    assert all("contrato" in t["answer"].casefold() for t in sobre_contrato)


# ---------------------------------------------------------------- critério 19


def test_conversations_have_5_to_15_turns_on_one_day(turnos):
    por_conversa: dict = defaultdict(list)
    for t in turnos:
        por_conversa[t["conversation_id"]].append(t)
    fora = []
    for conversa, lista in por_conversa.items():
        local = lista[0]["email"].split("@")[0]
        if local in SITUACOES and lista[0]["month_key"] == "2026-11":
            continue
        if not 5 <= len(lista) <= 15 or len({t["created_at"][:10] for t in lista}) != 1:
            fora.append((conversa, len(lista)))
    assert fora == []


def test_nobody_has_more_than_60_conversations_in_a_month(exemplo_gerado):
    con = _ro(exemplo_gerado)
    try:
        maior = con.execute(
            "SELECT MAX(n) FROM (SELECT COUNT(*) AS n FROM conversations GROUP BY user_id, substr(created_at, 1, 7))"
        ).fetchone()[0]
    finally:
        con.close()
    assert 0 < maior <= 60


# ---------------------------------------------------------------- critério 20


def test_at_least_5_percent_of_turns_bring_a_pdf_attachment_routed_by_its_text(turnos, exemplo_gerado):
    com_anexo = [t for t in turnos if t["attachment_name"]]
    assert len(com_anexo) >= 0.05 * len(turnos)
    con = _ro(exemplo_gerado)
    try:
        guardados = {(row[0], row[1]) for row in con.execute("SELECT conversation_id, name FROM attachments")}
    finally:
        con.close()
    anteriores: list[dict] = []
    conversa = None
    motivos = Counter()
    for t in turnos:
        if t["conversation_id"] != conversa:
            conversa, anteriores = t["conversation_id"], []
        if t["attachment_name"]:
            assert t["attachment_name"].endswith(".pdf")
            assert t["attachment_text"].strip()
            assert (t["conversation_id"], t["attachment_name"]) in guardados
            decisao = decide(t["question"], t["attachment_text"], history(anteriores))
            assert (t["route"], t["route_reason"]) == (decisao.route, decisao.reason)
            if CPF.search(t["attachment_text"]) and not any(CPF.search(x) or CNPJ.search(x) for x in [t["question"], *history(anteriores)]):
                assert (t["route"], t["route_reason"]) == ("numero", "havia CPF no anexo")
            if not CPF.search(t["attachment_text"]) and not CNPJ.search(t["attachment_text"]) and t["route"] != "numero":
                assert t["route"] == "forte"
            motivos[t["route_reason"]] += 1
        anteriores.append(t)
    assert motivos["havia CPF no anexo"] > 0
    assert motivos["nenhum dos dois"] > 0


# ---------------------------------------------------------------- critério 21


def test_every_text_is_fiction(turnos):
    medidos = {w for _, nome, _, _ in USERS for w in nome.split()} | {nome for _, nome, _, _ in USERS}
    textos = set()
    for t in turnos:
        textos.update(x for x in (t["question"], t["answer"], t["attachment_text"]) if x)
    for texto in textos:
        assert set(CPF.findall(texto)) <= {"000.000.000-00"}, texto
        assert set(CNPJ.findall(texto)) <= {"00.000.000/0000-00"}, texto
        palavras = set(re.findall(r"\b[A-ZÀ-Ý]\w*", texto))
        assert not palavras & medidos, (texto, palavras & medidos)
        assert all(nome not in texto for _, nome, _, _ in USERS)


# ---------------------------------------------------------------- critérios 22 e 25, pela API


@pytest.fixture
def cliente(exemplo_copia, monkeypatch):
    monkeypatch.setenv("SWITCH_EXEMPLO", "1")
    monkeypatch.setenv("SWITCH_DEMO", "1")
    monkeypatch.setenv("SWITCH_DEMO_PASSWORD", SENHA)
    monkeypatch.delenv("SWITCH_USD_BRL", raising=False)
    return TestClient(create_app(db_path=exemplo_copia, gateway=None, api_key="k"))


def _pessoa_com_uso(turnos, setor) -> str:
    return Counter(t["email"] for t in turnos if t["setor"] == setor).most_common(1)[0][0]


def test_a_legal_person_searching_contract_finds_a_conversation(cliente, turnos):
    pessoa = _pessoa_com_uso(turnos, "juridico")
    r = como(cliente, pessoa).post("/api/pesquisa", json={"texto": "contrato"})
    assert r.status_code == 200, r.text
    assert len(r.json()["resultados"]) >= 1


def test_a_finance_conversation_with_attachment_shows_questions_answers_and_the_file(cliente, turnos):
    com_anexo = next(t for t in turnos if t["setor"] == "financeiro" and t["attachment_name"] and t["email"].split("@")[0] not in SITUACOES)
    body = como(cliente, com_anexo["email"]).get(f"/api/conversas/{com_anexo['conversation_id']}").json()
    assert len(body["turnos"]) >= 5
    assert all(t["pergunta"] and t["resposta"] for t in body["turnos"])
    assert com_anexo["attachment_name"] in [t["anexo"] for t in body["turnos"]]


def test_asking_in_the_example_chat_is_read_only(cliente, turnos):
    t = next(t for t in turnos if t["setor"] == "financeiro")
    r = como(cliente, t["email"]).post(f"/api/conversas/{t['conversation_id']}/turnos", json={"mensagem": "Qual o prazo?"})
    assert r.status_code == 403
    assert r.json() == {"detail": "Dados de exemplo: só leitura."}


# ---------------------------------------------------------------- critério 24 (decisão do autor no build)


def test_the_conversation_list_of_a_finance_person_answers_in_under_2_seconds(cliente, turnos):
    pessoa = _pessoa_com_uso(turnos, "financeiro")
    sessao = como(cliente, pessoa)
    inicio = time.perf_counter()
    r = sessao.get("/api/conversas")
    segundos = time.perf_counter() - inicio
    assert r.status_code == 200
    assert len(r.json()["conversas"]) > 100
    assert segundos < 2, segundos


def test_the_index_lives_only_in_the_example_bank(exemplo_gerado, tmp_path):
    con = _ro(exemplo_gerado)
    try:
        indices = {row[0] for row in con.execute("SELECT name FROM sqlite_master WHERE type = 'index' AND tbl_name = 'turns'")}
    finally:
        con.close()
    assert "turns_conversation" in indices
    from switch.store import Store

    medido = tmp_path / "medido.db"
    Store(medido).init()
    con = _ro(medido)
    try:
        assert con.execute("SELECT COUNT(*) FROM sqlite_master WHERE name = 'turns_conversation'").fetchone()[0] == 0
    finally:
        con.close()
