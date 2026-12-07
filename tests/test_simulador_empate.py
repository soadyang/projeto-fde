"""Simulador de retorno, S2: o ponto de empate do cenário (critérios 23 a 26)."""

import json
from pathlib import Path

import pytest

from switch.indicators import load_medicao
from tests.test_simulador import MEDICAO, _client, _sim

AVISO_SEM_CUSTO = "O arquivo da medição não traz o custo por token deste cenário."


@pytest.fixture(autouse=True)
def _no_env(monkeypatch):
    monkeypatch.delenv("SWITCH_USD_BRL", raising=False)
    monkeypatch.delenv("SWITCH_MACHINE_MONTHLY_USD", raising=False)


@pytest.fixture
def client(tmp_path):
    return _client(tmp_path)


def _tres(empate):
    ponto, (forte, simples) = empate["ponto"], empate["faixa"]
    return [(c["id"], c["rotulo"], c["tokens_mes"], c["turnos_mes"], c["perguntas_dia"]) for c in (ponto, forte, simples)]


def _medicao_cenarios(tmp_path, change):
    data = json.loads(MEDICAO.read_text(encoding="utf-8"))
    change(data["breakeven"]["scenarios"])
    path = tmp_path / "medicao-cenarios.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


# ---------------------------------------------------------------- 23: o ponto e a faixa
def test_empate_licenca_20(client):
    assert _tres(_sim(client, licenca_usd="20")["empate"]) == [
        ("mix", "mistura do conjunto, escolha do autor", 1759140, 2126, 97),
        ("forte", "100% na rota forte", 1054137, 1274, 58),
        ("simples", "100% na rota simples", 13616747, 16458, 748),
    ]


def test_empate_licenca_30_bate_com_o_relatorio(client):
    # medicoes/20261130T081633329158.md:432-434: o segundo número de cada faixa é o de US$ 30.
    assert _tres(_sim(client, licenca_usd="30")["empate"]) == [
        ("mix", "mistura do conjunto, escolha do autor", 2638710, 3189, 145),
        ("forte", "100% na rota forte", 1581205, 1911, 87),
        ("simples", "100% na rota simples", 20425121, 24687, 1122),
    ]


def test_empate_igual_ao_relatorio_nas_duas_licencas(client):
    report = json.loads(MEDICAO.read_text(encoding="utf-8"))["breakeven"]["scenarios"]
    for index, licenca in enumerate(("20", "30")):
        empate = _sim(client, licenca_usd=licenca)["empate"]
        shown = {c["id"]: c for c in [empate["ponto"], *empate["faixa"]]}
        for scenario in report:
            point = scenario["points"][index]
            assert shown[scenario["id"]]["tokens_mes"] == point["tokens"]
            assert shown[scenario["id"]]["turnos_mes"] == point["turns"]


def test_empate_rotulos_prontos(client):
    ponto = _sim(client)["empate"]["ponto"]
    assert ponto["tokens_mes_label"] == "1.759.140"
    assert ponto["turnos_mes_label"] == "2.126"
    assert ponto["perguntas_dia_label"] == "97"
    assert ponto["aviso"] is None
    simples = _sim(client, licenca_usd="30")["empate"]["faixa"][1]
    assert simples["perguntas_dia_label"] == "1.122"


def test_empate_perguntas_dia_arredonda_turnos_sobre_22(client):
    # 2.126 / 22 = 96,6 -> 97; 1.274 / 22 = 57,9 -> 58; 3.189 / 22 = 144,95 -> 145
    assert _sim(client)["empate"]["ponto"]["perguntas_dia"] == 97
    assert _sim(client)["empate"]["faixa"][0]["perguntas_dia"] == 58
    assert _sim(client, licenca_usd="30")["empate"]["ponto"]["perguntas_dia"] == 145


def test_empate_segue_a_licenca_com_centavos(client):
    a = _sim(client, licenca_usd="24,90")["empate"]["ponto"]
    b = _sim(client, licenca_usd="24.90")["empate"]["ponto"]
    assert a == b
    assert 1759140 < a["tokens_mes"] < 2638710


# ---------------------------------------------------------------- 24: a situação
def test_situacao_96_abaixo(client):
    r = _sim(client, licenca_usd="20", perguntas_dia="96")["resultado"]
    assert r["uso_pessoa_label"] == "US$ 19,87"
    assert r["situacao"] == "abaixo"
    assert r["frase"] == "Neste cenário o pago por uso custa US$ 19,87 por pessoa no mês, abaixo da licença de US$ 20,00."


def test_situacao_97_acima(client):
    r = _sim(client, licenca_usd="20", perguntas_dia="97")["resultado"]
    assert r["uso_pessoa_label"] == "US$ 20,07"
    assert r["situacao"] == "acima"
    assert r["frase"] == "Neste cenário o pago por uso custa US$ 20,07 por pessoa no mês, acima da licença de US$ 20,00."


def test_situacao_cenario_inicial_abaixo(client):
    r = _sim(client)["resultado"]
    assert r["situacao"] == "abaixo"
    assert r["frase"] == "Neste cenário o pago por uso custa US$ 2,07 por pessoa no mês, abaixo da licença de US$ 20,00."


def test_situacao_no_ponto(client):
    # 1 pergunta por dia: 22 x 0,0094063 = 0,2069 -> US$ 0,21, igual à licença de US$ 0,21.
    r = _sim(client, licenca_usd="0,21", perguntas_dia="1")["resultado"]
    assert r["situacao"] == "no ponto"
    assert r["frase"] == "Neste cenário o pago por uso custa US$ 0,21 por pessoa no mês, igual à licença de US$ 0,21."
    assert _sim(client, licenca_usd="0,22", perguntas_dia="1")["resultado"]["situacao"] == "abaixo"
    assert _sim(client, licenca_usd="0,20", perguntas_dia="1")["resultado"]["situacao"] == "acima"


def test_situacao_nao_depende_de_pessoas(client):
    um = _sim(client, pessoas="1", perguntas_dia="97")["resultado"]
    muitos = _sim(client, pessoas="100.000", perguntas_dia="97")["resultado"]
    assert um["situacao"] == muitos["situacao"] == "acima"
    assert um["frase"] == muitos["frase"]


# ---------------------------------------------------------------- 25: só a licença muda o empate
@pytest.mark.parametrize(
    "a, b",
    [
        ({"pessoas": "1"}, {"pessoas": "100000"}),
        ({"perguntas_dia": "1"}, {"perguntas_dia": "1000"}),
        ({"pessoas": "7", "perguntas_dia": "3"}, {"pessoas": "100.000", "perguntas_dia": "999"}),
    ],
)
def test_empate_depende_so_da_licenca(client, a, b):
    for licenca in ("20", "30", "0,01", "1000"):
        assert _sim(client, licenca_usd=licenca, **a)["empate"] == _sim(client, licenca_usd=licenca, **b)["empate"]


def test_empate_muda_com_a_licenca(client):
    assert _sim(client, licenca_usd="20")["empate"] != _sim(client, licenca_usd="21")["empate"]


def test_empate_igual_com_a_maquina_informada(tmp_path, monkeypatch):
    client = _client(tmp_path)
    sem = _sim(client)
    monkeypatch.setenv("SWITCH_MACHINE_MONTHLY_USD", "500")
    assert _sim(client) == sem


# ---------------------------------------------------------------- 26: sem custo por token
def test_cenario_sem_custo_por_token(tmp_path):
    def sem_simples(scenarios):
        for s in scenarios:
            if s["id"] == "simples":
                del s["cost_per_token"]

    empate = _sim(_client(tmp_path, _medicao_cenarios(tmp_path, sem_simples)))["empate"]
    simples = empate["faixa"][1]
    assert simples["id"] == "simples" and simples["rotulo"] == "100% na rota simples"
    assert simples["aviso"] == AVISO_SEM_CUSTO
    assert simples["tokens_mes"] is None and simples["turnos_mes"] is None and simples["perguntas_dia"] is None
    assert simples["tokens_mes_label"] is None and simples["perguntas_dia_label"] is None
    assert (empate["ponto"]["tokens_mes"], empate["ponto"]["perguntas_dia"]) == (1759140, 97)
    assert (empate["faixa"][0]["tokens_mes"], empate["faixa"][0]["perguntas_dia"]) == (1054137, 58)


@pytest.mark.parametrize("valor", [0, "0", "0.0", "abc", None, "NaN"])
def test_cenario_com_custo_zero_ou_ilegivel(tmp_path, valor):
    def mix_zero(scenarios):
        for s in scenarios:
            if s["id"] == "mix":
                s["cost_per_token"] = valor

    body = _sim(_client(tmp_path, _medicao_cenarios(tmp_path, mix_zero)))
    assert body["empate"]["ponto"]["aviso"] == AVISO_SEM_CUSTO
    assert body["empate"]["ponto"]["perguntas_dia"] is None
    assert body["empate"]["faixa"][0]["perguntas_dia"] == 58
    # O resto da resposta continua calculado: o custo por turno não vem do custo por token.
    assert body["resultado"]["uso_total_label"] == "US$ 413,88"
    assert body["nao_medido"] is None


def test_arquivo_sem_cenarios(tmp_path):
    def nenhum(scenarios):
        scenarios.clear()

    body = _sim(_client(tmp_path, _medicao_cenarios(tmp_path, nenhum)))
    assert [c["aviso"] for c in [body["empate"]["ponto"], *body["empate"]["faixa"]]] == [AVISO_SEM_CUSTO] * 3
    assert body["resultado"]["situacao"] == "abaixo"


def test_load_medicao_le_o_custo_por_token():
    custo = load_medicao(MEDICAO)["custo_token"]
    assert set(custo) == {"forte", "simples", "mix"}
    assert str(custo["mix"]) == "0.00001136919078987127575995648758"


def test_sem_medicao_empate_nulo(tmp_path):
    body = _sim(_client(tmp_path, tmp_path / "nao-existe.json"))
    assert body["empate"] is None and body["resultado"] is None


def test_empate_com_cotacao_nao_ganha_real(tmp_path, monkeypatch):
    monkeypatch.setenv("SWITCH_USD_BRL", "5,50")
    body = _sim(_client(tmp_path))
    assert not any(key.endswith("_brl") for c in [body["empate"]["ponto"], *body["empate"]["faixa"]] for key in c)
    assert body["resultado"]["frase"].endswith("abaixo da licença de US$ 20,00.")
