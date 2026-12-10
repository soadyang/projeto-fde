"""S4 da versão da banca: os casos de avaliação dizem de onde vieram (critérios 28 a 30)."""

import json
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
    assert [caso["id"] for caso in novos] == [f"E{n}" for n in range(23, 30)]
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
