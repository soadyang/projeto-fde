"""Rodada pendencias-aulao, S2: a sessão de observação (critérios 8 a 21)."""

import json
import re
from pathlib import Path

import pytest

from medicoes.observacao import CAUSA, LINHAS_DO_PRD, rodar, veredito

ROOT = Path(__file__).resolve().parent.parent
SESSOES = sorted((ROOT / "medicoes").glob("observacao-*.json"))
CASOS = ROOT / "evals" / "casos.jsonl"
CPF = "123.456.789-09"
CNPJ = "12.345.678/0001-95"
SETORES = ("Financeiro", "Jurídico", "RH", "Comercial", "Operações")
VEREDITOS = {"igual", "rótulo descartado", "defeito de implementação", "limite do desenho"}


def _sessao() -> dict:
    assert len(SESSOES) == 1, SESSOES
    return json.loads(SESSOES[0].read_text(encoding="utf-8"))


def _perguntas(sessao: dict) -> list[dict]:
    return [(c, n, t) for c in sessao["conversas"] for n, t in enumerate(c["turnos"], 1)]


# ---------------------------------------------------------------- 13: rótulo que contradiz o PRD é descartado
def test_a_simple_label_on_a_question_with_attachment_is_discarded_by_line_190():
    v = veredito("simples", "forte", "Resuma.", "Relatório do mês.", [])
    assert (v["veredito"], v["linha_do_prd"]) == ("rótulo descartado", 190)


def test_a_strong_label_with_a_formatted_cpf_in_an_earlier_turn_is_discarded_by_line_186():
    v = veredito("forte", "numero", "Escreva um parecer longo.", None, [f"O CPF é {CPF}."])
    assert (v["veredito"], v["linha_do_prd"]) == ("rótulo descartado", 186)


def test_a_number_label_without_a_formatted_number_is_discarded():
    v = veredito("numero", "simples", "O CPF 12345678909 está certo?", None, [])
    assert (v["veredito"], v["linha_do_prd"]) == ("rótulo descartado", 189)
    v = veredito("numero", "simples", "Qual o prazo?", None, [])
    assert (v["veredito"], v["linha_do_prd"]) == ("rótulo descartado", 186)


def test_a_formatted_cnpj_in_the_attachment_requires_the_number_route():
    v = veredito("simples", "numero", "Resuma.", f"Fornecedor CNPJ {CNPJ}.", [])
    assert (v["veredito"], v["linha_do_prd"]) == ("rótulo descartado", 186)


def test_same_route_is_equal():
    assert veredito("forte", "forte", "Escreva um parecer.", None, [])["veredito"] == "igual"


# ---------------------------------------------------------------- 14: o código que não faz o que a própria regra diz
def test_number_route_without_a_formatted_number_is_an_implementation_defect():
    v = veredito("simples", "numero", "Qual o prazo?", None, [])
    assert v["veredito"] == "defeito de implementação"


def test_a_formatted_number_outside_the_number_route_is_an_implementation_defect():
    v = veredito("numero", "simples", f"Confira o CPF {CPF}.", None, [])
    assert v["veredito"] == "defeito de implementação"


def test_simple_route_with_an_attachment_is_an_implementation_defect():
    v = veredito("forte", "simples", "Resuma.", "Texto do PDF.", [])
    assert v["veredito"] == "defeito de implementação"


def test_a_simple_or_strong_difference_needs_the_builder_classification():
    v = veredito("forte", "simples", "Monte um plano de quatro semanas.", None, [])
    assert v["veredito"] is None


@pytest.mark.parametrize(
    ("linha", "situacao"),
    [
        (186, "| Pergunta com CPF ou CNPJ formatado na mensagem, no texto do anexo ou num turno anterior"),
        (187, "| Pedido curto e direto, sem esse número |"),
        (188, "| Qualquer outra pergunta, inclusive contrato"),
        (189, "| Pergunta com CPF ou CNPJ sem pontuação |"),
        (190, "| Pessoa anexa um PDF de texto |"),
    ],
)
def test_each_prd_line_number_the_verdict_cites_is_the_rule_it_means(linha, situacao):
    assert LINHAS_DO_PRD[linha].startswith(situacao)


# ---------------------------------------------------------------- 8, 9, 10, 12: o arquivo da sessão
def test_the_session_has_40_questions_8_per_sector_with_the_quotas():
    sessao = _sessao()
    perguntas = _perguntas(sessao)
    assert len(perguntas) == 40
    for setor in SETORES:
        assert sum(c["setor"] == setor for c, _, _ in perguntas) == 8, setor
    assert len(sessao["conversas"]) >= 12
    assert sum(n > 1 for _, n, _ in perguntas) >= 8
    com_numero = [t for _, _, t in perguntas if CPF in t["texto"] or CNPJ in t["texto"]]
    assert len(com_numero) >= 6
    assert sum(t["anexo"] is not None for _, _, t in perguntas) >= 4
    numeros = set()
    for _, _, t in perguntas:
        texto = t["texto"] + " " + (t["anexo"]["texto"] if t["anexo"] else "")
        numeros |= set(re.findall(r"\d{2,3}\.\d{3}\.\d{3}[-/][\d-]+", texto))
    assert numeros <= {CPF, CNPJ}


def test_the_writer_prompt_carries_no_rule_and_forbids_the_folders():
    prompt = _sessao()["prompt_perguntas"]
    for proibido in ("rota", "rotas", "simples", "forte", "modelo barato", "casos.jsonl", "200 caracteres", "palavra-chave"):
        assert not re.search(rf"(?<!\w){re.escape(proibido)}(?!\w)", prompt.casefold()), proibido
    for pasta in ("switch/", "evals/", "tests/", "docs/", "medicoes/", ".prd/", ".specs/", "README.md"):
        assert pasta in prompt, pasta


def test_the_labeller_prompt_carries_the_prd_lines_word_for_word_and_every_question():
    sessao = _sessao()
    prompt = sessao["prompt_rotulos"]
    for linha in LINHAS_DO_PRD.values():
        assert linha in prompt
    for _, _, t in _perguntas(sessao):
        assert t["texto"] in prompt
        if t["anexo"]:
            assert t["anexo"]["texto"] in prompt
    assert sessao["resposta_rotulos"].strip()


def test_every_question_has_the_fields_and_one_verdict():
    for linha in _sessao()["resultado"]:
        for campo in ("setor", "conversa", "turno", "texto", "anexo", "esperada", "frase", "obtida", "motivo", "veredito"):
            assert campo in linha, campo
        assert linha["veredito"] in VEREDITOS
        assert linha["frase"].strip()
        if linha["veredito"] == "rótulo descartado":
            assert linha["linha_do_prd"] in LINHAS_DO_PRD


def test_running_the_session_again_gives_the_same_obtained_routes(tmp_path):
    sessao = _sessao()
    de_novo = rodar(sessao, tmp_path)
    assert [(r["obtida"], r["motivo"]) for r in de_novo] == [(r["obtida"], r["motivo"]) for r in sessao["resultado"]]


# ---------------------------------------------------------------- 15 a 19: as falhas viram caso
def _casos() -> list[dict]:
    return [json.loads(l) for l in CASOS.read_text(encoding="utf-8").splitlines() if l.strip()]


def test_each_failure_that_entered_is_a_case_with_its_origin():
    sessao = _sessao()
    nome = f"medicoes/{SESSOES[0].name}"
    casos = {c["id"]: c for c in _casos() if nome in c["origem"]}
    falhas = [r for r in sessao["resultado"] if r["veredito"] in ("defeito de implementação", "limite do desenho")]
    entraram = [r for r in falhas if r.get("caso")]
    assert sorted(r["caso"] for r in entraram) == sorted(casos)
    assert len(entraram) <= 10
    por_causa: dict = {}
    for r in falhas:
        por_causa.setdefault(CAUSA(r), []).append(r)
    for grupo in por_causa.values():
        assert [r.get("caso") is not None for r in grupo] == [True] * min(2, len(grupo)) + [False] * max(0, len(grupo) - 2)
    for r in entraram:
        caso = casos[r["caso"]]
        assert caso["falha_conhecida"] is (r["veredito"] == "limite do desenho")
        assert r["setor"] in caso["origem"] and "14/12/2026" in caso["origem"]
        assert "agente no papel de colaborador" in caso["origem"]
        assert f"o switch deu a rota {r['obtida']}" in caso["origem"]
        assert caso["turnos"][-1]["pergunta"] == r["texto"]
        assert caso["turnos"][-1]["rota_esperada"] == r["esperada"]


def test_the_session_found_two_design_limits_and_they_are_e36_and_e37():
    falhas = [r for r in _sessao()["resultado"] if r["veredito"] != "igual"]
    assert [(r["id"], r["veredito"], r["obtida"], r.get("caso")) for r in falhas] == [
        ("c02-1", "limite do desenho", "simples", "E36"),
        ("c04-3", "limite do desenho", "simples", "E37"),
    ]


def test_the_panel_says_how_the_session_was_done_and_lists_e36_and_e37():
    texto = (ROOT / "docs" / "04-painel-de-evals.md").read_text(encoding="utf-8")
    casos = texto[texto.index("## Casos"):]
    for marca in ("agente no papel de colaborador", "não por pessoas em uso", "40 perguntas", "duas falharam", "duas viraram caso", "medicoes/observacao-20261214.json"):
        assert marca in casos, marca
    for cid in ("E36", "E37"):
        assert re.search(rf"^\| {cid} \|", texto, re.M), cid
    assert re.search(r"^\| 14/12/2026 \| E36 e E37 \|", texto, re.M)


def test_the_readme_names_e36_and_e37_as_known_failures():
    texto = (ROOT / "README.md").read_text(encoding="utf-8")
    secao = texto[texto.index("## Falhas conhecidas e limites"):]
    secao = secao[: secao.index("\n## ", 1)] if "\n## " in secao[1:] else secao
    assert "E36" in secao and "E37" in secao
