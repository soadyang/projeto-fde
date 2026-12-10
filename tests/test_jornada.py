"""S1 de "Como funciona": a jornada de uma mensagem e a frase de segurança (critérios 1 a 9)."""

import json
import re
import sqlite3
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from switch.api import create_app
from switch.conversa import account_view
from switch.limits import forte_block
from switch.pricing import RATES
from switch.router import CHEAP_MODEL, KEYWORDS, LOCAL_MODEL, SIMPLE_LIMIT, STRONG_MODEL, decide
from switch.usage import EVENT_LABEL, SAFETY, SUMMARY_TYPES
from tests.pdf_bytes import pdf_with_text
from tests.sessao import como

ANA = "ana@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
ADMIN = "admin@empresa.ficticia"
NO_SESSION = "Entre com seu e-mail e senha."
PASSOS = ["pergunta", "rota", "limite", "modelo", "registro", "resposta"]
ROTAS = ["numero", "simples", "forte"]
# CPF e CNPJ inventados, só no formato.
CPF = "123.456.789-09"
CNPJ = "12.345.678/0001-99"


class SpyGateway:
    def __init__(self, text="texto da resposta", prompt=4, completion=6):
        self.text = text
        self.prompt = prompt
        self.completion = completion
        self.calls = []

    def complete(self, model_id, messages):
        self.calls.append(model_id)
        return self.text, self.prompt, self.completion


@pytest.fixture
def world(tmp_path):
    gateway = SpyGateway()
    db_path = tmp_path / "switch.db"
    client = TestClient(create_app(db_path=db_path, gateway=gateway, api_key="k"))
    return client, gateway, db_path


def _count(db_path) -> int:
    con = sqlite3.connect(db_path)
    try:
        return con.execute("SELECT COUNT(*) FROM usage_events").fetchone()[0]
    finally:
        con.close()


def _body(client, email):
    response = como(client, email).get("/api/como-funciona")
    assert response.status_code == 200, response.text
    return response


def _jornada(world):
    client, _, _ = world
    return _body(client, ANA).json()


def _rota(body, rota_id):
    return next(rota for rota in body["rotas"] if rota["id"] == rota_id)


def _passo(body, passo_id):
    return next(passo for passo in body["passos"] if passo["id"] == passo_id)


def _texto(passo) -> str:
    return " ".join([passo["titulo"], passo["texto"], *passo["pontos"]])


def _grant(client, email=ANA, cap=100000, limit=100000):
    assert como(client, ADMIN).put("/api/setores/financeiro/teto", json={"monthly_cap_tokens": cap}).status_code == 200
    assert como(client, HELENA).put(f"/api/pessoas/{email}/limite", json={"monthly_limit_tokens": limit}).status_code == 200


def _new(client):
    response = client.post("/api/conversas")
    assert response.status_code == 201, response.text
    return response.json()["id"]


def _ask(client, conversation_id, mensagem, anexo_id=None):
    body = {"mensagem": mensagem}
    if anexo_id is not None:
        body["anexo_id"] = anexo_id
    return client.post(f"/api/conversas/{conversation_id}/turnos", json=body)


def _lines(response):
    assert response.status_code == 200, response.text
    return [json.loads(line) for line in response.text.splitlines() if line.strip()]


def _spent(client, email=ANA):
    store = client.app.state.store
    return store.account(store.user_by_email(email)["id"])["spent"]


# ------------------------------------------------------------------ critério 1


def test_three_profiles_get_the_same_body_in_the_surface_shape(world):
    client, _, _ = world
    bodies = [_body(client, email).content for email in (ANA, HELENA, ADMIN)]
    assert bodies[0] == bodies[1] == bodies[2]

    body = json.loads(bodies[0])
    # `ajuda` entra com o critério 55 do plano `versao-banca`.
    assert set(body) == {"ajuda", "passos", "rotas", "regra", "frase_seguranca"}
    assert [passo["id"] for passo in body["passos"]] == PASSOS
    for passo in body["passos"]:
        assert set(passo) == {"id", "titulo", "texto", "pontos"}
        assert passo["titulo"] and passo["texto"]
        assert isinstance(passo["pontos"], list) and all(isinstance(ponto, str) and ponto for ponto in passo["pontos"])
    assert [rota["id"] for rota in body["rotas"]] == ROTAS
    assert [rota["nome"] for rota in body["rotas"]] == ["Rota de número", "Rota simples", "Rota forte"]
    for rota in body["rotas"]:
        assert set(rota) == {"id", "nome", "quando", "motivos", "responde", "onde", "gasta_limite", "limite"}
        assert isinstance(rota["gasta_limite"], bool)
        assert rota["quando"] and rota["responde"] and rota["limite"]
    assert set(body["regra"]) == {"simples_max_caracteres", "palavras_exemplo", "aviso_percentual", "bloqueio_percentual"}


def test_body_carries_nothing_about_who_asked(world):
    client, _, _ = world
    _grant(client)
    store = client.app.state.store
    text = _body(client, ANA).text
    for email in (ANA, HELENA, ADMIN):
        person = store.user_by_email(email)
        assert email not in text
        assert person["name"] not in text
    assert "Financeiro" not in text and "financeiro" not in text
    # Limite de 100.000 e teto do setor: nenhum dos dois números aparece.
    assert "100000" not in text and "100.000" not in text


# ------------------------------------------------------------------ critério 2


def test_without_session_is_401_and_nothing_is_recorded(world):
    client, _, db_path = world
    before = _count(db_path)
    client.cookies.clear()
    response = client.get("/api/como-funciona")
    assert response.status_code == 401
    assert response.json() == {"detail": NO_SESSION}
    assert _count(db_path) == before


def test_reading_records_nothing_for_any_profile(world):
    client, _, db_path = world
    before = _count(db_path)
    for email in (ANA, HELENA, ADMIN):
        _body(client, email)
        assert _count(db_path) == before, email


# ------------------------------------------------------------------ critério 3

# Um exemplo de cada um dos oito motivos: (mensagem, anexo, conversa anterior, rota esperada).
EXEMPLOS = [
    (f"Confira o cadastro {CPF}", None, [], "numero"),
    (f"Confira a empresa {CNPJ}", None, [], "numero"),
    ("Confira o anexo", f"Titular {CPF}", [], "numero"),
    ("Confira o anexo", f"Empresa {CNPJ}", [], "numero"),
    ("E o prazo?", None, [f"O titular é {CPF}"], "numero"),
    ("E o prazo?", None, [f"A empresa é {CNPJ}"], "numero"),
    ("Qual o horário do almoço?", None, [], "simples"),
    ("Resuma o contrato de prestação.", None, [], "forte"),
]


def test_motivos_are_exactly_what_decide_returns_for_each_route(world):
    body = _jornada(world)
    produced = {}
    for message, attachment, history, route in EXEMPLOS:
        decision = decide(message, attachment, history)
        assert decision.route == route, (message, decision)
        assert decision.reason in _rota(body, route)["motivos"], (route, decision.reason)
        produced.setdefault(route, set()).add(decision.reason)
    for rota in body["rotas"]:
        assert set(rota["motivos"]) == produced[rota["id"]], rota["id"]
        assert len(rota["motivos"]) == len(produced[rota["id"]])
    assert sum(len(reasons) for reasons in produced.values()) == 8


# ------------------------------------------------------------------ critério 4


def _forbidden_names() -> set[str]:
    names = {LOCAL_MODEL, CHEAP_MODEL, STRONG_MODEL, *RATES}
    # Produto e fornecedor de cada apelido e do gateway: as partes dos apelidos e dos modelos do LiteLLM.
    config = (Path(__file__).resolve().parent.parent / "litellm" / "config.yaml").read_text(encoding="utf-8")
    for model in re.findall(r"model:\s*(\S+)", config):
        names.add(model)
        # "ollama_chat" é o prefixo do provedor; "chat" sozinho é palavra comum, não nome de terceiro.
        names.update(part for part in re.split(r"[/:._-]", model) if len(part) >= 4 and not part.isdigit() and part != "chat")
    for alias in (LOCAL_MODEL, CHEAP_MODEL, STRONG_MODEL):
        names.update(part for part in alias.split("-") if part not in ("local", "cheap", "strong"))
    names.update({"litellm", "ollama", "google", "alibaba"})
    return {name.casefold() for name in names}


def test_where_each_route_is_answered_without_model_or_vendor_names(world):
    client, _, _ = world
    body = _jornada(world)
    assert [rota["onde"] for rota in body["rotas"]] == ["maquina", "fora", "fora"]

    # A rota de número é a do modelo local, o que custa zero.
    decision = decide(f"Confira o cadastro {CPF}", None, [])
    assert decision.model_id == LOCAL_MODEL
    assert RATES[decision.model_id] == (0, 0)
    assert _rota(body, "numero")["onde"] == "maquina"
    assert RATES[CHEAP_MODEL] != (0, 0) and RATES[STRONG_MODEL] != (0, 0)

    text = _body(client, ANA).text.casefold()
    forbidden = _forbidden_names()
    assert {"qwen", "gemini", "ollama"} <= forbidden
    for name in forbidden:
        assert name not in text, name


# ------------------------------------------------------------------ critério 5


def test_only_the_strong_route_spends_the_limit(world):
    client, gateway, _ = world
    body = _jornada(world)
    assert [rota["gasta_limite"] for rota in body["rotas"]] == [False, False, True]

    _grant(client, limit=1000)
    como(client, ANA)
    conv = _new(client)
    assert _spent(client) == 0
    rota = _lines(_ask(client, conv, f"Confira o cadastro {CPF}"))[0]
    assert rota["rota"] == "numero"
    assert _spent(client) == 0
    rota = _lines(_ask(client, _new(client), "Qual o horário do almoço?"))[0]
    assert rota["rota"] == "simples"
    assert _spent(client) == 0
    lines = _lines(_ask(client, _new(client), "Resuma o contrato de prestação."))
    assert lines[0]["rota"] == "forte"
    assert _spent(client) == lines[1]["turno"]["tokens_total"] == gateway.prompt + gateway.completion


def test_at_the_limit_only_the_strong_route_is_blocked(world):
    client, gateway, _ = world
    _grant(client, limit=10)
    como(client, ANA)
    _lines(_ask(client, _new(client), "Resuma o contrato de prestação."))
    assert _spent(client) == 10

    assert _ask(client, _new(client), "Resuma o contrato de prestação.").status_code == 429
    assert _lines(_ask(client, _new(client), f"Confira o cadastro {CPF}"))[1]["tipo"] == "resposta"
    assert _lines(_ask(client, _new(client), "Qual o horário do almoço?"))[1]["tipo"] == "resposta"


# ------------------------------------------------------------------ critérios 4 e 5, nas frases do cartão


def test_card_sentences_agree_with_where_and_limit(world):
    body = _jornada(world)
    assert {rota["id"] for rota in body["rotas"]} == {"numero", "simples", "forte"}
    for rota in body["rotas"]:
        responde = rota["responde"].casefold()
        if rota["onde"] == "maquina":
            assert "na máquina" in responde and "de fora" not in responde, rota["id"]
        else:
            assert rota["onde"] == "fora", rota["id"]
            assert "de fora" in responde and "na máquina" not in responde, rota["id"]
        assert rota["limite"].startswith("Não gasta") == (not rota["gasta_limite"]), rota["id"]


# ------------------------------------------------------------------ critério 6


def test_simple_rule_number_and_words_match_the_router(world):
    body = _jornada(world)
    regra = body["regra"]
    assert regra["simples_max_caracteres"] == SIMPLE_LIMIT == 200
    assert regra["palavras_exemplo"]
    for palavra in regra["palavras_exemplo"]:
        assert palavra in KEYWORDS, palavra
    quando = _rota(body, "simples")["quando"]
    assert str(SIMPLE_LIMIT) in quando
    for palavra in regra["palavras_exemplo"]:
        assert palavra in quando, palavra


def test_simple_rule_boundaries_behave_as_the_page_says():
    limit = SIMPLE_LIMIT
    assert decide("a" * limit, None, []).route == "simples"
    assert decide("a" * (limit + 1), None, []).route == "forte"
    assert decide("Resuma o contrato.", None, []).route == "forte"
    assert decide("Qual o prazo?", "Texto do anexo sem número.", []).route != "simples"
    for palavra in ("contrato", "parecer", "relatório", "análise"):
        assert decide(f"Veja o {palavra}.", None, []).route == "forte", palavra


# ------------------------------------------------------------------ critério 7


class _Store:
    def __init__(self, spent, limit=1000, cap=100000):
        self.row = {"cap": cap, "limit": limit, "spent": spent}

    def account(self, user_id):
        return dict(self.row)

    def month_turns(self, user_id):
        return []


def _state(spent, limit=1000):
    user = {"id": 1, "role": "colaborador"}
    return account_view(_Store(spent, limit), user, None)["estado"]


def test_warning_and_block_percentages_are_the_limit_boundaries(world):
    body = _jornada(world)
    regra = body["regra"]
    aviso, bloqueio = regra["aviso_percentual"], regra["bloqueio_percentual"]
    assert (aviso, bloqueio) == (80, 100)

    limit = 1000
    assert _state(799, limit) == "normal"
    assert _state(800, limit) == "aviso"
    assert _state(999, limit) == "aviso"
    assert _state(1000, limit) == "bloqueio"
    assert forte_block("colaborador", 100000, limit, 999) is None
    assert forte_block("colaborador", 100000, limit, 1000)
    # Os números da resposta são as fronteiras, e não outros.
    assert _state(limit * aviso // 100 - 1, limit) == "normal"
    assert _state(limit * aviso // 100, limit) == "aviso"
    assert forte_block("colaborador", 100000, limit, limit * bloqueio // 100 - 1) is None
    assert forte_block("colaborador", 100000, limit, limit * bloqueio // 100) is not None


def test_limit_step_says_the_rule(world):
    body = _jornada(world)
    text = _texto(_passo(body, "limite"))
    assert "80%" in text and "100%" in text
    assert "Só a rota forte" in text
    assert "A rota de número e a rota simples continuam respondendo" in text
    assert "registro" in text
    assert "nada entra na conversa" in text


# ------------------------------------------------------------------ critério 8

SENTINELA = "zebrafantasma"
OITO = ["quando", "quem", "o setor", "a rota", "o motivo", "o modelo", "os tokens", "o custo"]


def test_registry_step_names_the_eight_data_the_text_and_the_three_cases(world):
    body = _jornada(world)
    text = _texto(_passo(body, "registro"))
    for dado in OITO:
        assert dado in text, dado
    assert "não entra no registro" in text
    recusas = [EVENT_LABEL[kind] for kind in SUMMARY_TYPES if kind != "turn"]
    assert recusas == ["bloqueado por limite", "entrada recusada", "anexo recusado"]
    for label in recusas:
        assert label in text, label


def test_no_column_of_the_event_keeps_the_text_and_the_page_knows_every_column(world):
    from switch.jornada import REGISTRO_COLUNAS

    client, gateway, db_path = world
    gateway.text = f"Resposta com {SENTINELA}."
    _grant(client)
    como(client, ANA)
    conv = _new(client)
    loaded = client.put(
        f"/api/conversas/{conv}/anexo",
        headers={"Content-Type": "application/pdf", "X-Filename": "nota.pdf"},
        content=pdf_with_text(f"Anexo com {SENTINELA}."),
    )
    assert loaded.status_code == 200, loaded.text
    lines = _lines(_ask(client, conv, f"Pergunta com {SENTINELA}?", loaded.json()["anexo_id"]))
    assert lines[1]["tipo"] == "resposta"
    assert SENTINELA in lines[1]["turno"]["pergunta"] and SENTINELA in lines[1]["turno"]["resposta"]

    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    try:
        rows = [dict(row) for row in con.execute("SELECT * FROM usage_events WHERE event_type = 'turn'")]
        columns = [row[1] for row in con.execute("PRAGMA table_info(usage_events)")]
    finally:
        con.close()
    assert len(rows) == 1
    for column, value in rows[0].items():
        assert SENTINELA not in str(value), column
    assert set(columns) == set(REGISTRO_COLUNAS)
    assert sorted({dado for dado in REGISTRO_COLUNAS.values() if dado}) == sorted(OITO)


# ------------------------------------------------------------------ critério 9


def test_safety_sentence_is_the_same_on_the_page_the_session_and_usage(world):
    client, _, _ = world
    body = _body(client, ANA).json()
    assert body["frase_seguranca"] == SAFETY
    assert client.get("/api/sessao").json()["frase_seguranca"] == SAFETY
    assert client.get("/api/uso").json()["safety"] == SAFETY
