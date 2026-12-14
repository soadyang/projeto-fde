"""A medição de capacidade da rota de número fica guardada, e a pesquisa e o README dizem o que ela mostra
(rodada `correcao-revisao-20261213`, S4, critérios 18 a 23).

`medicoes/capacidade-20261214.json` é a saída de `medicoes/capacidade.py`: o Ollama chamado direto, com as
seis perguntas da rota de número do conjunto sintético. Os testes refazem o resumo a partir das linhas e
conferem cada número escrito.
"""

import json
import math
import statistics
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
MEDICAO = ROOT / "medicoes" / "capacidade-20261214.json"
SCRIPT = ROOT / "medicoes" / "capacidade.py"
PESQUISA = ROOT / "docs" / "pesquisa-custo-maquina.md"
README = ROOT / "README.md"
GRUPOS = {"um_por_vez": "um por vez, duas rodadas", "5_juntos": "5 ao mesmo tempo", "10_juntos": "10 ao mesmo tempo"}
# A estimativa da pesquisa: 200 × 220 × 30% = 13.200 perguntas de número no mês, em 22 dias de 10 horas.
POR_HORA = 60


def _medicao() -> dict:
    return json.loads(MEDICAO.read_text(encoding="utf-8"))


def _r(valor: float, casas: int = 1) -> str:
    q = Decimal(str(valor)).quantize(Decimal(1).scaleb(-casas), rounding=ROUND_HALF_UP)
    inteiro, _, frac = f"{q:f}".partition(".")
    inteiro = f"{int(inteiro):,}".replace(",", ".")
    return f"{inteiro},{frac}" if frac else inteiro


def _resumo(chave: str) -> dict:
    medicao = _medicao()
    return next(t for t in medicao["testes"] if t["teste"] == GRUPOS[chave])


def _secao_capacidade() -> str:
    texto = PESQUISA.read_text(encoding="utf-8")
    return texto[texto.index("### Medido no notebook da demonstração"):texto.index("## Tabela-resumo")]


def test_the_measurement_and_its_script_are_stored_with_numbers_only():
    assert SCRIPT.is_file()
    medicao = _medicao()
    assert medicao["versao"]["version"] == "0.40.19" and medicao["modelo"] == "qwen2.5:7b"
    for linhas in medicao["linhas"].values():
        for linha in linhas:
            assert set(linha) == {"id", "parede_s", "tokens", "prompt_tokens", "geracao_s", "prompt_s", "carga_s", "total_s"}


@pytest.mark.parametrize("chave", GRUPOS)
def test_each_summary_is_what_its_lines_give(chave):
    linhas = _medicao()["linhas"][chave]
    resumo = _resumo(chave)
    paredes = sorted(l["parede_s"] for l in linhas)
    assert resumo["respostas"] == len(linhas)
    assert resumo["tokens"] == sum(l["tokens"] for l in linhas)
    assert resumo["mediana_s"] == round(statistics.median(paredes), 1)
    assert (resumo["min_s"], resumo["max_s"]) == (paredes[0], paredes[-1])
    assert abs(resumo["vazao_somada_tps"] - resumo["tokens"] / resumo["lote_s"]) < 0.01


def _linha_da_tabela(chave: str) -> str:
    r = _resumo(chave)
    vazao = f"{_r(r['vazao_somada_tps'])} tokens/s"
    if chave == "um_por_vez":
        return (
            f"| Uma por vez, duas rodadas | {r['respostas']}, média de {_r(r['media_tokens'], 0)} tokens | "
            f"mediana de {_r(r['mediana_s'])} s; de {_r(r['min_s'])} s a {_r(r['max_s'])} s | {vazao} |"
        )
    n = r["respostas"]
    return (
        f"| {n} ao mesmo tempo | {n}, {_r(r['tokens'], 0)} tokens no total | "
        f"mediana de {_r(r['mediana_s'])} s; o lote inteiro em {_r(r['lote_s'])} s | {vazao} |"
    )


@pytest.mark.parametrize("chave", GRUPOS)
def test_the_research_table_is_the_stored_measurement(chave):
    assert _linha_da_tabela(chave) in _secao_capacidade()


def test_the_research_says_the_requests_waited_in_line():
    secao = _secao_capacidade()
    assert "em paralelo" not in secao
    for chave in ("5_juntos", "10_juntos"):
        linhas = _medicao()["linhas"][chave]
        geracao = sum(l["geracao_s"] for l in linhas)
        lote = _resumo(chave)["lote_s"]
        # Um por vez: a soma do tempo de geração de cada resposta quase fecha o tempo do lote.
        assert 0.95 * lote <= geracao <= lote
        assert f"{len(linhas)} juntos: {_r(geracao)} s de geração, lote de {_r(lote)} s" in secao
    assert "um por vez" in secao


def test_the_research_says_the_13_12_run_has_no_saved_output():
    secao = _secao_capacidade()
    assert "medicoes/capacidade-20261214.json" in secao
    assert "A medição de 13/12/2026 não tem saída guardada, e os números dela não são usados aqui" in secao


def test_the_occupancy_estimate_uses_the_stored_mean():
    r = _resumo("um_por_vez")
    segundos = Decimal(str(r["media_tokens"])) / Decimal(str(r["vazao_somada_tps"]))
    ocupacao = segundos * POR_HORA / 3600 * 100
    secao = _secao_capacidade()
    assert (
        f"cada resposta ocupa a GPU por cerca de {_r(segundos)} s ({_r(r['media_tokens'], 0)} ÷ {_r(r['vazao_somada_tps'])})"
        in secao
    )
    assert f"em cerca de {_r(ocupacao, 0)}% da hora" in secao


def test_the_readme_gives_a_range_from_the_stored_measurement():
    r = _resumo("um_por_vez")
    dez = _resumo("10_juntos")
    texto = README.read_text(encoding="utf-8")
    assert "uma resposta leva uns 15 s" not in texto
    faixa = f"uma resposta leva de {math.floor(r['min_s'])} s a mais de {math.floor(r['max_s'] / 60)} minuto, {_r(r['mediana_s'], 0)} s na mediana"
    assert faixa in texto
    assert f"10 perguntas ao mesmo tempo terminam em quase {math.ceil(dez['lote_s'] / 60)} minutos" in texto
    assert "medição de 14/12/2026 em `medicoes/capacidade-20261214.json`" in texto
    segundos = Decimal(str(r["media_tokens"])) / Decimal(str(r["vazao_somada_tps"]))
    ocupacao = _r(segundos * POR_HORA / 3600 * 100, 0)
    assert f"Na média, 200 pessoas ocupariam essa GPU em cerca de {ocupacao}% da hora; é nos picos que a fila cresce. Por isso, numa empresa, a rota de número precisa de um servidor com GPU" in texto
