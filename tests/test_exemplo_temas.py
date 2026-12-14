"""Plano `pontos-abertos-20261214`, S2: uma conversa, um tema (critérios 18 a 22).

O critério 18 se lê no conteúdo do gerador; os 19 a 22, no banco de exemplo gerado com a data da
suíte (30/11/2026, `tests/conftest.py`).
"""

import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

import pytest

from switch import exemplo
from switch.router import decide
from switch.temas.setores import TEMAS

CPF = re.compile(r"\d{3}\.\d{3}\.\d{3}-\d{2}")
CNPJ = re.compile(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}")
SETORES_COM_USO = ("financeiro", "juridico", "comercial", "operacoes")


def _perguntas(tema):
    return (
        [p for p, _ in tema.aberturas]
        + [p for p, _ in tema.continuacoes]
        + [a[2] for a in tema.anexos]
        + [p for p, _ in tema.fechos]
        + [tema.anexo_cpf[2]]
    )


def _respostas(tema):
    return (
        [r for _, r in tema.aberturas]
        + [r for _, r in tema.continuacoes]
        + [a[3] for a in tema.anexos]
        + [r for _, r in tema.fechos]
        + [tema.anexo_cpf[3]]
    )


# ---------------------------------------------------------------- critério 18


def test_four_sectors_with_eight_themes_three_openings_and_14_continuations():
    assert set(TEMAS) == set(SETORES_COM_USO)
    for setor, temas in TEMAS.items():
        assert len(temas) == 8, setor
        assert len({t.nome for t in temas}) == 8, setor
        for tema in temas:
            assert len(tema.aberturas) == 3, (setor, tema.nome)
            assert len(tema.continuacoes) >= 14, (setor, tema.nome)
            assert tema.anexos, (setor, tema.nome)
            assert tema.fechos, (setor, tema.nome)


def test_each_question_has_an_answer_that_is_only_its_own():
    perguntas = [p for temas in TEMAS.values() for t in temas for p in _perguntas(t)]
    respostas = [r for temas in TEMAS.values() for t in temas for r in _respostas(t)]
    repetidas = [r for r, n in Counter(respostas).items() if n > 1]
    assert repetidas == []
    assert [p for p, n in Counter(perguntas).items() if n > 1] == []
    assert all(p.strip() and r.strip() for p, r in zip(perguntas, respostas))


def test_the_24_openings_of_a_sector_differ_in_the_first_60_characters():
    for setor, temas in TEMAS.items():
        cortes = [p[:60] for t in temas for p, _ in t.aberturas]
        assert len(cortes) == 24
        assert len(set(cortes)) == 24, [c for c, n in Counter(cortes).items() if n > 1]


def test_numbers_only_in_the_closings_and_the_closing_pdf():
    for temas in TEMAS.values():
        for tema in temas:
            meio = [p for p, _ in tema.aberturas + tema.continuacoes] + [x for a in tema.anexos for x in (a[1], a[2])]
            for texto in meio:
                assert not CPF.search(texto) and not CNPJ.search(texto), texto
                assert decide(texto, None, []).route != "numero", texto
            for pergunta, _ in tema.fechos:
                assert decide(pergunta, None, []).route == "numero", pergunta
            assert exemplo.CPF_FICTICIO in tema.anexo_cpf[1]
            assert all(a[0].endswith(".pdf") for a in (*tema.anexos, tema.anexo_cpf))


def test_each_theme_has_a_strong_opening_and_strong_continuations_for_the_situations():
    # A bloqueada e a acima de 80% conversam só na rota forte, dentro de um tema (critério 19).
    for temas in TEMAS.values():
        for tema in temas:
            assert any(decide(p, None, []).route == "forte" for p, _ in tema.aberturas), tema.nome
            fortes = [p for p, _ in tema.continuacoes if decide(p, None, []).route == "forte"]
            assert len(fortes) >= exemplo.TURNOS_POR_CONVERSA[0] - 1, tema.nome


# ---------------------------------------------------------------- critérios 19 a 22, no banco gerado


def _ro(path) -> sqlite3.Connection:
    con = sqlite3.connect(f"{Path(path).resolve().as_uri()}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    return con


@pytest.fixture(scope="module")
def conversas(exemplo_gerado) -> dict[int, dict]:
    con = _ro(exemplo_gerado)
    try:
        linhas = con.execute(
            """
            SELECT c.id AS conversa, c.title, s.slug AS setor, t.question, t.attachment_name, t.attachment_text, t.answer
            FROM turns t
            JOIN conversations c ON c.id = t.conversation_id
            JOIN sectors s ON s.id = c.sector_id
            ORDER BY t.conversation_id, t.id
            """
        ).fetchall()
    finally:
        con.close()
    saida: dict[int, dict] = {}
    for row in linhas:
        c = saida.setdefault(row["conversa"], {"titulo": row["title"], "setor": row["setor"], "turnos": []})
        c["turnos"].append(dict(row))
    return saida


def _tema_da_abertura(setor, pergunta):
    return [t for t in TEMAS[setor] if pergunta in [p for p, _ in t.aberturas]]


def test_every_conversation_is_one_theme_of_its_sector_in_order_without_repeats(conversas):
    assert len(conversas) > 1000
    for cid, c in conversas.items():
        turnos = c["turnos"]
        temas = _tema_da_abertura(c["setor"], turnos[0]["question"])
        assert len(temas) == 1, (cid, turnos[0]["question"])
        tema = temas[0]
        perguntas = [t["question"] for t in turnos]
        assert len(set(perguntas)) == len(perguntas), cid
        continuacoes = [p for p, _ in tema.continuacoes]
        do_tema = set(continuacoes) | {a[2] for a in tema.anexos} | {p for p, _ in tema.fechos} | {tema.anexo_cpf[2]}
        for p in perguntas[1:]:
            assert p in do_tema, (cid, tema.nome, p)
        posicoes = [continuacoes.index(p) for p in perguntas[1:] if p in continuacoes]
        assert posicoes == sorted(posicoes), (cid, tema.nome)


def test_the_review_case_does_not_mix_topics(conversas):
    """O caso da revisão: o relatório do fechamento seguido do prazo da nota de fornecedor, de temas diferentes."""
    tema_de = {}
    for setor, temas in TEMAS.items():
        for t in temas:
            for p in _perguntas(t):
                tema_de[p] = (setor, t.nome)
    for c in conversas.values():
        assert len({tema_de[t["question"]] for t in c["turnos"]}) == 1


def test_situation_conversations_of_this_month_also_keep_one_theme(conversas, exemplo_gerado):
    con = _ro(exemplo_gerado)
    try:
        ids = [
            row[0]
            for row in con.execute(
                """
                SELECT c.id FROM conversations c JOIN users u ON u.id = c.user_id
                WHERE substr(c.created_at, 1, 7) = '2026-11' AND u.email IN (?, ?, ?, ?)
                """,
                tuple(f"{local}@{exemplo.DOMINIO}" for local in (exemplo.BLOQUEADA, exemplo.ACIMA_80, exemplo.MUDOU_DE_SETOR, exemplo.DESATIVADA)),
            )
        ]
    finally:
        con.close()
    assert ids
    for cid in ids:
        c = conversas[cid]
        assert len(_tema_da_abertura(c["setor"], c["turnos"][0]["question"])) == 1, cid


def test_cpf_or_cnpj_only_in_the_last_turn_and_as_a_closing_of_the_theme(conversas):
    vistos = 0
    for cid, c in conversas.items():
        tema = _tema_da_abertura(c["setor"], c["turnos"][0]["question"])[0]
        fechos = {p for p, _ in tema.fechos} | {tema.anexo_cpf[2]}
        for i, t in enumerate(c["turnos"]):
            texto = f"{t['question']} {t['attachment_text'] or ''}"
            if CPF.search(texto) or CNPJ.search(texto):
                vistos += 1
                assert i == len(c["turnos"]) - 1, cid
                assert t["question"] in fechos, cid
    assert vistos > 100


def test_attachments_are_the_pdfs_the_theme_declares(conversas):
    for cid, c in conversas.items():
        tema = _tema_da_abertura(c["setor"], c["turnos"][0]["question"])[0]
        declarados = {a[0]: a for a in (*tema.anexos, tema.anexo_cpf)}
        for t in c["turnos"]:
            if t["attachment_name"]:
                nome, texto, pergunta, resposta = declarados[t["attachment_name"]]
                assert (t["attachment_text"], t["question"], t["answer"]) == (texto, pergunta, resposta), cid


def test_each_sector_shows_at_least_20_different_titles(conversas):
    titulos = defaultdict(set)
    for c in conversas.values():
        assert c["titulo"] == c["turnos"][0]["question"][:60]
        titulos[c["setor"]].add(c["titulo"])
    for setor in SETORES_COM_USO:
        assert len(titulos[setor]) >= 20, (setor, len(titulos[setor]))


# ---------------------------------------------------------------- critério 27


def test_the_docstring_and_the_changelog_say_one_theme_and_one_page_at_a_time():
    raiz = Path(__file__).resolve().parent.parent
    secao = (raiz / "CHANGELOG.md").read_text(encoding="utf-8").split("\n## ")[1]
    assert secao.startswith("v1.0")
    for texto in (exemplo.__doc__, secao):
        assert "cada conversa" in texto.casefold() and "tema" in texto, texto[:120]
        assert '"Registros" pede uma página' in texto, texto[:120]
