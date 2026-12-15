"""Rodada pendencias-aulao, S4: o checklist do aulão, item por item (critérios 28 a 33)."""

import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
CHECKLIST = ROOT / "docs" / "Checklist de finalização · Chat corporativo com switch.md"
SECAO = "## Checklist do aulão, antes da tag"
# Os seis itens da página 12 do aulão, na ordem da página.
ITENS = [
    "Alguém de fora entende o projeto lendo só a primeira tela do README",
    "O sistema roda seguindo a seção Como rodar, sem a sua ajuda",
    "Cada indicador tem baseline, meta e valor medido",
    "O painel de evals tem pelo menos 20 casos vindos de falhas observadas",
    "O case está em docs/, assinado quando for operação real",
    "A seção Equipe diz quem é dono de cada entrega",
]
SITUACOES = {"cumprido", "não cumprido", "fica para o fechamento"}
SESSOES = sorted((ROOT / "medicoes").glob("observacao-*.json"))


def _linhas(texto: str) -> list[list[str]]:
    secao = texto[texto.index(SECAO):]
    secao = secao[: secao.index("\n## ", 1)] if "\n## " in secao[1:] else secao
    linhas = [l for l in secao.splitlines() if l.startswith("| ") and not l.startswith(("| # |", "| ---"))]
    return [[c.strip() for c in l.strip("|").split("|")] for l in linhas]


def problemas(texto: str, casos: list[dict]) -> list[str]:
    """O que a seção tem fora do critério 33; vazio quando ela está certa."""
    if SECAO not in texto:
        return ["sem a seção"]
    linhas = _linhas(texto)
    found = []
    if [l[1] for l in linhas] != ITENS:
        found.append("os seis itens fora da ordem da página ou faltando")
    for l in linhas:
        if l[2] not in SITUACOES or not l[3]:
            found.append(f"item {l[0]} sem situação ou sem prova")
    vinte = next((l for l in linhas if l[1] == ITENS[3]), None)
    if vinte:
        observados = sum("Proposto pelo autor" not in c["origem"] for c in casos)
        contagens = re.findall(r"(\d+) de (\d+) casos", vinte[3])
        if contagens != [(str(observados), str(len(casos)))]:
            found.append("a contagem dos casos de falha observada difere da que evals/casos.jsonl dá")
        # observacao-2, critério 25: "cumprido" só com 20 ou mais, e a linha nomeia cada sessão.
        if vinte[2] != ("cumprido" if observados >= 20 else "não cumprido"):
            found.append("a situação do item 4 não segue a contagem contra os 20")
        for sessao in SESSOES:
            if f"medicoes/{sessao.name}" not in vinte[3]:
                found.append(f"o item 4 não nomeia medicoes/{sessao.name}")
    return found


def _casos() -> list[dict]:
    texto = (ROOT / "evals" / "casos.jsonl").read_text(encoding="utf-8")
    return [json.loads(l) for l in texto.splitlines() if l.strip()]


def _texto() -> str:
    return CHECKLIST.read_text(encoding="utf-8")


# ---------------------------------------------------------------- 28, 33
def test_the_section_has_the_six_items_in_page_order_with_situation_and_proof():
    assert problemas(_texto(), _casos()) == []


def test_a_missing_item_is_caught():
    texto = _texto()
    linha = next(l for l in texto.splitlines() if ITENS[5] in l)
    assert "os seis itens fora da ordem da página ou faltando" in problemas(texto.replace(linha + "\n", ""), _casos())


def test_a_hand_written_count_different_from_the_cases_is_caught():
    casos = _casos()
    observados = sum("Proposto pelo autor" not in c["origem"] for c in casos)
    texto = _texto().replace(f"{observados} de {len(casos)} casos", f"{observados + 1} de {len(casos)} casos")
    assert problemas(texto, casos) == ["a contagem dos casos de falha observada difere da que evals/casos.jsonl dá"]


def test_the_indicator_row_names_the_five_readme_indicators_and_the_test():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    secao = readme.split("## Indicadores", 1)[1].split("\n## ", 1)[0]
    nomes = [l.split("|")[1].strip() for l in secao.splitlines() if l.startswith("| ") and not l.startswith(("| Indicador", "| ---"))]
    assert len(nomes) == 5
    linha = next(l for l in _linhas(_texto()) if l[1] == ITENS[2])
    assert linha[2] == "cumprido"
    for nome in nomes:
        assert nome in linha[3], nome
    assert "tests/test_docs_tag.py::test_the_readme_has_five_indicators_and_the_cost_per_turn_below_the_table" in linha[3]
    assert "de três a cinco" in linha[3]


# ---------------------------------------------------------------- 29, 30, 31
def test_the_twenty_cases_row_is_not_met_and_says_the_panel_does_not_invent():
    linha = next(l for l in _linhas(_texto()) if l[1] == ITENS[3])
    assert linha[2] == "não cumprido"
    assert "o painel não inventa falha" in linha[3]


def _com_observados(casos: list[dict], n: int) -> list[dict]:
    """Os casos com exatamente n de falha observada (os primeiros n ficam com origem observada)."""
    return [dict(c, origem="observada em 2026" if i < n else "Proposto pelo autor") for i, c in enumerate(casos)]


@pytest.mark.parametrize(("observados", "situacao"), [(19, "cumprido"), (20, "não cumprido")])
def test_a_situation_that_does_not_follow_the_count_against_twenty_is_caught(observados, situacao):
    """observacao-2, critério 25: 19 com "cumprido" reprova; 20 com "não cumprido" reprova."""
    casos = _com_observados(_casos(), observados)
    texto = _texto()
    linha = next(l for l in texto.splitlines() if ITENS[3] in l)
    celulas = linha.split("|")
    celulas[3] = f" {situacao} "
    celulas[4] = re.sub(r"\d+ de \d+ casos", f"{observados} de {len(casos)} casos", celulas[4])
    texto = texto.replace(linha, "|".join(celulas))
    assert "a situação do item 4 não segue a contagem contra os 20" in problemas(texto, casos)


def test_a_row_that_misses_a_session_file_is_caught():
    texto = _texto().replace("medicoes/observacao-20261215.json", "a sessão de 15/12")
    assert "o item 4 não nomeia medicoes/observacao-20261215.json" in problemas(texto, _casos())


def test_the_how_to_run_row_is_done_with_the_tests_and_the_compose_of_clean_clones():
    linha = next(l for l in _linhas(_texto()) if l[1] == ITENS[1])
    assert linha[2] == "cumprido"
    assert "14/12/2026" in linha[3] and "63a40f3" in linha[3]
    assert ".specs/features/pendencias-aulao/clone-limpo.md" in linha[3]
    assert "Compose" in linha[3] and "fdcc9bf" in linha[3]


def test_the_how_to_run_row_gives_the_compose_run_of_s5_and_what_the_readme_lacked():
    linha = next(l for l in _linhas(_texto()) if l[1] == ITENS[1])
    assert "5f928c0" in linha[3]
    for marca in ("rota forte", "teto", "limite"):
        assert marca in linha[3], marca


def test_the_case_row_points_to_the_pdf_and_says_prototype_and_signature_at_closing():
    linha = next(l for l in _linhas(_texto()) if l[1] == ITENS[4])
    assert linha[2] == "fica para o fechamento"
    for marca in ("docs/06-case.pdf", "protótipo", "empresa fictícia", "assina no fechamento"):
        assert marca in linha[3], marca


def test_the_team_row_is_backed_by_the_readme_table_of_six_owners():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    equipe = readme.split("## Equipe", 1)[1]
    donos = [l for l in equipe.splitlines() if re.match(r"\| \d · ", l)]
    assert len(donos) == 6 and all(l.rstrip(" |").endswith("Yang Oliveira") for l in donos)
    linha = next(l for l in _linhas(_texto()) if l[1] == ITENS[5])
    assert linha[2] == "cumprido"
    assert "tests/test_checklist_aulao.py::test_the_team_row_is_backed_by_the_readme_table_of_six_owners" in linha[3]


# ---------------------------------------------------------------- 32
@pytest.mark.parametrize("item", ["Dar leitura aos avaliadores no repositório privado"])
def test_what_is_left_has_the_closing_rows(item):
    texto = _texto()
    falta = texto[texto.index("## O que falta"):]
    falta = falta[: falta.index("\n## ", 1)]
    linha = next(l for l in falta.splitlines() if l.startswith(f"| {item} |"))
    assert [c.strip() for c in linha.strip("|").split("|")][1:] == ["No fechamento", "Yang Oliveira"]


def test_what_is_left_no_longer_has_the_compose_row():
    texto = _texto()
    falta = texto[texto.index("## O que falta"):]
    falta = falta[: falta.index("\n## ", 1)]
    assert "Compose" not in falta
