"""Tela inicial: em que tela cada perfil abre e o que "Início" devolve (S1, critérios 1 e 5 a 8; S2, 17 a 20)."""

import sqlite3
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

import switch.store
import switch.usage
from switch.api import create_app
from switch.limits import AT_LIMIT_COLAB, AT_LIMIT_GESTOR, COLAB_NO_LIMIT, GESTOR_NO_LIMIT, WARNING
from tests.sessao import como

SENHA = "senha-sintetica-da-demo"
ADMIN = "admin@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
IGOR = "gestor.juridico@empresa.ficticia"
LUCIA = "gestor.rh@empresa.ficticia"
ANA = "ana@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"
CARLA = "carla@empresa.ficticia"
DIEGO = "diego@empresa.ficticia"
ABERTURA = {
    ADMIN: "indicadores",
    HELENA: "inicio",
    IGOR: "inicio",
    LUCIA: "inicio",
    ANA: "inicio",
    BRUNO: "inicio",
    CARLA: "inicio",
    DIEGO: "inicio",
}
TZ = timezone(timedelta(hours=-3))
NOVEMBRO = datetime(2026, 11, 20, 12, tzinfo=TZ)


class Gateway:
    def complete(self, model_id, messages):  # pragma: no cover - "Início" não chama modelo
        raise AssertionError("a tela inicial não chama modelo")


@pytest.fixture(autouse=True)
def _env(monkeypatch):
    monkeypatch.delenv("SWITCH_USD_BRL", raising=False)
    monkeypatch.setenv("SWITCH_DEMO_PASSWORD", SENHA)
    monkeypatch.setenv("SWITCH_DEMO", "1")


@pytest.fixture
def client(tmp_path):
    return TestClient(create_app(db_path=tmp_path / "switch.db", gateway=Gateway(), api_key="k"))


def _cap(client, tokens, slug="financeiro"):
    assert como(client, ADMIN).put(f"/api/setores/{slug}/teto", json={"monthly_cap_tokens": tokens}).status_code == 200


def _limit(client, email, tokens, gestor=HELENA):
    response = como(client, gestor).put(f"/api/pessoas/{email}/limite", json={"monthly_limit_tokens": tokens})
    assert response.status_code == 200, response.text


def _event(client, email, event_type="turn", *, route="forte", tokens=0, at=NOVEMBRO):
    store = client.app.state.store
    person = store.user_by_email(email)
    store.add_event(
        user_id=person["id"],
        sector_id=person["sector_id"],
        event_type=event_type,
        route=route if event_type == "turn" else None,
        route_reason="nenhum dos dois" if event_type == "turn" else None,
        model_id=("strong-gemini" if route == "forte" else "local-qwen") if event_type == "turn" else None,
        prompt_tokens=tokens // 2,
        completion_tokens=tokens - tokens // 2,
        cost_usd=0.0123456 if event_type == "turn" and route == "forte" else 0.0,
        at=at,
    )


def _inicio(client, email):
    response = como(client, email).get("/api/inicio")
    assert response.status_code == 200, response.text
    return response.json()


def _count(client, event_type=None) -> int:
    sql = "SELECT COUNT(*) FROM usage_events"
    args: tuple = ()
    if event_type:
        sql += " WHERE event_type = ?"
        args = (event_type,)
    with sqlite3.connect(client.app.state.store.path) as con:
        return con.execute(sql, args).fetchone()[0]


# ------------------------------------------------------------------ critério 1
@pytest.mark.parametrize("email", list(ABERTURA))
def test_entering_brings_the_home_screen_of_the_profile(client, email):
    client.cookies.clear()
    response = client.post("/api/entrar", json={"email": email, "senha": SENHA})
    assert response.status_code == 200, response.text
    assert response.json()["pessoa"]["inicio"] == ABERTURA[email]
    assert client.get("/api/sessao").json()["pessoa"]["inicio"] == ABERTURA[email]


@pytest.mark.parametrize("email", list(ABERTURA))
def test_swapping_brings_the_home_screen_of_the_chosen_person(client, email):
    como(client, ADMIN)
    response = client.post("/api/trocar", json={"email": email})
    assert response.status_code == 200, response.text
    assert response.json()["pessoa"]["inicio"] == ABERTURA[email]
    assert client.get("/api/sessao").json()["pessoa"]["inicio"] == ABERTURA[email]


@pytest.mark.parametrize("quem", [ADMIN, ANA, HELENA])
def test_cast_brings_each_person_home_from_their_profile_not_the_viewer(client, quem):
    resposta = como(client, quem).get("/api/elenco")
    # Critério 33: só o administrador chama o elenco; a colaboradora e a gestora recebem 403.
    if quem != ADMIN:
        assert resposta.status_code == 403
        return
    elenco = resposta.json()["elenco"]
    assert {pessoa["email"]: pessoa["inicio"] for pessoa in elenco} == ABERTURA
    # O caso forte: o administrador abre em "indicadores", e a linha da Ana continua "inicio".
    ana = next(pessoa for pessoa in elenco if pessoa["email"] == ANA)
    assert ana["inicio"] == "inicio"


# ------------------------------------------------------------------ critério 5
def test_without_session_401_and_nothing_written(client):
    antes = _count(client)
    client.cookies.clear()
    response = client.get("/api/inicio")
    assert response.status_code == 401
    assert response.json()["detail"] == "Entre com seu e-mail e senha."
    assert _count(client) == antes


def test_admin_403_writes_one_access_denied_without_text(client):
    antes = _count(client, "access_denied")
    response = como(client, ADMIN).get("/api/inicio")
    assert response.status_code == 403
    assert response.json()["detail"] == "O administrador abre no painel de indicadores."
    assert _count(client, "access_denied") == antes + 1
    with sqlite3.connect(client.app.state.store.path) as con:
        row = con.execute(
            "SELECT u.email, e.route, e.total_tokens FROM usage_events e JOIN users u ON u.id = e.user_id "
            "WHERE e.event_type = 'access_denied' ORDER BY e.id DESC LIMIT 1"
        ).fetchone()
    assert row == (ADMIN, None, 0)


@pytest.mark.parametrize("email", [ANA, HELENA, LUCIA])
def test_colaborador_and_gestor_200_and_nothing_written(client, email):
    antes = _count(client)
    data = _inicio(client, email)
    assert data["perfil"] == ("colaborador" if email == ANA else "gestor")
    assert data["mes"] == "2026-11"
    assert (data["setor"] is None) == (email == ANA)  # o setor do gestor entra na S2 (critério 17)
    assert set(data) == {"perfil", "mes", "conta", "turnos", "vazio", "setor", "cotacao"}
    assert _count(client) == antes


# ------------------------------------------------------------------ critério 6
@pytest.mark.parametrize(
    "gasto, percentual, estado, aviso, mensagem",
    [
        (2000, 80, "aviso", WARNING, None),
        (1999, 79, "normal", None, None),  # o caso forte: a divisão é inteira
        (2500, 100, "bloqueio", WARNING, AT_LIMIT_COLAB),
    ],
)
def test_conta_follows_the_strong_spend_against_the_limit(client, gasto, percentual, estado, aviso, mensagem):
    _cap(client, 10000)
    _limit(client, ANA, 2500)
    _event(client, ANA, tokens=gasto)
    conta = _inicio(client, ANA)["conta"]
    assert conta["limite"] == 2500
    assert conta["gasto"] == gasto
    assert conta["percentual"] == percentual
    assert conta["estado"] == estado
    assert conta["aviso"] == aviso
    assert conta["mensagem"] == mensagem
    assert conta["texto"] == f"{gasto:,} / 2,500 tokens ({percentual}%)".replace(",", ".")


def test_conta_without_limit(client):
    conta = _inicio(client, ANA)["conta"]
    assert conta["estado"] == "sem_limite"
    assert conta["percentual"] is None
    assert conta["mensagem"] == COLAB_NO_LIMIT == "Seu gestor ainda não definiu o seu limite."


def test_conta_gestor_without_limit_uses_the_gestor_sentence(client):
    _cap(client, 10000)
    conta = _inicio(client, HELENA)["conta"]
    assert conta["estado"] == "sem_limite"
    assert conta["mensagem"] == GESTOR_NO_LIMIT


def test_conta_limit_zero_and_nothing_spent_is_blocked(client):
    _cap(client, 10000)
    _limit(client, ANA, 0)
    conta = _inicio(client, ANA)["conta"]
    assert conta["percentual"] == 100
    assert conta["estado"] == "bloqueio"


@pytest.mark.parametrize("email", [ANA, HELENA])
def test_conta_is_the_same_as_api_conta_without_cotacao(client, email, monkeypatch):
    monkeypatch.setenv("SWITCH_USD_BRL", "5,50")
    _cap(client, 10000)
    _limit(client, ANA, 2500)
    _limit(client, HELENA, 1000)
    _event(client, email, tokens=900)
    _event(client, email, route="simples", tokens=300)
    conta = como(client, email).get("/api/conta").json()
    conta.pop("cotacao")
    assert _inicio(client, email)["conta"] == conta


def _frase_em_uso(client, email):
    data = como(client, email).get("/api/uso").json()
    if "person" in data:
        return data["person"]["warning"]
    return next(p for s in data["sectors"] for p in s["people"] if p["email"] == email)["warning"]


@pytest.mark.parametrize(
    "email, gasto, frase",
    [
        (ANA, 1999, None),
        (ANA, 2000, WARNING),
        (ANA, 2499, WARNING),
        (ANA, 2500, AT_LIMIT_COLAB),
        (ANA, 3000, AT_LIMIT_COLAB),
        (HELENA, 1999, None),
        (HELENA, 2000, WARNING),
        (HELENA, 2500, AT_LIMIT_GESTOR),
        (HELENA, 3000, AT_LIMIT_GESTOR),
    ],
)
def test_uso_shows_the_same_limit_sentence_as_the_chat(client, email, gasto, frase):
    _cap(client, 10000)
    _limit(client, email, 2500)
    _event(client, email, tokens=gasto)
    conta = como(client, email).get("/api/conta").json()
    chat = {"aviso": conta["aviso"], "bloqueio": conta["mensagem"]}.get(conta["estado"])
    assert chat == frase
    assert _frase_em_uso(client, email) == frase


# ------------------------------------------------------------------ critério 7
def _seed_ana(client):
    for _ in range(2):
        _event(client, ANA, route="numero", tokens=100)
    _event(client, ANA, route="simples", tokens=100)
    for _ in range(3):
        _event(client, ANA, route="forte", tokens=100)


def test_turnos_by_route_with_total(client):
    _seed_ana(client)
    data = _inicio(client, ANA)
    assert data["turnos"] == {"numero": 2, "simples": 1, "forte": 3, "total": 6}
    assert data["vazio"] is False


def test_blocked_question_and_refused_attachment_are_not_turns(client):
    _seed_ana(client)
    _event(client, ANA, "blocked_by_limit")
    _event(client, ANA, "attachment_rejected")
    assert _inicio(client, ANA)["turnos"]["total"] == 6


def test_someone_else_turns_do_not_count(client):
    _seed_ana(client)
    for _ in range(5):
        _event(client, BRUNO, route="forte", tokens=100)
    assert _inicio(client, ANA)["turnos"] == {"numero": 2, "simples": 1, "forte": 3, "total": 6}
    assert _inicio(client, BRUNO)["turnos"] == {"numero": 0, "simples": 0, "forte": 5, "total": 5}


def test_turn_from_last_month_does_not_count(client, monkeypatch):
    _event(client, ANA, route="forte", tokens=100, at=NOVEMBRO)
    dezembro = datetime(2026, 12, 7, 12, tzinfo=TZ)

    class _Dezembro(datetime):
        @classmethod
        def now(cls, tz=None):
            value = dezembro if tz is None else dezembro.astimezone(tz)
            return cls.fromisoformat(value.isoformat())

    monkeypatch.setattr(switch.store, "datetime", _Dezembro)
    monkeypatch.setattr(switch.usage, "datetime", _Dezembro)
    data = _inicio(client, ANA)
    assert data["mes"] == "2026-12"
    assert data["turnos"] == {"numero": 0, "simples": 0, "forte": 0, "total": 0}
    assert data["vazio"] is True


def test_nobody_asked_is_empty(client):
    data = _inicio(client, ANA)
    assert data["turnos"] == {"numero": 0, "simples": 0, "forte": 0, "total": 0}
    assert data["vazio"] is True


def test_turnos_match_uso_for_colaborador_and_gestor(client):
    _seed_ana(client)
    _event(client, HELENA, route="simples", tokens=100)
    _event(client, HELENA, route="forte", tokens=100)
    uso_ana = como(client, ANA).get("/api/uso").json()["person"]["turns"]
    turnos_ana = _inicio(client, ANA)["turnos"]
    assert turnos_ana == {**uso_ana, "total": sum(uso_ana.values())}
    linha = next(
        p for p in como(client, HELENA).get("/api/uso").json()["sectors"][0]["people"] if p["email"] == HELENA
    )
    turnos_helena = _inicio(client, HELENA)["turnos"]
    assert turnos_helena == {**linha["turns"], "total": 2}
    assert turnos_helena["forte"] == 1


# ------------------------------------------------------------------ critério 8
def test_with_rate_every_usd_gets_brl_and_cotacao(client, monkeypatch):
    monkeypatch.setenv("SWITCH_USD_BRL", "5,50")
    _event(client, ANA, tokens=100)
    data = _inicio(client, ANA)
    assert data["cotacao"] == {"usd_brl": "5.50", "label": "R$ 5,50"}
    mes = data["conta"]["mes"]
    assert mes["cost_usd"] == "0.012346"
    assert mes["cost_brl"] == "0.067903"
    assert mes["cost_brl_label"] == "R$ 0,067903"


@pytest.mark.parametrize("valor", [None, "", "abc", "0", "-1", "5,50.1"])
def test_without_valid_rate_no_brl_and_cotacao_null(client, monkeypatch, valor):
    if valor is not None:
        monkeypatch.setenv("SWITCH_USD_BRL", valor)
    _event(client, ANA, tokens=100)
    data = _inicio(client, ANA)
    assert data["cotacao"] is None

    def keys(node):
        if isinstance(node, dict):
            for key, value in node.items():
                yield key
                yield from keys(value)
        elif isinstance(node, list):
            for item in node:
                yield from keys(item)

    assert not [key for key in keys(data) if "_brl" in key]


# ------------------------------------------------------------------ critério 17
SETOR_KEYS = {"nome", "nome_do", "slug", "teto", "distribuido", "reserva", "aviso_teto", "acima_80", "bloqueados", "sem_limite", "em_dia"}
# "faixa" entrou na versão da banca (critério 36, porta 1).
PESSOA_KEYS = {"nome", "email", "voce", "gasto", "limite", "percentual", "faixa", "texto"}


def _bonus(client, email, tokens, gestor=HELENA):
    response = como(client, gestor).post(f"/api/pessoas/{email}/bonus", json={"tokens": tokens})
    assert response.status_code == 200, response.text


def _uso_setor(client, email):
    return como(client, email).get("/api/uso").json()["sectors"][0]


def _same_as_uso(setor, uso):
    assert setor["nome"] == uso["name"]
    assert setor["slug"] == uso["slug"]
    assert setor["teto"] == uso["effective_cap_tokens"]
    assert setor["distribuido"] == uso["distributed_tokens"]
    assert setor["reserva"] == uso["reserve_tokens"]
    assert setor["aviso_teto"] == uso["cap_notice"]


def _helena_setor_10000(client):
    _cap(client, 10000)
    _limit(client, ANA, 2500)
    _limit(client, BRUNO, 2500)
    _limit(client, HELENA, 1000)


def test_setor_reserve_matches_uso(client):
    _helena_setor_10000(client)
    setor = _inicio(client, HELENA)["setor"]
    assert set(setor) == SETOR_KEYS
    assert (setor["nome"], setor["slug"]) == ("Financeiro", "financeiro")
    assert (setor["teto"], setor["distribuido"], setor["reserva"], setor["aviso_teto"]) == (10000, 6000, 4000, None)
    _same_as_uso(setor, _uso_setor(client, HELENA))


def test_setor_reserve_after_a_bonus_matches_uso(client):
    _helena_setor_10000(client)
    _bonus(client, ANA, 500)
    setor = _inicio(client, HELENA)["setor"]
    assert (setor["distribuido"], setor["reserva"]) == (6500, 3500)
    _same_as_uso(setor, _uso_setor(client, HELENA))


def test_setor_cap_includes_the_sector_bonus(client):
    _helena_setor_10000(client)
    response = como(client, ADMIN).post("/api/setores/financeiro/bonus", json={"tokens": 500})
    assert response.status_code == 200, response.text
    setor = _inicio(client, HELENA)["setor"]
    assert (setor["teto"], setor["distribuido"], setor["reserva"]) == (10500, 6000, 4500)
    _same_as_uso(setor, _uso_setor(client, HELENA))


def test_setor_without_cap(client):
    setor = _inicio(client, HELENA)["setor"]
    assert setor["teto"] is None
    assert setor["reserva"] is None
    assert setor["aviso_teto"] == "o administrador ainda não definiu o teto do setor"
    _same_as_uso(setor, _uso_setor(client, HELENA))


@pytest.mark.parametrize("email", [ANA, BRUNO, CARLA])
def test_colaborador_has_no_setor(client, email):
    _helena_setor_10000(client)
    assert _inicio(client, email)["setor"] is None


def test_lucia_sector_has_only_her(client):
    _cap(client, 3000, "rh")
    _limit(client, LUCIA, 1000, gestor=LUCIA)
    _event(client, LUCIA, tokens=500)
    setor = _inicio(client, LUCIA)["setor"]
    _same_as_uso(setor, _uso_setor(client, LUCIA))
    assert (setor["teto"], setor["distribuido"], setor["reserva"]) == (3000, 1000, 2000)
    assert (setor["acima_80"], setor["bloqueados"], setor["sem_limite"], setor["em_dia"]) == ([], [], [], 1)


# ------------------------------------------------------------------ critério 18
def _grupos(setor):
    """Em que grupo cada e-mail caiu; `em_dia` vem só como contagem."""
    found = {}
    for grupo in ("acima_80", "bloqueados", "sem_limite"):
        for pessoa in setor[grupo]:
            assert set(pessoa) == PESSOA_KEYS
            found.setdefault(pessoa["email"], []).append(grupo)
    return found


@pytest.mark.parametrize(
    "gasto, grupo",
    [
        (2000, "acima_80"),
        (1999, None),  # o caso forte: 79%, em dia
        (2499, "acima_80"),  # 99%: ainda não bloqueada
        (2500, "bloqueados"),
        (3000, "bloqueados"),  # só em bloqueados, não em acima_80
    ],
)
def test_ana_group_by_strong_spend(client, gasto, grupo):
    _helena_setor_10000(client)
    _event(client, ANA, tokens=gasto)
    setor = _inicio(client, HELENA)["setor"]
    grupos = _grupos(setor)
    assert grupos.get(ANA) == ([grupo] if grupo else None)
    # Bruno e Helena, com limite e sem gasto, estão em dia; a Ana também, quando não está listada.
    assert setor["em_dia"] == (3 if grupo is None else 2)
    assert sum(len(v) for v in grupos.values()) + setor["em_dia"] == 3


def test_limit_zero_and_nothing_spent_is_blocked(client):
    _helena_setor_10000(client)
    _limit(client, ANA, 0)
    assert _grupos(_inicio(client, HELENA)["setor"]) == {ANA: ["bloqueados"]}


def test_blocked_ana_gets_bonus_and_is_in_dia(client):
    _helena_setor_10000(client)
    _event(client, ANA, tokens=2500)
    assert _grupos(_inicio(client, HELENA)["setor"]) == {ANA: ["bloqueados"]}
    _bonus(client, ANA, 1000)
    setor = _inicio(client, HELENA)["setor"]
    assert _grupos(setor) == {}
    assert setor["em_dia"] == 3
    linha = next(p for p in _uso_setor(client, HELENA)["people"] if p["email"] == ANA)
    assert linha["percent"] == 71


def test_person_without_limit_is_sem_limite(client):
    _cap(client, 10000)
    _limit(client, ANA, 2500)
    _limit(client, HELENA, 1000)
    setor = _inicio(client, HELENA)["setor"]
    assert _grupos(setor) == {BRUNO: ["sem_limite"]}
    assert setor["em_dia"] == 2


def test_other_sector_never_appears(client):
    _helena_setor_10000(client)
    _cap(client, 10000, "juridico")
    _limit(client, CARLA, 1000, gestor=IGOR)
    _event(client, CARLA, tokens=1000)
    setor = _inicio(client, HELENA)["setor"]
    emails = set(_grupos(setor))
    assert CARLA not in emails and ADMIN not in emails
    assert setor["em_dia"] == 3
    # Para o Igor, a Carla está bloqueada.
    assert _grupos(_inicio(client, IGOR)["setor"])[CARLA] == ["bloqueados"]


def test_every_person_of_the_sector_in_exactly_one_group(client):
    _cap(client, 10000)
    _limit(client, ANA, 2500)
    _limit(client, HELENA, 1000)
    _event(client, ANA, tokens=2100)
    _event(client, HELENA, tokens=1000)
    setor = _inicio(client, HELENA)["setor"]
    assert _grupos(setor) == {ANA: ["acima_80"], HELENA: ["bloqueados"], BRUNO: ["sem_limite"]}
    assert setor["em_dia"] == 0


# ------------------------------------------------------------------ critério 19
def test_person_fields_and_voce(client):
    _cap(client, 10000)
    _limit(client, ANA, 2500)
    _limit(client, HELENA, 1000)
    _event(client, ANA, tokens=2000)
    _event(client, HELENA, tokens=1000)
    setor = _inicio(client, HELENA)["setor"]
    assert setor["acima_80"] == [
        {"nome": "Ana Lima", "email": ANA, "voce": False, "gasto": 2000, "limite": 2500, "percentual": 80, "faixa": "alta",
         "texto": "2.000 / 2.500 tokens (80%)"}
    ]
    assert setor["bloqueados"] == [
        {"nome": "Helena Prado", "email": HELENA, "voce": True, "gasto": 1000, "limite": 1000, "percentual": 100, "faixa": "bloqueio",
         "texto": "1.000 / 1.000 tokens (100%)"}
    ]
    assert setor["sem_limite"] == [
        {"nome": "Bruno Dias", "email": BRUNO, "voce": False, "gasto": 0, "limite": None, "percentual": None, "faixa": None,
         "texto": "sem limite definido"}
    ]


def test_limit_with_bonus_in_the_row(client):
    _helena_setor_10000(client)
    _bonus(client, ANA, 500)
    _event(client, ANA, tokens=2500)
    ana = _inicio(client, HELENA)["setor"]["acima_80"][0]
    assert (ana["limite"], ana["percentual"], ana["texto"]) == (3000, 83, "2.500 / 3.000 tokens (83%)")


def test_order_by_percent_desc(client):
    _helena_setor_10000(client)
    _event(client, ANA, tokens=2125)  # 85%
    _event(client, ANA, route="simples", tokens=5000)  # Ana tem mais tokens no total
    _event(client, BRUNO, tokens=2250)  # 90%
    assert [p["email"] for p in _inicio(client, HELENA)["setor"]["acima_80"]] == [BRUNO, ANA]


def test_tie_in_percent_by_name(client):
    _helena_setor_10000(client)
    _event(client, ANA, tokens=2100)
    _event(client, BRUNO, tokens=2100)
    _event(client, BRUNO, route="simples", tokens=5000)  # Bruno vem antes em "Uso", por tokens
    assert [p["email"] for p in _inicio(client, HELENA)["setor"]["acima_80"]] == [ANA, BRUNO]


def test_tie_in_bloqueados_by_name(client):
    _helena_setor_10000(client)
    _event(client, ANA, tokens=2500)
    _event(client, HELENA, tokens=1000)
    _event(client, HELENA, route="simples", tokens=5000)
    assert [p["email"] for p in _inicio(client, HELENA)["setor"]["bloqueados"]] == [ANA, HELENA]


def test_sem_limite_by_name(client):
    _event(client, HELENA, route="simples", tokens=5000)
    _event(client, BRUNO, route="simples", tokens=3000)
    setor = _inicio(client, HELENA)["setor"]
    assert [p["nome"] for p in setor["sem_limite"]] == ["Ana Lima", "Bruno Dias", "Helena Prado"]
    assert setor["em_dia"] == 0


# ------------------------------------------------------------------ critério 20
def test_only_the_strong_route_counts_for_groups(client):
    _helena_setor_10000(client)
    for _ in range(10):
        _event(client, ANA, route="simples", tokens=1000)
    setor = _inicio(client, HELENA)["setor"]
    assert _grupos(setor) == {}
    assert setor["em_dia"] == 3
    linha = next(p for p in _uso_setor(client, HELENA)["people"] if p["email"] == ANA)
    assert linha["spent_strong_tokens"] == 0


# ------------------------------------------------------------------ achados da banca, critérios 4 e 5
def test_conta_person_and_usage_label_have_the_thousands_point(client):
    _cap(client, 10000)
    _limit(client, ANA, 6200)
    _limit(client, BRUNO, 1000)
    _event(client, ANA, tokens=5405)
    _event(client, BRUNO, tokens=900)
    assert _inicio(client, ANA)["conta"]["texto"] == "5.405 / 6.200 tokens (87%)"
    setor = _inicio(client, HELENA)["setor"]
    linhas = {p["email"]: p["texto"] for grupo in setor.values() if isinstance(grupo, list) for p in grupo if isinstance(p, dict) and "texto" in p}
    assert linhas[ANA] == "5.405 / 6.200 tokens (87%)"
    assert linhas[BRUNO] == "900 / 1.000 tokens (90%)"
    pessoas = {p["email"]: p["percent_label"] for p in _uso_setor(client, HELENA)["people"]}
    assert pessoas[ANA] == "5.405 / 6.200 (87%) acima de 80%"
    assert pessoas[BRUNO] == "900 / 1.000 (90%) acima de 80%"
