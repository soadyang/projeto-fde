"""R3b, S2: o produto com dados de exemplo (critérios 12 a 22, 25 e 26; portas 2 a 4).

O relógio da suíte está parado em 30/11/2026 (`tests/conftest.py`); o banco de exemplo dos testes é
gerado com essa data antes de o app subir, como a subida faria no dia.
"""

import re
import sqlite3
from datetime import date
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from switch import exemplo
from switch.api import create_app
from switch.pricing import cost_usd
from switch.store import USERS, Store
from tests.sessao import como

HOJE = date(2026, 11, 30)
SENHA = "senha-sintetica"
ADMIN = "renata.campos@empresa.ficticia"
ROOT = Path(__file__).resolve().parent.parent


class _Gateway:
    def __init__(self):
        self.calls = 0

    def complete(self, model_id, messages):
        self.calls += 1
        return "resposta", 1, 1


def _email(local):
    return f"{local}@empresa.ficticia"


def _dump(path) -> list[str]:
    con = sqlite3.connect(path)
    try:
        return list(con.iterdump())
    finally:
        con.close()


def _app(path, gateway=None):
    return create_app(db_path=path, gateway=gateway or _Gateway(), api_key="k")


@pytest.fixture
def modo_exemplo(monkeypatch):
    monkeypatch.setenv("SWITCH_EXEMPLO", "1")
    monkeypatch.setenv("SWITCH_DEMO", "1")
    monkeypatch.setenv("SWITCH_DEMO_PASSWORD", SENHA)
    monkeypatch.delenv("SWITCH_USD_BRL", raising=False)


@pytest.fixture
def banco(exemplo_copia):
    # Critério 15 do plano `revisao-3-8-10`: uma cópia do banco gerado uma vez na sessão.
    return exemplo_copia


@pytest.fixture
def ctx(modo_exemplo, banco):
    gateway = _Gateway()
    app = _app(banco, gateway)
    return TestClient(app), app, gateway


# ---------------------------------------------------------------- critério 12: gera uma vez


def test_starting_on_a_missing_file_generates_the_example_bank(modo_exemplo, tmp_path, monkeypatch):
    path = tmp_path / "novo" / "exemplo.db"
    monkeypatch.setattr(exemplo, "_hoje", lambda: HOJE)
    _app(path)
    con = sqlite3.connect(path)
    assert con.execute("SELECT seed, generated_on FROM example_marker").fetchall() == [(exemplo.SEMENTE, "2026-11-30")]
    assert con.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 40
    con.close()


def test_starting_on_an_empty_file_generates_the_example_bank(modo_exemplo, tmp_path):
    path = tmp_path / "vazio.db"
    path.write_bytes(b"")
    _app(path)
    con = sqlite3.connect(path)
    assert con.execute("SELECT COUNT(*) FROM example_marker").fetchone()[0] == 1
    con.close()


def test_starting_again_generates_and_changes_nothing(modo_exemplo, banco):
    _app(banco)  # a primeira subida grava as senhas, como no elenco medido
    antes = _dump(banco)
    _app(banco)
    assert _dump(banco) == antes


# ---------------------------------------------------------------- critério 13: as duas paradas


def _banco_medido(path):
    """Um banco como o medido: o elenco da semente e um turno. Sintético, criado pelo próprio Store."""
    store = Store(path)
    store.init()
    ana = store.user_by_email("ana@empresa.ficticia")
    store.add_event(user_id=ana["id"], sector_id=ana["sector_id"], event_type="turn", route="simples", route_reason="pedido curto e direto", model_id="cheap-gemini", prompt_tokens=10, completion_tokens=5)
    con = sqlite3.connect(path)
    con.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    con.close()


def test_a_bank_with_people_and_without_the_mark_stops_the_example(modo_exemplo, tmp_path):
    path = tmp_path / "copia-do-medido.db"
    _banco_medido(path)
    antes = path.read_bytes()
    with pytest.raises(exemplo.BancoErrado, match="^Este banco não é de exemplo.$"):
        _app(path)
    assert path.read_bytes() == antes
    con = sqlite3.connect(path)
    tabelas = {row[0] for row in con.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    con.close()
    assert "example_marker" not in tabelas


def test_the_example_bank_stops_the_measured_product(banco, monkeypatch):
    monkeypatch.delenv("SWITCH_EXEMPLO", raising=False)
    antes = banco.read_bytes()
    with pytest.raises(exemplo.BancoErrado, match="^Este banco é de exemplo.$"):
        _app(banco)
    assert banco.read_bytes() == antes


def test_the_measured_product_opens_its_own_bank(tmp_path, monkeypatch):
    monkeypatch.delenv("SWITCH_EXEMPLO", raising=False)
    path = tmp_path / "medido.db"
    _banco_medido(path)
    _app(path)  # não para


# ---------------------------------------------------------------- critério 14: determinístico


def test_two_generations_on_the_same_day_have_the_same_rows(exemplo_gerado, tmp_path):
    a, b = exemplo_gerado, tmp_path / "b.db"
    exemplo.gerar(b, HOJE)
    assert _dump(a) == _dump(b)
    assert len(_dump(a)) > 1000


# ---------------------------------------------------------------- critério 15: 40 pessoas, 5 setores, 11 meses


def test_forty_fictitious_people_in_five_sectors(banco):
    con = sqlite3.connect(banco)
    pessoas = con.execute("SELECT name, email, role, sector_id FROM users").fetchall()
    setores = con.execute("SELECT slug FROM sectors").fetchall()
    con.close()
    assert len(pessoas) == 40
    assert sorted(s for (s,) in setores) == ["comercial", "financeiro", "juridico", "operacoes", "rh"]
    papeis = [p[2] for p in pessoas]
    assert papeis.count("admin") == 1 and papeis.count("gestor") == 5 and papeis.count("colaborador") == 34
    gestores_por_setor = [p[3] for p in pessoas if p[2] == "gestor"]
    assert len(set(gestores_por_setor)) == 5
    assert all(p[1].endswith("@empresa.ficticia") for p in pessoas)
    medidos_nomes = {name.casefold() for _, name, _, _ in USERS}
    medidos_emails = {email.casefold() for email, _, _, _ in USERS}
    medidas_palavras = {w for _, name, _, _ in USERS for w in name.casefold().split()}
    assert not {p[0].casefold() for p in pessoas} & medidos_nomes
    assert not {p[1].casefold() for p in pessoas} & medidos_emails
    assert not {w for p in pessoas for w in p[0].casefold().split()} & medidas_palavras


def test_turns_in_three_routes_in_23_of_24_months(banco):
    # Plano `revisao-3-8-10`, critério 1: 24 meses, o primeiro (2024-12) sem uso.
    con = sqlite3.connect(banco)
    rows = con.execute("SELECT month_key, route FROM usage_events WHERE event_type = 'turn'").fetchall()
    con.close()
    por_mes: dict = {}
    for mes, rota in rows:
        por_mes.setdefault(mes, set()).add(rota)
    assert sorted(por_mes) == [f"2025-{m:02d}" for m in range(1, 13)] + [f"2026-{m:02d}" for m in range(1, 12)]
    assert all(rotas == {"numero", "simples", "forte"} for rotas in por_mes.values())


# ---------------------------------------------------------------- critério 16: cada situação, pela API


def _uso(client, email, **params):
    r = como(client, email).get("/api/uso", params=params)
    assert r.status_code == 200, r.text
    return r.json()


def _pessoa(uso, local):
    return next(p for s in uso["sectors"] for p in s["people"] if p["email"] == _email(local))


def test_a_blocked_person_and_one_above_80(ctx):
    client, _, _ = ctx
    beatriz = _pessoa(_uso(client, _email("otavio.reis")), exemplo.BLOQUEADA)
    assert beatriz["percent"] >= 100
    marcelo = _pessoa(_uso(client, _email("marta.siqueira")), exemplo.ACIMA_80)
    assert 80 <= marcelo["percent"] < 100


def test_a_person_without_limit_and_a_deactivated_one_with_turns(ctx):
    client, _, _ = ctx
    andre = _pessoa(_uso(client, _email("silvia.moura")), exemplo.SEM_LIMITE)
    assert andre["monthly_limit_tokens"] is None and andre["percent_label"] == "sem limite"
    caio = _pessoa(_uso(client, _email("otavio.reis")), exemplo.DESATIVADA)
    assert caio["desativada"] is True
    assert sum(caio["turns"].values()) > 0


def test_a_person_who_never_used_it(ctx):
    client, _, _ = ctx
    cadastro = como(client, ADMIN).get("/api/pessoas").json()
    leonardo = next(p for p in cadastro["pessoas"] if p["email"] == _email(exemplo.PENDENTE))
    assert leonardo["desativada"] is False
    for mes in ("2026-11", "2026-06", "2025-12"):
        body = como(client, ADMIN).get("/api/registros", params={"month": mes, "pessoa": exemplo.PENDENTE}).json()
        assert body["events"] == []


def test_a_person_who_changed_sector_has_turns_in_both(ctx):
    client, _, _ = ctx
    body = como(client, ADMIN).get("/api/registros", params={"pessoa": exemplo.MUDOU_DE_SETOR}).json()
    assert {e["sector"] for e in body["events"] if e["event_type"] == "turn"} == {"Comercial", "Operações"}


def test_a_sector_without_use_and_a_first_month_without_use(ctx):
    client, _, _ = ctx
    rh = como(client, _email("paulo.teixeira")).get("/api/uso/serie", params={"periodo": "mes"}).json()
    assert rh["vazio"] is True
    # Plano `revisao-3-8-10`: o mês sem uso é o primeiro dos 24 (2024-12), fora dos 12 da visão "Mês",
    # e os 12 que ela mostra têm turno.
    empresa = como(client, ADMIN).get("/api/uso/serie", params={"periodo": "mes"}).json()
    assert empresa["pontos"][0]["chave"] == "2025-12"
    assert all(sum(p["turnos"] for p in empresa["pontos"] if p["chave"] == c) > 0 for c in {p["chave"] for p in empresa["pontos"]})
    con = sqlite3.connect(f"file:{client.app.state.store.path}?mode=ro", uri=True)
    try:
        assert con.execute("SELECT COUNT(*) FROM usage_events WHERE month_key = '2024-12'").fetchone()[0] == 0
    finally:
        con.close()


def test_a_person_bonus_and_a_sector_bonus_this_month(ctx):
    client, _, _ = ctx
    uso = _uso(client, _email("silvia.moura"))
    assert uso["sectors"][0]["bonus_tokens"] == 10000
    assert _pessoa(uso, exemplo.BONUS_PESSOA)["bonus_tokens"] == 5000


def test_a_rejected_attachment_a_denied_entry_and_a_limit_block(ctx):
    client, _, _ = ctx
    resumo = como(client, ADMIN).get("/api/registros").json()["summary"]
    assert resumo["attachment_rejected"] >= 1
    assert resumo["access_denied"] >= 1
    assert resumo["blocked_by_limit"] >= 1


# ---------------------------------------------------------------- critérios 17 e 18: custo e texto


def test_each_turn_costs_what_the_price_table_says(banco):
    con = sqlite3.connect(banco)
    rows = con.execute("SELECT route, model_id, prompt_tokens, completion_tokens, cost_usd FROM usage_events WHERE event_type = 'turn'").fetchall()
    con.close()
    for rota, modelo, p, c, custo in rows:
        assert custo == float(cost_usd(modelo, p, c))
        if rota == "numero":
            assert custo == 0


CPF = re.compile(r"\d{3}\.\d{3}\.\d{3}-\d{2}")


def test_conversation_text_is_short_fiction_with_the_dummy_cpf(banco):
    con = sqlite3.connect(banco)
    rows = con.execute(
        "SELECT t.question, t.answer, e.route_reason FROM turns t JOIN usage_events e ON e.id = t.usage_event_id"
    ).fetchall()
    con.close()
    medidos = {w for _, name, _, _ in USERS for w in name.split()}
    for pergunta, resposta, motivo in rows:
        assert len(pergunta) <= 240
        assert set(CPF.findall(pergunta)) <= {"000.000.000-00"}
        palavras = set(re.findall(r"\w+", f"{pergunta} {resposta}"))
        assert not palavras & medidos
        if motivo == "havia CPF na mensagem":
            assert "000.000.000-00" in pergunta


# ---------------------------------------------------------------- critério 19: só leitura


def _escritas(app):
    for route in app.routes:
        for method in sorted(getattr(route, "methods", None) or ()):
            if method in ("POST", "PUT", "DELETE", "PATCH"):
                yield method, route.path


def test_every_write_route_is_refused_except_enter_leave_and_swap(ctx):
    client, app, gateway = ctx
    # A busca do chat só lê e responde no exemplo (decisão do autor de 10/12/2026).
    livres = {"/api/entrar", "/api/sair", "/api/trocar", "/api/pesquisa"}
    antes = _dump(app.state.store.path)
    escritas = list(_escritas(app))
    assert len(escritas) >= 10
    for method, path in escritas:
        if path in livres:
            continue
        url = re.sub(r"\{[^}]+\}", "1", path)
        como(client, ADMIN)
        r = client.request(method, url, json={"mensagem": "Qual o prazo?", "tokens": 100})
        assert r.status_code == 403, (method, path, r.status_code)
        assert r.json() == {"detail": "Dados de exemplo: só leitura."}
    assert gateway.calls == 0
    depois = [line for line in _dump(app.state.store.path) if not line.startswith('INSERT INTO "sessions"')]
    assert depois == [line for line in antes if not line.startswith('INSERT INTO "sessions"')]


def test_enter_and_swap_work_in_the_example(ctx):
    client, _, _ = ctx
    client.cookies.clear()
    r = client.post("/api/entrar", json={"email": ADMIN, "senha": SENHA})
    assert r.status_code == 200 and r.json()["exemplo"] is True
    r = client.post("/api/trocar", json={"email": _email("beatriz.rocha")})
    assert r.status_code == 200
    assert client.post("/api/sair").status_code == 204


# ---------------------------------------------------------------- critério 20: ambiente e sessão


def test_environment_says_example(ctx):
    client, _, _ = ctx
    client.cookies.clear()
    assert client.get("/api/ambiente").json() == {"exemplo": True, "marca": "dados de exemplo"}
    assert como(client, ADMIN).get("/api/sessao").json()["exemplo"] is True


def test_environment_says_measured_without_the_variable(tmp_path, monkeypatch):
    monkeypatch.delenv("SWITCH_EXEMPLO", raising=False)
    monkeypatch.setenv("SWITCH_DEMO_PASSWORD", SENHA)
    client = TestClient(_app(tmp_path / "medido.db"))
    assert client.get("/api/ambiente").json() == {"exemplo": False, "marca": None}
    assert como(client, "ana@empresa.ficticia").get("/api/sessao").json()["exemplo"] is False
    client.cookies.clear()
    assert client.post("/api/entrar", json={"email": "ana@empresa.ficticia", "senha": SENHA}).json()["exemplo"] is False


# ---------------------------------------------------------------- critérios 21 e 22: indicadores, simulador, V1


def test_indicators_in_the_example_come_only_from_the_example_bank(ctx):
    client, _, _ = ctx
    body = como(client, ADMIN).get("/api/indicadores").json()
    assert [c["id"] for c in body["indicadores"]] == ["custo_pessoa", "pessoas_ativas"]
    assert body["nota_medicao"] == "O que foi medido está no produto da demonstração."
    for card in [*body["indicadores"], body["protecao"]]:
        assert card["baseline"] is None and card["meta"] is None and card["atingida"] is None
    assert body["indicadores"][0]["medido"] is not None
    assert body["indicadores"][1]["total"] > 30
    assert body["protecao"]["total"] > 0


def test_simulator_is_refused_in_the_example(ctx):
    client, _, _ = ctx
    r = como(client, ADMIN).get("/api/simulador")
    assert r.status_code == 403 and r.json()["detail"] == "Dados de exemplo: só leitura."


def test_v1_pages_are_not_served_in_the_example(ctx):
    client, _, _ = ctx
    como(client, ADMIN)
    assert client.get("/uso").status_code == 404
    assert client.get("/registros").status_code == 404


def test_v1_pages_are_still_served_in_the_measured_product(tmp_path, monkeypatch):
    monkeypatch.delenv("SWITCH_EXEMPLO", raising=False)
    client = TestClient(_app(tmp_path / "medido.db"))
    como(client, "admin@empresa.ficticia")
    assert client.get("/uso").status_code == 200


# ---------------------------------------------------------------- critério 26: o serviço do Compose


def _servico(nome: str) -> list[str]:
    linhas = (ROOT / "docker-compose.yml").read_text(encoding="utf-8").splitlines()
    inicio = linhas.index(f"  {nome}:")
    bloco = []
    for linha in linhas[inicio + 1 :]:
        if linha and not linha.startswith("   ") and not linha.lstrip().startswith("#"):
            break
        bloco.append(linha)
    return bloco


def test_compose_has_the_example_service_without_data_and_without_the_gateway_key():
    bloco = "\n".join(_servico("switch-exemplo"))
    assert '"8001:8000"' in bloco
    assert 'SWITCH_EXEMPLO: "1"' in bloco
    assert "SWITCH_DB_PATH: /app/exemplo/exemplo.db" in bloco
    # O banco do exemplo fica num volume do Docker (AD-109): numa pasta do Windows montada, o SQLite
    # deixava os gestos do 8001 acima de 2 s (STATE, itens 142 e 143).
    assert "      - exemplo:/app/exemplo" in bloco
    assert "./data:" not in bloco and "./data/" not in bloco
    assert "LITELLM_API_KEY" not in bloco
    assert "GEMINI" not in bloco


def test_the_example_bank_lives_in_a_docker_volume_not_in_a_host_folder():
    bloco = _servico("switch-exemplo")
    montagens = [linha.strip()[2:] for linha in bloco if linha.strip().startswith("- ") and ":/app/" in linha]
    assert montagens == ["exemplo:/app/exemplo"], montagens
    linhas = (ROOT / "docker-compose.yml").read_text(encoding="utf-8").splitlines()
    volumes = linhas[linhas.index("volumes:") + 1 :]
    assert "  exemplo:" in volumes


def test_the_readme_and_the_system_doc_say_where_the_example_bank_lives():
    for arquivo in ("README.md", "docs/03-sistema.md"):
        texto = (ROOT / arquivo).read_text(encoding="utf-8")
        assert "data-exemplo" not in texto, arquivo
        assert "volume" in texto and "`exemplo`" in texto, arquivo
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "no volume `exemplo` do Docker" in readme
    assert "pasta `exemplo`" not in readme
    # Gerar de novo, na ordem, sem nomear o volume: com dois clones na máquina, o nome muda pela pasta.
    passos = [
        "`docker compose rm -sf switch-exemplo`",
        '`docker compose run --rm --no-deps --entrypoint sh switch-exemplo -c "rm -f /app/exemplo/exemplo.db*"`',
        "`docker compose up -d switch-exemplo`",
    ]
    posicoes = [readme.find(passo) for passo in passos]
    assert -1 not in posicoes and posicoes == sorted(posicoes), posicoes
    assert "docker volume rm" not in readme
    assert "docker compose down -v" not in readme


def test_the_example_folder_is_ignored_by_git():
    assert "data-exemplo/" in (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()


# ---------------------------------------------------------------- passe de correção da revisão


def _eventos(path) -> int:
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        return con.execute("SELECT COUNT(*) FROM usage_events").fetchone()[0]
    finally:
        con.close()


def test_reading_a_screen_the_profile_cannot_see_records_no_event(ctx):
    # Critério 19: no exemplo nada grava no registro, nem a recusa de uma leitura fora do perfil.
    client, app, _ = ctx
    antes = _eventos(app.state.store.path)
    como(client, ADMIN)
    for url in ("/api/conversas", "/api/inicio", "/api/equipe", "/api/equipe/conversas/1", "/api/conta"):
        assert client.get(url).status_code in (403, 404), url
    client.cookies.clear()
    assert client.post("/api/entrar", json={"email": ADMIN, "senha": "errada"}).status_code == 401
    assert _eventos(app.state.store.path) == antes


def test_the_measured_product_still_records_the_refused_read(tmp_path, monkeypatch):
    monkeypatch.delenv("SWITCH_EXEMPLO", raising=False)
    app = _app(tmp_path / "medido.db")
    client = TestClient(app)
    antes = _eventos(app.state.store.path)
    como(client, "admin@empresa.ficticia")
    client.get("/api/conversas")
    assert _eventos(app.state.store.path) == antes + 1


def test_the_example_service_reads_no_env_file():
    # Critério 26: a chave do gateway também não pode chegar por um arquivo de ambiente.
    bloco = "\n".join(_servico("switch-exemplo"))
    assert "env_file" not in bloco


# ---------------------------------------------------------------- decisões do autor de 10/12/2026, depois da R3a


def _trocas(path) -> int:
    con = sqlite3.connect(path)
    try:
        return con.execute("SELECT COUNT(*) FROM person_swaps").fetchone()[0]
    finally:
        con.close()


def test_the_swap_works_in_the_example_and_records_no_swap(ctx):
    client, app, _ = ctx
    client.cookies.clear()
    assert client.post("/api/entrar", json={"email": ADMIN, "senha": SENHA}).status_code == 200
    r = client.post("/api/trocar", json={"email": _email(exemplo.BLOQUEADA)})
    assert r.status_code == 200 and r.json()["pessoa"]["email"] == _email(exemplo.BLOQUEADA)
    assert client.post("/api/trocar", json={"email": ADMIN}).status_code == 200
    assert _trocas(app.state.store.path) == 0
    body = client.get("/api/registros", params={"month": "2026-11"}).json()
    assert body["summary"]["person_swap"] == 0
    assert sum(i["total"] for i in body["por_dia"] if i["tipo"] == "person_swap") == 0


def test_the_swap_in_the_measured_product_still_records(tmp_path, monkeypatch):
    monkeypatch.delenv("SWITCH_EXEMPLO", raising=False)
    monkeypatch.setenv("SWITCH_DEMO", "1")
    monkeypatch.setenv("SWITCH_DEMO_PASSWORD", SENHA)
    app = _app(tmp_path / "medido.db")
    client = TestClient(app)
    assert client.post("/api/entrar", json={"email": "admin@empresa.ficticia", "senha": SENHA}).status_code == 200
    assert client.post("/api/trocar", json={"email": "ana@empresa.ficticia"}).status_code == 200
    assert _trocas(app.state.store.path) == 1


def test_the_avatar_color_is_refused_in_the_example(ctx):
    client, app, _ = ctx
    antes = _dump(app.state.store.path)
    como(client, _email(exemplo.BLOQUEADA))
    r = client.put("/api/perfil/cor", json={"cor": "ardosia"})
    assert r.status_code == 403
    assert r.json() == {"detail": "Dados de exemplo: só leitura."}
    depois = [line for line in _dump(app.state.store.path) if not line.startswith('INSERT INTO "sessions"')]
    assert depois == [line for line in antes if not line.startswith('INSERT INTO "sessions"')]


def test_the_chat_search_answers_in_the_example_and_writes_nothing(ctx):
    client, app, gateway = ctx
    pessoa = _email(exemplo.BLOQUEADA)
    con = sqlite3.connect(app.state.store.path)
    try:
        conversa, pergunta = con.execute(
            """
            SELECT c.id, t.question FROM turns t JOIN conversations c ON c.id = t.conversation_id
            JOIN users u ON u.id = c.user_id WHERE u.email = ? ORDER BY t.id DESC LIMIT 1
            """,
            (pessoa,),
        ).fetchone()
    finally:
        con.close()
    # Plano `revisao-3-8-10` (decisão do autor no build): a conversa mais recente, porque a busca devolve
    # as 50 mais recentes e a pessoa tem centenas de conversas no exemplo de 24 meses.
    palavra = max(pergunta.split(), key=len).strip("?.,;:")
    antes = _dump(app.state.store.path)
    como(client, pessoa)
    r = client.post("/api/pesquisa", json={"texto": palavra})
    assert r.status_code == 200, r.text
    assert conversa in {item["id"] for item in r.json()["resultados"]}
    assert gateway.calls == 0
    depois = [line for line in _dump(app.state.store.path) if not line.startswith('INSERT INTO "sessions"')]
    assert depois == [line for line in antes if not line.startswith('INSERT INTO "sessions"')]


def test_a_person_with_first_access_pending(ctx):
    # Critério 16, depois do rebase sobre a R3a: a marca de "primeiro acesso pendente" vem pela API.
    client, _, _ = ctx
    pessoas = {p["email"]: p for p in como(client, ADMIN).get("/api/pessoas").json()["pessoas"]}
    assert pessoas[_email(exemplo.PENDENTE)]["primeiro_acesso_pendente"] is True
    assert pessoas[_email(exemplo.BLOQUEADA)]["primeiro_acesso_pendente"] is False


def test_the_example_entry_brings_the_example_admin_email():
    # A entrada do exemplo traz o e-mail da administradora do exemplo, o mesmo que o gerador grava.
    fonte = (ROOT / "web" / "src" / "components" / "Exemplo.tsx").read_text(encoding="utf-8")
    achado = re.search(r'export const EMAIL_ENTRADA_EXEMPLO = "([^"]+)";', fonte)
    assert achado is not None
    assert achado.group(1) == _email(exemplo.ADMIN[1]) == ADMIN
