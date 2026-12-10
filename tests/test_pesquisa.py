"""S1 da pesquisa nas próprias conversas: POST /api/pesquisa (critérios 1 a 12).

Os textos das conversas são sintéticos e entram direto no banco; nenhum modelo é chamado.
"""

import sqlite3

import pytest
from fastapi.testclient import TestClient

from switch.api import create_app
from tests.sessao import como

ANA = "ana@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
ADMIN = "admin@empresa.ficticia"

TOO_SHORT = "Digite ao menos 2 caracteres."
TOO_LONG = "A pesquisa tem até 100 caracteres."
ADMIN_DENIED = "O administrador não pergunta no chat."
NO_SESSION = "Entre com seu e-mail e senha."


class NoGateway:
    def __init__(self):
        self.calls = []

    def complete(self, model_id, messages):
        self.calls.append(model_id)
        raise AssertionError("a pesquisa não chama modelo")


@pytest.fixture
def world(tmp_path):
    gateway = NoGateway()
    db_path = tmp_path / "switch.db"
    client = TestClient(create_app(db_path=db_path, gateway=gateway, api_key="k"))
    yield client, db_path
    assert gateway.calls == []


def _rows(path, sql, params=()):
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    rows = [dict(row) for row in con.execute(sql, params)]
    con.close()
    return rows


def _exec(path, sql, params=()):
    con = sqlite3.connect(path)
    con.execute(sql, params)
    con.commit()
    con.close()


def _conversa(client, db_path, email, turnos, *, updated_at=None, title=None):
    """Grava uma conversa com os turnos dados, cada um `(pergunta, resposta)` ou `(pergunta, resposta, anexo)`.

    `anexo` é `(nome, texto_do_pdf)`. Devolve o id da conversa e os ids dos turnos.
    """
    store = client.app.state.store
    person = store.user_by_email(email)
    conv = store.create_conversation(person["id"], person["sector_id"])
    turn_ids = []
    for turno in turnos:
        question, answer, *rest = turno
        attachment = {"id": -1, "name": rest[0][0], "text": rest[0][1]} if rest else None
        row = store.add_turn(
            conversation_id=conv,
            user_id=person["id"],
            sector_id=person["sector_id"],
            question=question,
            attachment=attachment,
            answer=answer,
            route="simples",
            route_reason="Pergunta comum.",
            model_id="cheap-gemini",
            prompt_tokens=1,
            completion_tokens=1,
            cost_usd=0.0,
        )
        turn_ids.append(row["id"])
    if updated_at is not None:
        _exec(db_path, "UPDATE conversations SET updated_at = ? WHERE id = ?", (updated_at, conv))
    if title is not None:
        _exec(db_path, "UPDATE conversations SET title = ? WHERE id = ?", (title, conv))
    return conv, turn_ids


def _pesquisa(client, email, texto):
    response = como(client, email).post("/api/pesquisa", json={"texto": texto})
    assert response.status_code == 200, response.text
    return response.json()


def _ids(body):
    return [item["id"] for item in body["resultados"]]


# ---------------------------------------------------------------- critério 1: onde procura


def test_finds_text_only_in_the_answer_of_turn_three(world):
    client, db = world
    conv, turns = _conversa(
        client,
        db,
        ANA,
        [
            ("Qual o prazo do aviso?", "São 30 dias."),
            ("E as férias?", "Proporcionais."),
            ("E no fim do contrato?", "A rescisão é paga em dez dias."),
        ],
    )
    _conversa(client, db, ANA, [("Outra coisa", "Nada a ver.")])
    body = _pesquisa(client, ANA, "rescisão")
    assert _ids(body) == [conv]
    assert body["resultados"][0]["trecho"]["turno_id"] == turns[2]
    assert body["resultados"][0]["trecho"]["onde"] == "resposta"
    assert body["vazio"] is False


def test_finds_the_attachment_name(world):
    client, db = world
    conv, turns = _conversa(client, db, ANA, [("Resuma o arquivo", "Resumo feito.", ("contrato.pdf", "cláusulas"))])
    body = _pesquisa(client, ANA, "contrato.pdf")
    assert _ids(body) == [conv]
    assert body["resultados"][0]["trecho"]["onde"] == "anexo"
    assert body["resultados"][0]["trecho"]["achado"] == "contrato.pdf"


def test_does_not_search_inside_the_pdf_text(world):
    client, db = world
    _conversa(client, db, ANA, [("Resuma o arquivo", "Resumo feito.", ("contrato.pdf", "Este aditivo muda o prazo."))])
    body = _pesquisa(client, ANA, "aditivo")
    assert body == {"texto": "aditivo", "resultados": [], "total": 0, "mais": False, "vazio": True}


def test_conversation_without_turn_never_comes_even_if_title_matches(world):
    client, db = world
    store = client.app.state.store
    person = store.user_by_email(ANA)
    store.create_conversation(person["id"], person["sector_id"])  # título "Nova conversa", sem turno
    body = _pesquisa(client, ANA, "nova")
    assert body["vazio"] is True
    assert body["total"] == 0


def test_finds_the_question(world):
    client, db = world
    conv, turns = _conversa(client, db, ANA, [("Como calculo a multa?", "Assim.")])
    body = _pesquisa(client, ANA, "multa")
    assert _ids(body) == [conv]
    assert body["resultados"][0]["trecho"]["onde"] == "pergunta"


# ---------------------------------------------------------------- critério 2: como compara


@pytest.mark.parametrize(
    ("stored", "query"),
    [
        ("A Rescisão foi assinada.", "rescisao"),
        ("a rescisao foi assinada", "RESCISÃO"),
        ("Os contratos chegaram.", "contrat"),
        ("Conte o aviso\nprévio inteiro.", "aviso  prévio"),
        ("Conte o aviso\t \n prévio inteiro.", "aviso prévio"),
        ("Uma AÇÃO judicial.", "acao"),
        ("Uma acao judicial.", "AÇÃO"),
        ("Pagamento no meio:abcrescisaoxyz", "RESCISÃO"),
    ],
)
def test_compares_without_case_or_accent_and_with_partial_word(world, stored, query):
    client, db = world
    conv, _ = _conversa(client, db, ANA, [("Pergunta neutra", stored)])
    assert _ids(_pesquisa(client, ANA, query)) == [conv]


def test_the_text_is_one_phrase_in_that_order(world):
    client, db = world
    _conversa(client, db, ANA, [("Pergunta neutra", "Conte o aviso prévio.")])
    assert _pesquisa(client, ANA, "prévio aviso")["vazio"] is True
    assert _pesquisa(client, ANA, "aviso, prévio")["vazio"] is True


def test_achado_keeps_the_stored_case_and_accents(world):
    client, db = world
    _conversa(client, db, ANA, [("Pergunta neutra", "Uma AÇÃO judicial.")])
    trecho = _pesquisa(client, ANA, "acao")["resultados"][0]["trecho"]
    assert trecho["achado"] == "AÇÃO"


# ---------------------------------------------------------------- critério 3: o texto digitado


@pytest.mark.parametrize(
    "body",
    [{"texto": ""}, {"texto": "  "}, {"texto": "a"}, {"texto": " a "}, {"texto": "\n\t a \n"}, {}, {"texto": 12}, {"texto": None}, ["texto"], "rescisao"],
)
def test_refuses_short_missing_or_non_text(world, body):
    client, db = world
    _conversa(client, db, ANA, [("a", "a")])
    response = como(client, ANA).post("/api/pesquisa", json=body)
    assert response.status_code == 422
    assert response.json() == {"detail": TOO_SHORT}


def test_refuses_a_body_that_is_not_json(world):
    client, db = world
    response = como(client, ANA).post("/api/pesquisa", content=b"rescisao", headers={"content-type": "text/plain"})
    assert response.status_code == 422
    assert response.json() == {"detail": TOO_SHORT}


def test_refuses_more_than_one_hundred_characters(world):
    client, db = world
    response = como(client, ANA).post("/api/pesquisa", json={"texto": "x" * 101})
    assert response.status_code == 422
    assert response.json() == {"detail": TOO_LONG}


def test_accepts_two_and_one_hundred_characters(world):
    client, db = world
    assert como(client, ANA).post("/api/pesquisa", json={"texto": "ab"}).status_code == 200
    assert como(client, ANA).post("/api/pesquisa", json={"texto": "x" * 100}).status_code == 200


def test_the_length_counts_after_squashing_spaces(world):
    client, db = world
    # 50 + 50 letras com muitos espaços no meio e nas pontas: 101 depois de reduzir, recusado.
    long = "   " + "a" * 50 + "      " + "b" * 50 + "   "
    response = como(client, ANA).post("/api/pesquisa", json={"texto": long})
    assert response.status_code == 422
    assert response.json() == {"detail": TOO_LONG}
    # 49 + 50 com espaços: 100 depois de reduzir, aceito, e o texto volta reduzido.
    ok = "   " + "a" * 49 + " \n\t " + "b" * 50 + "   "
    body = _pesquisa(client, ANA, ok)
    assert body["texto"] == "a" * 49 + " " + "b" * 50


def test_echoes_the_squashed_text(world):
    client, db = world
    assert _pesquisa(client, ANA, "  aviso \n  prévio ")["texto"] == "aviso prévio"


# ---------------------------------------------------------------- critério 4: só as próprias


def test_only_the_persons_own_conversations(world):
    client, db = world
    ana, _ = _conversa(client, db, ANA, [("Como peço reembolso?", "Pelo formulário.")])
    _conversa(client, db, BRUNO, [("Reembolso de viagem?", "Pelo formulário.")])
    body = _pesquisa(client, ANA, "reembolso")
    assert _ids(body) == [ana]
    assert body["total"] == 1


def test_the_manager_does_not_search_the_team(world):
    client, db = world
    _conversa(client, db, ANA, [("Como peço reembolso?", "Pelo formulário.")])
    _conversa(client, db, BRUNO, [("Reembolso de viagem?", "Pelo formulário.")])
    body = _pesquisa(client, HELENA, "reembolso")
    assert body["vazio"] is True
    assert body["total"] == 0
    helena, _ = _conversa(client, db, HELENA, [("Qual a regra de reembolso?", "A política.")])
    body = _pesquisa(client, HELENA, "reembolso")
    assert _ids(body) == [helena]
    assert body["total"] == 1


# ---------------------------------------------------------------- critério 5: guarda


def test_admin_is_refused_with_access_denied_without_text(world):
    client, db = world
    before = len(_rows(db, "SELECT * FROM usage_events"))
    response = como(client, ADMIN).post("/api/pesquisa", json={"texto": "rescisao"})
    assert response.status_code == 403
    assert response.json() == {"detail": ADMIN_DENIED}
    events = _rows(db, "SELECT * FROM usage_events ORDER BY id")
    assert len(events) == before + 1
    denied = events[-1]
    assert denied["event_type"] == "access_denied"
    assert denied["route"] is None and denied["route_reason"] is None and denied["model_id"] is None
    assert "rescisao" not in repr(denied)


def test_without_session_is_401_and_writes_nothing(world):
    client, db = world
    before = _rows(db, "SELECT * FROM usage_events")
    client.cookies.clear()
    response = client.post("/api/pesquisa", json={"texto": "rescisao"})
    assert response.status_code == 401
    assert response.json() == {"detail": NO_SESSION}
    assert _rows(db, "SELECT * FROM usage_events") == before


# ---------------------------------------------------------------- critério 6: ordem e contagem


def test_order_is_updated_at_desc(world):
    client, db = world
    a, _ = _conversa(client, db, ANA, [("rescisão A", "ok")], updated_at="2026-11-10T10:00:00-03:00")
    b, _ = _conversa(client, db, ANA, [("rescisão B", "ok")], updated_at="2026-11-10T11:00:00-03:00")
    assert _ids(_pesquisa(client, ANA, "rescisao")) == [b, a]


def test_order_ignores_creation_order(world):
    client, db = world
    # A mais nova criada é a mais antiga atualizada: a ordem segue updated_at, não o id.
    a, _ = _conversa(client, db, ANA, [("rescisão A", "ok")], updated_at="2026-11-10T12:00:00-03:00")
    b, _ = _conversa(client, db, ANA, [("rescisão B", "ok")], updated_at="2026-11-10T09:00:00-03:00")
    assert _ids(_pesquisa(client, ANA, "rescisao")) == [a, b]


def test_tie_on_updated_at_goes_by_id_desc(world):
    client, db = world
    same = "2026-11-10T10:00:00-03:00"
    a, _ = _conversa(client, db, ANA, [("rescisão A", "ok")], updated_at=same)
    b, _ = _conversa(client, db, ANA, [("rescisão B", "ok")], updated_at=same)
    c, _ = _conversa(client, db, ANA, [("rescisão C", "ok")], updated_at=same)
    assert _ids(_pesquisa(client, ANA, "rescisao")) == [c, b, a]


def test_same_order_as_the_chat_list(world):
    client, db = world
    for hour in (9, 11, 10):
        _conversa(client, db, ANA, [(f"rescisão às {hour}", "ok")], updated_at=f"2026-11-10T{hour:02d}:00:00-03:00")
    lista = [item["id"] for item in como(client, ANA).get("/api/conversas").json()["conversas"]]
    assert _ids(_pesquisa(client, ANA, "rescisao")) == lista


def test_one_line_per_conversation_counting_turns_with_text(world):
    client, db = world
    conv, _ = _conversa(
        client,
        db,
        ANA,
        [
            ("rescisão?", "A rescisão é paga."),  # pergunta e resposta: conta 1
            ("Outra", "Nada."),
            ("Mais uma", "Nada."),
            ("Fim", "Sobre a rescisão, dez dias."),  # turno 4: conta 1
        ],
    )
    body = _pesquisa(client, ANA, "rescisao")
    assert _ids(body) == [conv]
    assert body["resultados"][0]["turnos_com_texto"] == 2


def test_question_and_answer_of_same_turn_count_once(world):
    client, db = world
    _conversa(client, db, ANA, [("rescisão?", "A rescisão é paga.", ("rescisao.pdf", "x"))])
    assert _pesquisa(client, ANA, "rescisao")["resultados"][0]["turnos_com_texto"] == 1


def test_result_fields_match_the_conversation_list(world):
    client, db = world
    conv, _ = _conversa(client, db, ANA, [("Qual o prazo da rescisão?", "Dez dias.")])
    item = _pesquisa(client, ANA, "rescisao")["resultados"][0]
    listed = como(client, ANA).get("/api/conversas").json()["conversas"][0]
    # A lista ganhou `tokens_total`, `tokens_total_label` e `previa` com o critério 68 do plano `versao-banca`;
    # os três campos em comum continuam iguais.
    assert {k: item[k] for k in ("id", "titulo", "atualizada_em")} == {k: listed[k] for k in ("id", "titulo", "atualizada_em")}
    assert set(item) == {"id", "titulo", "atualizada_em", "turnos_com_texto", "trecho"}
    assert set(item["trecho"]) == {"turno_id", "onde", "antes", "achado", "depois"}


# ---------------------------------------------------------------- critério 7: o trecho


def test_snippet_splits_before_found_after(world):
    client, db = world
    _conversa(client, db, ANA, [("Pergunta neutra", "O prazo da Rescisão é de 30 dias.")])
    trecho = _pesquisa(client, ANA, "rescisao")["resultados"][0]["trecho"]
    assert trecho["onde"] == "resposta"
    assert trecho["antes"] == "O prazo da "
    assert trecho["achado"] == "Rescisão"
    assert trecho["depois"] == " é de 30 dias."


def test_snippet_comes_from_the_most_recent_turn(world):
    client, db = world
    conv, turns = _conversa(
        client,
        db,
        ANA,
        [("rescisão no turno 1", "ok"), ("nada", "nada"), ("nada", "nada"), ("nada", "a rescisão no turno 4")],
    )
    trecho = _pesquisa(client, ANA, "rescisao")["resultados"][0]["trecho"]
    assert trecho["turno_id"] == turns[3]
    assert trecho["depois"] == " no turno 4"


def test_inside_the_turn_question_comes_before_attachment_and_answer(world):
    client, db = world
    _conversa(client, db, ANA, [("pergunta sobre rescisão", "resposta sobre rescisão", ("rescisao.pdf", "x"))])
    trecho = _pesquisa(client, ANA, "rescisao")["resultados"][0]["trecho"]
    assert trecho["onde"] == "pergunta"
    assert trecho["antes"] == "pergunta sobre "


def test_inside_the_turn_attachment_comes_before_answer(world):
    client, db = world
    _conversa(client, db, ANA, [("Resuma", "resposta sobre rescisão", ("rescisao.pdf", "x"))])
    trecho = _pesquisa(client, ANA, "rescisao")["resultados"][0]["trecho"]
    assert trecho["onde"] == "anexo"
    assert trecho["achado"] == "rescisao"


def test_first_occurrence_inside_the_field(world):
    client, db = world
    _conversa(client, db, ANA, [("Pergunta neutra", "Primeira RESCISÃO e depois rescisão.")])
    trecho = _pesquisa(client, ANA, "rescisao")["resultados"][0]["trecho"]
    assert trecho["antes"] == "Primeira "
    assert trecho["achado"] == "RESCISÃO"


def test_long_sides_are_cut_with_ellipsis(world):
    client, db = world
    before = "".join(chr(ord("a") + i % 26) for i in range(200))
    after = "".join(chr(ord("A") + i % 26) for i in range(200))
    answer = before + " rescisão " + after
    _conversa(client, db, ANA, [("Pergunta neutra", answer)])
    trecho = _pesquisa(client, ANA, "rescisao")["resultados"][0]["trecho"]
    assert trecho["antes"].startswith("…")
    assert len(trecho["antes"]) == 41
    assert trecho["antes"][1:] == (before + " ")[-40:]
    assert trecho["depois"].endswith("…")
    assert len(trecho["depois"]) == 81
    assert trecho["depois"][:-1] == (" " + after)[:80]


def test_exactly_forty_before_and_eighty_after_are_not_cut(world):
    client, db = world
    answer = "x" * 39 + " rescisão " + "y" * 79
    _conversa(client, db, ANA, [("Pergunta neutra", answer)])
    trecho = _pesquisa(client, ANA, "rescisao")["resultados"][0]["trecho"]
    assert trecho["antes"] == "x" * 39 + " "
    assert trecho["depois"] == " " + "y" * 79


def test_snippet_squashes_spaces_and_is_a_continuous_piece(world):
    client, db = world
    answer = "Linha um.\n\n  O   aviso\tprévio\n e a rescisão   seguem   juntos  no mesmo   texto."
    _conversa(client, db, ANA, [("Pergunta neutra", answer)])
    trecho = _pesquisa(client, ANA, "rescisao")["resultados"][0]["trecho"]
    squashed = " ".join(answer.split())
    piece = trecho["antes"].removeprefix("…") + trecho["achado"] + trecho["depois"].removesuffix("…")
    assert piece in squashed
    assert "  " not in piece and "\n" not in piece and "\t" not in piece
    assert trecho["antes"] == "Linha um. O aviso prévio e a "
    assert trecho["depois"] == " seguem juntos no mesmo texto."


def test_achado_spans_the_squashed_spaces_of_a_phrase(world):
    client, db = world
    _conversa(client, db, ANA, [("Pergunta neutra", "Conte o Aviso\n\nPrévio inteiro.")])
    trecho = _pesquisa(client, ANA, "aviso previo")["resultados"][0]["trecho"]
    assert trecho["achado"] == "Aviso Prévio"
    assert trecho["antes"] == "Conte o "
    assert trecho["depois"] == " inteiro."


# ---------------------------------------------------------------- critério 8: só no título


def test_title_only_match(world):
    client, db = world
    conv, _ = _conversa(client, db, ANA, [("Pergunta neutra", "Resposta neutra.")], title="Dúvidas de rescisão")
    body = _pesquisa(client, ANA, "rescisao")
    assert _ids(body) == [conv]
    item = body["resultados"][0]
    assert item["turnos_com_texto"] == 0
    assert item["trecho"] == {"turno_id": None, "onde": "titulo", "antes": "Dúvidas de ", "achado": "rescisão", "depois": ""}


def test_a_turn_match_wins_over_the_title(world):
    client, db = world
    conv, turns = _conversa(client, db, ANA, [("Pergunta neutra", "A rescisão sai.")], title="Rescisão")
    trecho = _pesquisa(client, ANA, "rescisao")["resultados"][0]["trecho"]
    assert trecho["onde"] == "resposta"
    assert trecho["turno_id"] == turns[0]


# ---------------------------------------------------------------- critério 9: até 50


def _many(client, db, count):
    ids = []
    for index in range(count):
        conv, _ = _conversa(
            client, db, ANA, [(f"rescisão {index}", "ok")], updated_at=f"2026-11-{1 + index // 24:02d}T{index % 24:02d}:00:00-03:00"
        )
        ids.append(conv)
    return ids


def test_fifty_one_returns_the_fifty_most_recent(world):
    client, db = world
    ids = _many(client, db, 51)
    body = _pesquisa(client, ANA, "rescisao")
    assert body["total"] == 51
    assert body["mais"] is True
    assert body["vazio"] is False
    assert _ids(body) == list(reversed(ids))[:50]
    assert ids[0] not in _ids(body)


def test_fifty_is_not_more(world):
    client, db = world
    _many(client, db, 50)
    body = _pesquisa(client, ANA, "rescisao")
    assert body["total"] == 50
    assert len(body["resultados"]) == 50
    assert body["mais"] is False


# ---------------------------------------------------------------- critério 10: nada encontrado


def test_nothing_found(world):
    client, db = world
    _conversa(client, db, ANA, [("Qual o prazo?", "Dez dias.")])
    assert _pesquisa(client, ANA, "inexistente") == {"texto": "inexistente", "resultados": [], "total": 0, "mais": False, "vazio": True}


def test_person_without_conversations(world):
    client, db = world
    assert _pesquisa(client, BRUNO, "rescisao") == {"texto": "rescisao", "resultados": [], "total": 0, "mais": False, "vazio": True}


# ---------------------------------------------------------------- critério 11: caracteres comuns


def test_percent_is_a_plain_character(world):
    client, db = world
    yes, _ = _conversa(client, db, ANA, [("Pergunta neutra", "desconto de 100% no mês")])
    _conversa(client, db, ANA, [("Pergunta neutra", "custou 100 reais")])
    assert _ids(_pesquisa(client, ANA, "100%")) == [yes]


def test_underscore_is_a_plain_character(world):
    client, db = world
    _conversa(client, db, ANA, [("Pergunta neutra", "o campo axb")])
    assert _pesquisa(client, ANA, "a_b")["vazio"] is True
    yes, _ = _conversa(client, db, ANA, [("Pergunta neutra", "o campo a_b")])
    assert _ids(_pesquisa(client, ANA, "a_b")) == [yes]


@pytest.mark.parametrize("query", ['"aspas"', "'aspas'", "c:\\pasta", "a*b", "(x)", "[ab]", "a.b"])
def test_quotes_backslash_and_regex_signs_are_plain(world, query):
    client, db = world
    yes, _ = _conversa(client, db, ANA, [("Pergunta neutra", f"texto com {query} dentro")])
    _conversa(client, db, ANA, [("Pergunta neutra", "texto com aspas e pasta e axb e x e ab e ab dentro")])
    assert _ids(_pesquisa(client, ANA, query)) == [yes]


# ---------------------------------------------------------------- critério 12: não grava nada


def _snapshot(db):
    con = sqlite3.connect(db)
    tables = [row[0] for row in con.execute("SELECT name FROM sqlite_master WHERE type = 'table'")]
    dump = {table: con.execute(f"SELECT * FROM {table} ORDER BY rowid").fetchall() for table in tables}
    con.close()
    return dump


@pytest.mark.parametrize("query", ["rescisao", "zzzxqw nada aqui"])
def test_search_writes_nothing(world, query):
    client, db = world
    _conversa(client, db, ANA, [("Qual o prazo da rescisão?", "Dez dias.")], updated_at="2026-11-10T10:00:00-03:00")
    como(client, ANA)
    registros_before = client.get("/api/registros").json()
    events_before = len(_rows(db, "SELECT * FROM usage_events"))
    updated_before = _rows(db, "SELECT id, updated_at FROM conversations ORDER BY id")
    before = _snapshot(db)

    _pesquisa(client, ANA, query)
    _pesquisa(client, ANA, query + " outra")

    after = _snapshot(db)
    # Só a tabela de sessões muda, pelo `como` que abre a sessão de novo; o resto fica igual.
    assert {t: rows for t, rows in after.items() if t != "sessions"} == {t: rows for t, rows in before.items() if t != "sessions"}
    assert len(_rows(db, "SELECT * FROM usage_events")) == events_before
    assert _rows(db, "SELECT id, updated_at FROM conversations ORDER BY id") == updated_before
    assert como(client, ANA).get("/api/registros").json() == registros_before
    for table, rows in after.items():
        assert query not in repr(rows), table
