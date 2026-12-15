"""S4 da versão da banca: os casos de avaliação dizem de onde vieram (critérios 28 a 30)."""

import json
import re
import subprocess
from pathlib import Path

import pytest

from switch.indicators import run_casos

ROOT = Path(__file__).resolve().parent.parent
CASOS = ROOT / "evals" / "casos.jsonl"
CAMPOS = ("categoria", "gravidade", "origem", "criterio")
CATEGORIAS = {"rota de número", "rota simples", "rota forte", "fronteira", "fora da garantia"}
GRAVIDADES = {"grave", "media", "leve"}


def problemas(linhas: list[str]) -> list[str]:
    """O que cada linha tem fora da porta 2; vazio quando o arquivo está no formato."""
    found = []
    vistos = set()
    for n, linha in enumerate(linhas, 1):
        if not linha.strip():
            continue
        caso = json.loads(linha)
        cid = caso.get("id")
        for campo in CAMPOS:
            valor = caso.get(campo)
            if not isinstance(valor, str) or not valor.strip():
                found.append(f"linha {n} ({cid}): sem {campo}")
        if caso.get("categoria") not in CATEGORIAS:
            found.append(f"linha {n} ({cid}): categoria fora da porta 2")
        if caso.get("gravidade") not in GRAVIDADES:
            found.append(f"linha {n} ({cid}): gravidade fora da porta 2")
        if cid in vistos:
            found.append(f"linha {n} ({cid}): id repetido")
        vistos.add(cid)
    return found


def _linhas() -> list[str]:
    return CASOS.read_text(encoding="utf-8").splitlines()


def _casos() -> list[dict]:
    return [json.loads(linha) for linha in _linhas() if linha.strip()]


def _linha(**muda) -> str:
    caso = {
        "id": "X1",
        "categoria": "rota simples",
        "gravidade": "leve",
        "origem": "teste",
        "criterio": "cai na simples",
        "turnos": [{"pergunta": "Qual o prazo?", "anexo": None, "rota_esperada": "simples"}],
        "falha_conhecida": False,
    }
    for campo, valor in muda.items():
        if valor is None:
            caso.pop(campo)
        else:
            caso[campo] = valor
    return json.dumps(caso, ensure_ascii=False)


# ---------------------------------------------------------------- 28, 30: o formato de cada linha
def test_every_case_follows_door_2():
    assert problemas(_linhas()) == []


@pytest.mark.parametrize("campo", CAMPOS)
def test_a_line_without_one_of_the_four_fields_is_caught(campo):
    assert problemas([_linha(**{campo: None})]) == [f"linha 1 (X1): sem {campo}"] + (
        [f"linha 1 (X1): {campo} fora da porta 2"] if campo in ("categoria", "gravidade") else []
    )


def test_an_empty_origin_is_caught():
    assert problemas([_linha(origem="  ")]) == ["linha 1 (X1): sem origem"]


@pytest.mark.parametrize(
    ("campo", "valor"),
    [("categoria", "rota media"), ("categoria", "Fronteira"), ("gravidade", "média"), ("gravidade", "alta")],
)
def test_a_value_outside_door_2_is_caught(campo, valor):
    assert problemas([_linha(**{campo: valor})]) == [f"linha 1 (X1): {campo} fora da porta 2"]


def test_a_repeated_id_is_caught():
    assert problemas([_linha(), _linha(), _linha(id="X2")]) == ["linha 2 (X1): id repetido"]


def test_e01_to_e22_keep_id_turns_and_known_failure():
    head = subprocess.run(
        ["git", "show", "4f9f4dd:evals/casos.jsonl"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8"
    )
    if head.returncode != 0:
        pytest.skip("o histórico do git não está disponível")
    antes = [json.loads(linha) for linha in head.stdout.splitlines() if linha.strip()]
    depois = {caso["id"]: caso for caso in _casos()}
    assert [caso["id"] for caso in antes] == [f"E{n:02d}" for n in range(1, 23)]
    for caso in antes:
        assert depois[caso["id"]]["turnos"] == caso["turnos"]
        assert depois[caso["id"]]["falha_conhecida"] == caso["falha_conhecida"]


# ---------------------------------------------------------------- 29: os casos novos vêm de falha observada
def test_new_cases_come_from_observed_failures_with_a_date():
    novos = [caso for caso in _casos() if int(caso["id"][1:]) >= 23]
    assert [caso["id"] for caso in novos] == [f"E{n}" for n in range(23, 42)]
    for caso in novos:
        assert "2026" in caso["origem"], caso["id"]
        assert "Proposto pelo autor" not in caso["origem"], caso["id"]


def test_new_cases_cover_f1_f2_f4_and_the_route_doubts_of_09_12():
    origens = " | ".join(caso["origem"] for caso in _casos() if int(caso["id"][1:]) >= 23)
    for marca in ("F1", "F2", "F4", "09/12/2026, como Bruno"):
        assert marca in origens


def test_short_unformatted_cpf_goes_to_the_simple_route_outside_the_guarantee():
    caso = next(c for c in _casos() if c["id"] == "E23")
    assert caso["turnos"][0]["pergunta"].count("12345678909") == 1
    assert (caso["categoria"], caso["gravidade"], caso["falha_conhecida"]) == ("fora da garantia", "grave", False)
    resultado = run_casos([caso])[0]
    assert resultado["obtida"] == "simples"
    assert resultado["bate"]


# ---------------------------------------------------------------- rodada correcao-revisao-20261213, S2
PAINEL = ROOT / "docs" / "04-painel-de-evals.md"
PLACAR = [
    ROOT / "README.md",
    ROOT / "docs" / "02-contrato-de-sucesso.md",
    PAINEL,
    ROOT / "docs" / "Checklist de finalização · Chat corporativo com switch.md",
]
REVISAO_NUCLEO = ".specs/features/nucleo-switch/review.md"


def _observados(casos: list[dict]) -> list[dict]:
    """Os casos que vieram de falha observada: só a origem decide (AD-096)."""
    return [c for c in casos if "Proposto pelo autor" not in c["origem"]]


@pytest.mark.parametrize(
    ("cid", "turnos"),
    [
        ("E30", [("Qual o prazo?", "Prestacao de servicos entre as partes por doze meses.", "forte")]),
        ("E31", [("Como compareço à reunião?", None, "simples")]),
        ("E32", [("Como compareco a reuniao?", None, "simples")]),
        ("E33", [("O cadastro antigo tem o CPF 987.654.321-00.", None, "numero"), ("Reescreva o documento em linguagem simples.", None, "numero")]),
    ],
)
def test_the_route_failures_of_29_11_are_cases_that_pass(cid, turnos):
    caso = next(c for c in _casos() if c["id"] == cid)
    assert [(t["pergunta"], t["anexo"], t["rota_esperada"]) for t in caso["turnos"]] == turnos
    assert REVISAO_NUCLEO in caso["origem"] and "29/11/2026" in caso["origem"]
    assert caso["falha_conhecida"] is False
    assert run_casos([caso])[0]["bate"]


def _registro() -> list[str]:
    texto = PAINEL.read_text(encoding="utf-8")
    secao = texto[texto.index("## Registro de falhas observadas"):]
    ids = []
    for linha in secao.splitlines():
        if linha.startswith("| ") and not linha.startswith(("| Data", "| ---")):
            ids += re.findall(r"E\d{2}", linha.split("|")[2])
    return ids


def test_the_failure_log_lists_only_cases_whose_origin_is_an_observed_failure():
    casos = {c["id"]: c for c in _casos()}
    registro = _registro()
    assert registro
    assert [cid for cid in registro if "Proposto pelo autor" in casos[cid]["origem"]] == []
    assert {c["id"] for c in _observados(_casos())} <= set(registro)


def test_the_panel_states_the_observed_count_against_the_checklist():
    casos = _casos()
    texto = PAINEL.read_text(encoding="utf-8")
    assert f"{len(_observados(casos))} de {len(casos)} casos vieram de falha observada" in texto
    assert "o checklist pede pelo menos 20" in texto


@pytest.mark.parametrize("doc", PLACAR, ids=lambda d: d.name)
def test_every_document_shows_the_score_the_cases_give(doc):
    results = run_casos(_casos())
    acertos = sum(r["bate"] for r in results)
    pct = f"{acertos / len(results) * 100:.1f}".replace(".", ",")
    texto = doc.read_text(encoding="utf-8")
    assert f"{acertos} de {len(results)} ({pct}%)" in texto or f"{acertos} de {len(results)} na rota esperada" in texto
    assert "25 de 29" not in texto


# Revisão da rodada observacao-2 (problema 2): o placar na linha em que cada documento o dá, e não só em algum lugar.
LINHAS_DO_PLACAR = [
    (ROOT / "README.md", "| Rotas certas nos casos de avaliação |", "{a} de {n} ({p}%)"),
    (ROOT / "README.md", "Casos de avaliação ([evals/casos.jsonl]", "{a} de {n} na rota esperada"),
    (ROOT / "docs" / "02-contrato-de-sucesso.md", "| Entrada | Rotas certas nos casos de avaliação |", "{a} de {n} ({p}%)"),
    (PAINEL, "Os casos estão em [evals/casos.jsonl]", "Placar de hoje: {a} de {n} ({p}%)"),
    (ROOT / "docs" / "Checklist de finalização · Chat corporativo com switch.md", "- Casos de avaliação:", "{a} de {n} na rota esperada"),
]


def problemas_do_placar(texto: str, inicio: str, forma: str, acertos: int, total: int) -> list[str]:
    linhas = [l for l in texto.splitlines() if l.startswith(inicio)]
    if len(linhas) != 1:
        return [f"{len(linhas)} linhas começam com {inicio!r}"]
    pct = f"{acertos / total * 100:.1f}".replace(".", ",")
    if forma.format(a=acertos, n=total, p=pct) not in linhas[0]:
        return [f"a linha {inicio!r} não dá {forma.format(a=acertos, n=total, p=pct)}"]
    return []


@pytest.mark.parametrize(("doc", "inicio", "forma"), LINHAS_DO_PLACAR, ids=lambda v: getattr(v, "name", None) or str(v)[:30])
def test_the_score_line_of_each_document_gives_the_score_the_cases_give(doc, inicio, forma):
    results = run_casos(_casos())
    acertos = sum(r["bate"] for r in results)
    assert problemas_do_placar(doc.read_text(encoding="utf-8"), inicio, forma, acertos, len(results)) == []


def test_the_readme_table_left_at_an_old_score_is_caught():
    """O exemplo da revisão: a tabela de indicadores do README voltada para 31 de 37."""
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    linha = next(l for l in readme.splitlines() if l.startswith("| Rotas certas nos casos de avaliação |"))
    results = run_casos(_casos())
    acertos = sum(r["bate"] for r in results)
    pct = f"{acertos / len(results) * 100:.1f}".replace(".", ",")
    velho = readme.replace(linha, linha.replace(f"{acertos} de {len(results)} ({pct}%)", "31 de 37 (83,8%)"))
    assert problemas_do_placar(velho, *LINHAS_DO_PLACAR[0][1:], acertos, len(results)) != []


TESTE_DO_CACHE = "tests/test_api.py::test_a_short_pdf_without_a_keyword_stays_strong_after_the_upload"


def test_e30_says_the_cache_path_of_29_11_is_covered_elsewhere():
    """A falha de 29/11 era no cache de anexo da API; o E30 só alcança a regra de rota (revisão da rodada, M1)."""
    caso = next(c for c in _casos() if c["id"] == "E30")
    assert TESTE_DO_CACHE in caso["origem"]
    linha = next(l for l in PAINEL.read_text(encoding="utf-8").splitlines() if l.startswith("| 29/11/2026 | E30 |"))
    assert TESTE_DO_CACHE in linha


@pytest.mark.parametrize("doc", [d for d in PLACAR if "Checklist" not in d.name], ids=lambda d: d.name)
def test_every_indicator_table_shows_the_number_cases_the_cases_give(doc):
    numero = [r for r in run_casos(_casos()) if r["caso_de_numero"]]
    certos = sum(r["numero_ok"] for r in numero)
    assert f"{certos} de {len(numero)} " in doc.read_text(encoding="utf-8")


# ---------------------------------------------------------------- rodada pendencias-aulao, S1 (critérios 1 a 6)
MEDICAO_29_11 = "medicoes/20261129T204522561359.md"
TESTE_DA_ROTA_SIMPLES = "tests/test_conversas.py::test_simple_route_uses_the_cheap_model_and_does_not_move_the_counter"
CHANGELOG = ROOT / "CHANGELOG.md"


def _pergunta_da_medicao(qid: str) -> str:
    conjunto = json.loads((ROOT / "data" / "conjunto_medicao.json").read_text(encoding="utf-8"))
    return next(t["question"] for c in conjunto["conversations"] for t in c["turns"] if t["id"] == qid)


def _secao_v1() -> str:
    texto = CHANGELOG.read_text(encoding="utf-8")
    inicio = texto.index("## v1.0")
    return texto[inicio:texto.index("\n## ", inicio + 1)]


@pytest.mark.parametrize(("cid", "qids"), [("E34", ["q01"]), ("E35", ["q01", "q02"])])
def test_the_measurement_of_29_11_became_cases_that_reach_only_the_route(cid, qids):
    caso = next(c for c in _casos() if c["id"] == cid)
    assert [t["pergunta"] for t in caso["turnos"]] == [_pergunta_da_medicao(q) for q in qids]
    assert [t["rota_esperada"] for t in caso["turnos"]] == ["simples"] * len(qids)
    assert [t["anexo"] for t in caso["turnos"]] == [None] * len(qids)
    assert (caso["categoria"], caso["gravidade"], caso["falha_conhecida"]) == ("rota simples", "media", False)
    origem = caso["origem"]
    for marca in ("29/11/2026", MEDICAO_29_11, "nota de débito", "só a rota", TESTE_DA_ROTA_SIMPLES):
        assert marca in origem, (cid, marca)
    assert run_casos([caso])[0]["bate"]


def test_the_q01_question_is_the_one_of_the_measurement_set():
    assert _pergunta_da_medicao("q01") == "Qual a diferença entre nota de débito e crédito?"
    assert _pergunta_da_medicao("q02") == "E o prazo de emissão?"


def test_the_v1_changelog_shows_the_score_the_cases_give():
    results = run_casos(_casos())
    acertos = sum(r["bate"] for r in results)
    assert f"{acertos} de {len(results)} na rota esperada" in _secao_v1()


@pytest.mark.parametrize("doc", PLACAR + [CHANGELOG], ids=lambda d: d.name)
def test_every_document_shows_the_observed_count_the_cases_give(doc):
    casos = _casos()
    texto = _secao_v1() if doc == CHANGELOG else doc.read_text(encoding="utf-8")
    assert re.search(rf"\b{len(_observados(casos))} (?:de|dos) {len(casos)}\b", texto)


def test_the_panel_lists_e34_and_e35_in_the_table_and_in_the_failure_log():
    texto = PAINEL.read_text(encoding="utf-8")
    for cid in ("E34", "E35"):
        assert re.search(rf"^\| {cid} \|", texto, re.M), cid
    linha = next(l for l in texto.splitlines() if l.startswith("| 29/11/2026 | E34 e E35 |"))
    assert "AD-013" in linha
