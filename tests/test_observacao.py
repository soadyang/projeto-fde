"""Sessões de observação do painel de evals: rodada pendencias-aulao, S2 (critérios 8 a 21), e rodada
observacao-2 (AD-110), em que cada arquivo `medicoes/observacao-*.json` é uma sessão com a sua composição."""

import json
import re
import subprocess
from pathlib import Path

import pytest

from medicoes.observacao import CAUSA, LINHAS_DO_PRD, rodar, veredito

ROOT = Path(__file__).resolve().parent.parent
SESSOES = sorted((ROOT / "medicoes").glob("observacao-*.json"))
PRIMEIRA = ROOT / "medicoes" / "observacao-20261214.json"
SEGUNDA = ROOT / "medicoes" / "observacao-20261215.json"
CASOS = ROOT / "evals" / "casos.jsonl"
CPF = "123.456.789-09"
CNPJ = "12.345.678/0001-95"
SETORES = ("Financeiro", "Jurídico", "RH", "Comercial", "Operações")
SETORES_NOVOS = ("Compras", "Marketing", "TI", "Atendimento ao cliente", "Controladoria")
VEREDITOS = {"igual", "rótulo descartado", "defeito de implementação", "limite do desenho"}

# A composição de cada sessão (AD-110). Um arquivo de sessão que não está aqui reprova o teste.
COMPOSICAO = {
    "observacao-20261214.json": {
        "data": "14/12/2026", "perguntas": 40, "setores": SETORES, "por_setor": 8,
        "conversas": 12, "continuacoes": 8, "numero": 6, "pdf": 4,
    },
    "observacao-20261215.json": {
        "data": "15/12/2026", "perguntas": 80, "setores": SETORES_NOVOS, "por_setor": 16,
        "conversas": 24, "continuacoes": 16, "numero": 12, "pdf": 8,
    },
}

# Os cinco cargos do pedido de 14/12 e os da segunda sessão (observacao-2, critério 2).
CARGOS_1412 = """- Financeiro: analista de contas a pagar e a receber.
- Jurídico: advogada interna, que cuida de contratos com clientes e fornecedores.
- RH: analista de departamento pessoal, que cuida de admissão, férias, folha e benefícios.
- Comercial: executivo de vendas, que cuida de propostas, clientes e metas.
- Operações: coordenador de logística, que cuida do estoque, das entregas e da frota."""
CARGOS_1512 = """- Compras: compradora, que cuida de cotações, pedidos de compra e negociação com fornecedores.
- Marketing: analista de marketing, que cuida de campanhas, do catálogo de produtos e das redes sociais.
- TI: analista de suporte, que cuida de acessos, equipamentos e dos sistemas internos.
- Atendimento ao cliente: atendente de pós-venda, que cuida de trocas, reclamações e prazos de entrega.
- Controladoria: analista de controladoria, que cuida do orçamento, do fechamento do mês e dos indicadores para a diretoria."""
# As quantidades trocadas (80, 16, 24, 16, 12, 8), cada uma no trecho do pedido de 14/12 em que aparece.
QUANTIDADES = [
    ("- 40 mensagens ao todo, 8 de cada setor.", "- 80 mensagens ao todo, 16 de cada setor."),
    ("Faça 12 conversas ou mais, e 8 mensagens ou mais", "Faça 24 conversas ou mais, e 16 mensagens ou mais"),
    ("- Em 6 mensagens ou mais,", "- Em 12 mensagens ou mais,"),
    ("- Em 4 mensagens ou mais,", "- Em 8 mensagens ou mais,"),
]


def _ler(arquivo: Path) -> dict:
    return json.loads(arquivo.read_text(encoding="utf-8"))


def _sessao() -> dict:
    """A sessão de 14/12, de onde vieram E36 e E37."""
    return _ler(PRIMEIRA)


def _perguntas(sessao: dict) -> list[dict]:
    return [(c, n, t) for c in sessao["conversas"] for n, t in enumerate(c["turnos"], 1)]


def _json_da_resposta(resposta) -> dict:
    """A resposta de um subagente, como foi salva: o bloco JSON de dentro do texto (ou o objeto, em 14/12)."""
    if isinstance(resposta, dict):
        return resposta
    bloco = re.search(r"```json\s*(.*?)```", resposta, re.S)
    return json.loads(bloco.group(1) if bloco else resposta)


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
# observacao-2, critérios 1 e 9: cada sessão contra a sua composição.
def test_every_session_file_has_a_declared_composition():
    assert sorted(s.name for s in SESSOES) == sorted(COMPOSICAO)


@pytest.mark.parametrize("arquivo", SESSOES, ids=lambda s: s.name)
def test_each_session_has_its_questions_per_sector_and_its_quotas(arquivo):
    sessao = _ler(arquivo)
    comp = COMPOSICAO[arquivo.name]
    perguntas = _perguntas(sessao)
    assert sessao["data"] == comp["data"]
    assert len(perguntas) == comp["perguntas"]
    assert {c["setor"] for c in sessao["conversas"]} == set(comp["setores"])
    for setor in comp["setores"]:
        assert sum(c["setor"] == setor for c, _, _ in perguntas) == comp["por_setor"], setor
    assert len(sessao["conversas"]) >= comp["conversas"]
    assert sum(n > 1 for _, n, _ in perguntas) >= comp["continuacoes"]
    com_numero = [t for _, _, t in perguntas if CPF in t["texto"] or CNPJ in t["texto"]]
    assert len(com_numero) >= comp["numero"]
    assert sum(t["anexo"] is not None for _, _, t in perguntas) >= comp["pdf"]
    numeros = set()
    for _, _, t in perguntas:
        texto = t["texto"] + " " + (t["anexo"]["texto"] if t["anexo"] else "")
        numeros |= set(re.findall(r"\d{2,3}\.\d{3}\.\d{3}[-/][\d-]+", texto))
    assert numeros <= {CPF, CNPJ}


def test_the_second_session_hears_none_of_the_sectors_of_the_first():
    assert not set(SETORES_NOVOS) & set(SETORES)
    assert not {c["setor"] for c in _ler(SEGUNDA)["conversas"]} & set(SETORES)


@pytest.mark.parametrize("arquivo", SESSOES, ids=lambda s: s.name)
def test_the_writer_prompt_carries_no_rule_and_forbids_the_folders(arquivo):
    prompt = _ler(arquivo)["prompt_perguntas"]
    for proibido in ("rota", "rotas", "simples", "forte", "modelo barato", "casos.jsonl", "200 caracteres", "palavra-chave"):
        assert not re.search(rf"(?<!\w){re.escape(proibido)}(?!\w)", prompt.casefold()), proibido
    for pasta in ("switch/", "evals/", "tests/", "docs/", "medicoes/", ".prd/", ".specs/", "README.md"):
        assert pasta in prompt, pasta


def test_the_second_writer_prompt_is_the_first_with_only_the_people_and_the_quantities_changed():
    prompt = _ler(SEGUNDA)["prompt_perguntas"]
    de_volta = prompt.replace(CARGOS_1512, CARGOS_1412)
    for antes, depois in QUANTIDADES:
        assert prompt.count(depois) == 1, depois
        de_volta = de_volta.replace(depois, antes)
    assert de_volta == _sessao()["prompt_perguntas"]


def test_the_second_writer_prompt_carries_no_question_of_the_first_session():
    prompt = _ler(SEGUNDA)["prompt_perguntas"]
    for _, _, t in _perguntas(_sessao()):
        assert t["texto"] not in prompt


@pytest.mark.parametrize("arquivo", SESSOES, ids=lambda s: s.name)
def test_the_conversations_are_the_writer_answer_untouched(arquivo):
    """observacao-2, critério 4: nenhuma pergunta editada, acrescentada, retirada ou reordenada."""
    sessao = _ler(arquivo)
    assert sessao["conversas"] == _json_da_resposta(sessao["resposta_perguntas"])["conversas"]


@pytest.mark.parametrize("arquivo", SESSOES, ids=lambda s: s.name)
def test_the_labels_are_the_labeller_answer_untouched(arquivo):
    """observacao-2, critério 7: um rótulo de `rotulos` diferente do de `resposta_rotulos` reprova."""
    sessao = _ler(arquivo)
    assert sessao["rotulos"] == _json_da_resposta(sessao["resposta_rotulos"])["rotulos"]
    ids = [f"{c['id']}-{n}" for c, n, _ in _perguntas(sessao)]
    assert [r["id"] for r in sessao["rotulos"]] == ids
    assert all(r["rota"] in ("numero", "simples", "forte") and r["frase"].strip() for r in sessao["rotulos"])


@pytest.mark.parametrize("arquivo", SESSOES, ids=lambda s: s.name)
def test_the_labeller_prompt_carries_the_prd_lines_word_for_word_and_every_question(arquivo):
    sessao = _ler(arquivo)
    prompt = sessao["prompt_rotulos"]
    for linha in LINHAS_DO_PRD.values():
        assert linha in prompt
    for _, _, t in _perguntas(sessao):
        assert t["texto"] in prompt
        if t["anexo"]:
            assert t["anexo"]["texto"] in prompt
    assert f"Abaixo estão {COMPOSICAO[arquivo.name]['perguntas']} mensagens" in prompt
    assert sessao["resposta_rotulos"].strip()


@pytest.mark.parametrize("arquivo", SESSOES, ids=lambda s: s.name)
def test_every_question_has_the_fields_and_one_verdict(arquivo):
    assert "resultado" in _ler(arquivo), "sessão sem resultado"
    for linha in _ler(arquivo)["resultado"]:
        for campo in ("setor", "conversa", "turno", "texto", "anexo", "esperada", "frase", "obtida", "motivo", "veredito"):
            assert campo in linha, campo
        assert linha["veredito"] in VEREDITOS
        assert linha["frase"].strip()
        if linha["veredito"] == "rótulo descartado":
            assert linha["linha_do_prd"] in LINHAS_DO_PRD


@pytest.mark.parametrize("arquivo", SESSOES, ids=lambda s: s.name)
def test_running_the_session_again_gives_the_same_obtained_routes(arquivo, tmp_path):
    sessao = _ler(arquivo)
    de_novo = rodar(sessao, tmp_path)
    assert [(r["obtida"], r["motivo"]) for r in de_novo] == [(r["obtida"], r["motivo"]) for r in sessao["resultado"]]


# observacao-2, critério 11: setor que o produto não tem entra em nome de uma pessoa do elenco.
def test_a_sector_the_product_does_not_have_goes_through_as_someone_of_the_cast(tmp_path):
    sessao = {
        "conversas": [
            {"id": "c01", "setor": "Compras", "turnos": [{"texto": "Qual o prazo?", "anexo": None}]},
            {"id": "c02", "setor": "Setor Inventado", "turnos": [{"texto": f"Confira o CNPJ {CNPJ}.", "anexo": None}]},
        ],
        "rotulos": [{"id": "c01-1", "rota": "simples", "frase": "curta"}, {"id": "c02-1", "rota": "numero", "frase": "CNPJ"}],
    }
    linhas = rodar(sessao, tmp_path)
    assert [(l["setor"], l["obtida"], l["veredito"]) for l in linhas] == [
        ("Compras", "simples", "igual"),
        ("Setor Inventado", "numero", "igual"),
    ]


# observacao-2, critérios 7, 8 e 16: o que a S1 guardou não muda, e cada diferença tem veredito e razão.
COMMIT_S1 = "0fa1101"  # as perguntas e os rótulos, antes de o switch rodar
COMMIT_BASE = "3dd2bdd"  # o main de onde a rodada partiu


def _no_commit(commit: str, caminho: str) -> dict | None:
    r = subprocess.run(["git", "show", f"{commit}:{caminho}"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return json.loads(r.stdout) if r.returncode == 0 else None


def test_the_s1_commit_had_the_labels_and_no_result_and_no_classification():
    antes = _no_commit(COMMIT_S1, "medicoes/observacao-20261215.json")
    if antes is None:
        pytest.skip("o histórico do git não está disponível")
    assert "resultado" not in antes and "classificacao" not in antes
    agora = _ler(SEGUNDA)
    for chave in ("prompt_perguntas", "resposta_perguntas", "prompt_rotulos", "resposta_rotulos", "conversas", "rotulos"):
        assert agora[chave] == antes[chave], chave


def test_the_session_of_14_12_did_not_change():
    antes = _no_commit(COMMIT_BASE, "medicoes/observacao-20261214.json")
    if antes is None:
        pytest.skip("o histórico do git não está disponível")
    assert _sessao() == antes


RAZAO_E36 = (
    "a pergunta traz o contexto e pede um trabalho de análise ou de diagnóstico em menos de 200 caracteres e sem "
    "palavra de trabalho pesado; a regra mede o tamanho da pergunta, não o do trabalho: é a causa do E36"
)
RAZAO_E37 = (
    "o assunto está nos turnos anteriores da conversa, e a pergunta seguinte, curta e sem palavra de trabalho pesado, "
    "cai na simples, porque a regra da simples olha só a mensagem e o anexo do próprio turno (AD-108): é a causa do E37"
)


def test_each_simple_strong_difference_of_the_second_session_has_a_verdict_and_one_reason():
    sessao = _ler(SEGUNDA)
    diferencas = [l for l in sessao["resultado"] if {l["esperada"], l["obtida"]} == {"simples", "forte"}]
    assert diferencas
    assert sorted(sessao["classificacao"]) == sorted(l["id"] for l in diferencas)
    for l in diferencas:
        assert l["veredito"] in ("limite do desenho", "defeito de implementação", "rótulo descartado"), l["id"]
        assert l["razao"].strip(), l["id"]


def test_the_same_cause_carries_the_same_reason_word_for_word():
    falhas = [l for s in SESSOES for l in _ler(s)["resultado"] if l["veredito"] in ("limite do desenho", "defeito de implementação")]
    por_razao: dict = {}
    for l in falhas:
        por_razao.setdefault(l["razao"], set()).add((l["obtida"], l["motivo"]))
    assert all(len(rotas) == 1 for rotas in por_razao.values())


def test_a_first_turn_with_its_own_context_names_e36_and_a_follow_up_names_e37():
    """A causa de um caso que já está no painel é dita pelo nome dele (critério 16)."""
    for l in _ler(SEGUNDA)["resultado"]:
        if l["veredito"] == "limite do desenho" and l["obtida"] == "simples":
            assert l["razao"] == (RAZAO_E36 if l["turno"] == 1 else RAZAO_E37), l["id"]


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
