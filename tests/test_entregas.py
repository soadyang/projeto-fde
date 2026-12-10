"""As entregas nos arquivos que a lista de entrega nomeia (plano `versao-banca`, S3, critérios 20 a 26)."""

import csv
import json
import re
import subprocess
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
MEDICAO = ROOT / "medicoes" / "20261130T081633329158.json"
CONJUNTO = ROOT / "data" / "conjunto_medicao.json"
AMOSTRA = ROOT / "data" / "amostra-sintetica.csv"

ENTREGAS = [
    "docs/01-ontologia.md",
    "docs/02-contrato-de-sucesso.md",
    "docs/03-sistema.md",
    "docs/04-painel-de-evals.md",
    "docs/05-relatorio-de-impacto.md",
    "docs/06-case.md",
    "docs/06-case.pdf",
    "docs/glossario-e-decisoes.md",
    "CHANGELOG.md",
    "data/amostra-sintetica.csv",
]

CONFERIDOS = [
    *sorted(DOCS.glob("0[1-6]-*.md")),
    ROOT / "README.md",
    DOCS / "Business case e plano de adoção · Chat corporativo com switch.md",
    DOCS / "Checklist de finalização · Chat corporativo com switch.md",
]

PENDENTES = ["A rodar", "[a medir]", "[a julgar]", "[a preencher]", "(a preencher)", "A definir", "[a definir]"]

CAMPOS_DO_CASE = [
    "Business case",
    "Desafio",
    "Premissa",
    "Stack e quem participou",
    "Janela de medição",
    "Meta de adoção",
    "Meta de ROI",
    "O que deu trabalho",
]

CABECALHO = "id,conversa,pergunta,tem_anexo,rota,modelo,tokens_entrada,tokens_saida,custo_usd"


def test_every_named_file_exists_and_the_single_package_is_gone():
    assert [p for p in ENTREGAS if not (ROOT / p).is_file()] == []
    assert not (DOCS / "Chat corporativo com switch · pacote documental.md").exists()


def pendencias(texto: str) -> list[str]:
    """Os marcadores de pendência no texto, sem diferenciar maiúsculas e só no começo de palavra."""
    return [p for p in PENDENTES if re.search(r"(?<!\w)" + re.escape(p), texto, flags=re.I)]


def test_no_delivery_says_to_be_run_measured_or_defined():
    achados = {p.name: pendencias(p.read_text(encoding="utf-8")) for p in CONFERIDOS}
    assert {k: v for k, v in achados.items() if v} == {}
    assert len(CONFERIDOS) == 9


def test_the_pending_check_catches_each_marker():
    for marcador in PENDENTES:
        assert pendencias(f"| x | {marcador} |") != []
    assert pendencias("Dono do processo: a definir") == ["A definir"]
    assert pendencias("o tempo do gestor para definir limites") == []


def test_the_case_has_the_eight_fields_in_order():
    texto = (DOCS / "06-case.md").read_text(encoding="utf-8")
    campos = [re.sub(r"^\d+\. ", "", h) for h in re.findall(r"^## (\d+\. .+)$", texto, flags=re.M)]
    assert campos == CAMPOS_DO_CASE


def test_the_preparation_usage_of_december_9_replaces_the_old_reading():
    for nome in ["06-case.md", "02-contrato-de-sucesso.md", "Checklist de finalização · Chat corporativo com switch.md"]:
        texto = (DOCS / nome).read_text(encoding="utf-8")
        for numero in ["19.390 tokens", "0,233138", "17 turnos", "6 de 7"]:
            assert numero in texto, (nome, numero)
        for estado in ["Carla", "Bruno", "Diego", "RH"]:
            assert estado in texto, (nome, estado)
        assert "1.894/2.000" not in texto and "2.584/2.500" not in texto


def test_gitignore_opens_only_the_case_pdf_and_the_sample():
    ignorados = subprocess.run(
        ["git", "check-ignore", "--no-index", "docs/06-case.pdf", "data/amostra-sintetica.csv", "docs/outro.pdf", "data/outro.csv", "docs/teste.docx"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    ).stdout.split()
    assert ignorados == ["docs/outro.pdf", "data/outro.csv", "docs/teste.docx"]


def test_the_case_pdf_is_a_pdf():
    assert (DOCS / "06-case.pdf").read_bytes()[:5] == b"%PDF-"


def test_the_sample_matches_the_measured_switch_pass():
    linhas = AMOSTRA.read_text(encoding="utf-8").splitlines()
    assert linhas[0] == CABECALHO
    amostra = list(csv.DictReader(linhas))
    assert [r["id"] for r in amostra] == [f"q{n:02d}" for n in range(1, 21)]
    medido = {c["id"]: c for c in json.loads(MEDICAO.read_text(encoding="utf-8"))["passes"]["B"]["calls"]}
    perguntas = {
        t["id"]: (c["id"], t["question"], bool(t.get("attachment")))
        for c in json.loads(CONJUNTO.read_text(encoding="utf-8"))["conversations"]
        for t in c["turns"]
    }
    for linha in amostra:
        m = medido[linha["id"]]
        assert linha["rota"] == m["route"], linha["id"]
        assert linha["modelo"] == m["model_id"], linha["id"]
        assert int(linha["tokens_entrada"]) == m["prompt_tokens"], linha["id"]
        assert int(linha["tokens_saida"]) == m["completion_tokens"], linha["id"]
        assert Decimal(linha["custo_usd"]) == Decimal(m["cost_usd"]), linha["id"]
        conversa, pergunta, anexo = perguntas[linha["id"]]
        assert (linha["conversa"], linha["pergunta"], linha["tem_anexo"]) == (conversa, pergunta, "sim" if anexo else "não")


def test_the_changelog_starts_with_v1_and_goes_back_to_november_25():
    texto = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    titulos = re.findall(r"^## (.+)$", texto, flags=re.M)
    assert titulos[0].startswith("v1.0")
    assert titulos[-1] == "25/11/2026"
