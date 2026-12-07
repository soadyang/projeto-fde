"""Simulador de retorno, passe de correção (review.md P2 a P4): regras que os testes da S1 e da S2 não seguravam."""

import json

from tests.test_simulador import ADMIN, MEDICAO, _client, _no_env, _sim, client  # noqa: F401 (fixtures)
from tests.sessao import como


def _medicao_alterada(tmp_path, change, calls=20):
    data = json.loads(MEDICAO.read_text(encoding="utf-8"))
    data["passes"]["B"]["calls"] = data["passes"]["B"]["calls"][:calls]
    change(data)
    path = tmp_path / "medicao-correcao.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def _turn_card(client):
    panel = como(client, ADMIN).get("/api/indicadores").json()
    return next(card for card in panel["indicadores"] if card["id"] == "custo_turno")


# ---------------------------------------------------------------- P3: turno médio do arquivo (critérios 2 e 4)
def test_turno_medio_sai_do_arquivo(tmp_path):
    def change(data):
        data["breakeven"]["avg_turn_tokens"] = 640.6

    client = _client(tmp_path, medicao_path=_medicao_alterada(tmp_path, change))
    body = _sim(client)
    assert body["premissas"]["turno_medio_tokens"] == _turn_card(client)["turno_medio_tokens"] == 641
    assert body["avisos"][2] == (
        "O custo por turno vem de um conjunto de 20 perguntas, com turno médio de 641 tokens, "
        "que não passou por PDF longo."
    )


# ---------------------------------------------------------------- P3: percentual arredondado, não cortado (critério 1)
def test_percentual_arredonda_a_fracao_acima_de_meio(client):
    # 15 perguntas, licença 20: 330 turnos x 0,0094063 = US$ 3,104079; 15,52% vira 16%, não 15%.
    r = _sim(client, pessoas="1", licenca_usd="20", perguntas_dia="15")["resultado"]
    assert r["uso_total_usd"] == "3.104079"
    assert r["percentual"] == 16
    assert r["percentual_label"] == "16%"


# ---------------------------------------------------------------- P3 e P4: a origem sai do arquivo
def test_origem_traz_o_numero_de_perguntas_do_arquivo(tmp_path):
    client = _client(tmp_path, medicao_path=_medicao_alterada(tmp_path, lambda data: None, calls=10))
    assert _sim(client)["premissas"]["origem"] == "conjunto de 10 perguntas pelo switch, medição de 30/11/2026"


def test_data_da_medicao_sai_do_run_id(tmp_path):
    def change(data):
        data["run_id"] = "20270315T101112131415"

    client = _client(tmp_path, medicao_path=_medicao_alterada(tmp_path, change))
    assert _sim(client)["premissas"]["origem"] == "conjunto de 20 perguntas pelo switch, medição de 15/03/2027"


def test_sem_run_id_legivel_a_origem_fica_sem_data(tmp_path):
    for run_id in (None, "abc", "20271399T000000000000"):

        def change(data, run_id=run_id):
            if run_id is None:
                data.pop("run_id")
            else:
                data["run_id"] = run_id

        client = _client(tmp_path, medicao_path=_medicao_alterada(tmp_path, change))
        body = _sim(client)
        assert body["premissas"]["origem"] == "conjunto de 20 perguntas pelo switch", run_id
        assert body["resultado"]["uso_total_label"] == "US$ 413,88"


# ---------------------------------------------------------------- P2: singular no ponto e na faixa (critérios 27 e 28)
def test_uma_pergunta_por_dia_no_singular(client):
    empate = _sim(client, licenca_usd="0,21", perguntas_dia="1")["empate"]
    ponto, (forte, simples) = empate["ponto"], empate["faixa"]
    assert (ponto["perguntas_dia_label"], ponto["perguntas_dia_unidade"]) == ("1", "pergunta por pessoa por dia")
    assert (forte["perguntas_dia_label"], forte["perguntas_dia_unidade"]) == ("1", "pergunta por pessoa por dia")
    assert (simples["perguntas_dia_label"], simples["perguntas_dia_unidade"]) == ("8", "perguntas por pessoa por dia")


def test_plural_no_cenario_inicial(client):
    empate = _sim(client)["empate"]
    for cenario in [empate["ponto"], *empate["faixa"]]:
        assert cenario["perguntas_dia_unidade"] == "perguntas por pessoa por dia"


def test_sem_custo_por_token_sem_unidade(tmp_path):
    def change(data):
        for scenario in data["breakeven"]["scenarios"]:
            if scenario["id"] == "simples":
                scenario.pop("cost_per_token")

    client = _client(tmp_path, medicao_path=_medicao_alterada(tmp_path, change))
    simples = _sim(client)["empate"]["faixa"][1]
    assert simples["perguntas_dia_unidade"] is None
    assert simples["aviso"] == "O arquivo da medição não traz o custo por token deste cenário."
