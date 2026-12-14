"""Validação externa, S7: os documentos dizem o que o repositório tem (critérios 28 a 31; AD-080).

Nenhum documento afirma uma data para a tag v1.0 nem a dá como criada.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
SEM_DATA_DE_TAG = [
    DOCS / "01-ontologia.md",
    DOCS / "02-contrato-de-sucesso.md",
    DOCS / "06-case.md",
    DOCS / "glossario-e-decisoes.md",
    DOCS / "Checklist de finalização · Chat corporativo com switch.md",
    ROOT / "CHANGELOG.md",
    ROOT / "README.md",
]
FILA_DE_10_12 = [
    "o envio de imagem do avatar",
    "a troca de perfil e de setor pelo administrador",
    "o ranking por rota e motivo",
    "o gráfico do registro",
    "as séries no tempo e o produto com dados de exemplo",
    'o atalho "Trocar de pessoa" só para o administrador',
    "a cor do avatar e a edição do nome",
    'o cargo e a marca "primeiro acesso pendente"',
    "os botões de vitrine da entrada e da tela de modelos",
]


def _texto(path):
    return path.read_text(encoding="utf-8")


def _linha_de_decisao_datada(linha):
    # O registro de decisão do glossário: "| 02/12/2026 | ... | Yang Oliveira | Substituída em 10/12 |".
    return re.match(r"^\| \d{2}/\d{2}/\d{4} \|", linha) and "Substituída" in linha


def test_no_document_dates_the_tag_or_says_it_was_made():
    for path in SEM_DATA_DE_TAG:
        for numero, linha in enumerate(_texto(path).splitlines(), 1):
            if _linha_de_decisao_datada(linha):
                continue
            achado = re.search(r"tag (de|em) 12/12|Não depois de 12/12|fechada com a tag|v1\.0 · 12/12", linha, flags=re.I)
            assert achado is None, (path.name, numero, linha)


def test_the_glossary_keeps_the_old_decision_marked_and_adds_the_undated_tag():
    texto = _texto(DOCS / "glossario-e-decisoes.md")
    antiga = next(l for l in texto.splitlines() if l.startswith("| 02/12/2026 | Revisão em 08/12"))
    assert "Substituída em 10/12" in antiga
    assert re.search(r"^\| 10/12/2026 \| A tag `v1\.0` não tem data", texto, flags=re.M)
    assert "| Tag | Versão que a banca avalia" in texto


def test_the_changelog_opens_with_v1_dated_only_in_the_tag_commit_and_lists_this_round():
    # AD-080: antes da tag, "## v1.0" sem data e a frase de que a data entra no commit da tag;
    # no commit que recebe a tag, "## v1.0, dd/mm/aaaa" (decisão do autor em 14/12/2026, item 124 do STATE).
    texto = _texto(ROOT / "CHANGELOG.md")
    titulos = re.findall(r"^## (.+)$", texto, flags=re.M)
    assert re.fullmatch(r"v1\.0(, \d{2}/\d{2}/\d{4})?", titulos[0]), titulos[0]
    v1 = texto.split("## v1.0", 1)[1].split("\n## ", 1)[0]
    if titulos[0] == "v1.0":
        assert "a data entra no commit da tag" in v1
    for conserto in ["deixa de ser administrador", "primeiro acesso pendente", "Início", "bônus", "Simulador"]:
        assert conserto in v1, conserto


def test_the_cut_rule_brings_the_queue_of_december_10_in_the_prd_order():
    texto = _texto(DOCS / "02-contrato-de-sucesso.md")
    regra = texto.split("## Regra de corte", 1)[1].split("\n## ", 1)[0]
    posicoes = [regra.find(item) for item in FILA_DE_10_12]
    assert -1 not in posicoes, [i for i, p in zip(FILA_DE_10_12, posicoes) if p == -1]
    assert posicoes == sorted(posicoes)
    assert posicoes[-1] < regra.find("telas de vitrine; tela de modelos")
    assert "no dia da tag" in regra


def test_the_readme_has_the_five_panel_indicators_with_the_set_cost():
    texto = _texto(ROOT / "README.md")
    tabela = texto.split("## Indicadores", 1)[1].split("\n## ", 1)[0]
    for titulo in ["Custo do conjunto pelo switch", "Custo por turno", "Custo por pessoa no mês", "Pessoas ativas no mês", "Rotas certas nos casos de avaliação"]:
        assert f"| {titulo} |" in tabela, titulo
    conjunto = next(l for l in tabela.splitlines() if l.startswith("| Custo do conjunto pelo switch |"))
    for valor in ["R$ 2,79 (US$ 0,492972)", "R$ 1,40 (US$ 0,246486)", "R$ 1,07 (US$ 0,188126)"]:
        assert valor in conjunto, valor
    turno = next(l for l in tabela.splitlines() if l.startswith("| Custo por turno |"))
    assert "R$ 0,0533 (US$ 0,0094)" in turno and "0,053328" not in turno
