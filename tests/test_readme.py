"""O README que a banca abre primeiro (plano `versao-banca`, S2, critérios 12 a 16)."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SECOES = [
    "Em uma frase",
    "Dor e problema",
    "O que resolve e o que não resolve",
    "Indicadores",
    "Como funciona",
    "Como rodar",
    "Falhas conhecidas e limites",
    "Handover",
    "Equipe",
]


def _readme() -> str:
    return (ROOT / "README.md").read_text(encoding="utf-8")


def _variaveis() -> list[str]:
    texto = (ROOT / ".env.example").read_text(encoding="utf-8")
    return re.findall(r"^([A-Z][A-Z0-9_]*)=", texto, flags=re.M)


def test_the_readme_has_the_nine_sections_in_order():
    assert re.findall(r"^## (.+)$", _readme(), flags=re.M) == SECOES


def test_every_env_example_variable_is_in_the_readme():
    variaveis = _variaveis()
    assert len(variaveis) == 7
    faltam = [v for v in variaveis if f"`{v}`" not in _readme()]
    assert faltam == []


def test_the_readme_does_not_teach_the_old_way_in():
    texto = _readme()
    assert "X-OpenWebUI-User-Email" not in texto
    assert "user_email" not in texto


def test_how_to_run_names_the_password_the_address_and_one_command():
    secao = _readme().split("## Como rodar", 1)[1].split("\n## ", 1)[0]
    assert "docker compose up --build" in secao
    assert "http://localhost:8000" in secao
    assert "Sem ela ninguém entra" in secao
    assert len(re.findall(r"`[a-z.]+@empresa\.ficticia`", secao)) == 8


def test_the_first_line_says_product_who_and_how_it_is_charged():
    primeira = _readme().split("## Em uma frase", 1)[1].strip().splitlines()[0]
    assert primeira.startswith("Produto para empresas")
    assert "implantação" in primeira and "sustentação" in primeira and "provedor" in primeira


def test_the_readme_says_where_the_code_is():
    # Plano `revisao-3-8-10`, critério 28: a entrega 3 e o começo de "Como funciona" dizem onde está o código.
    texto = _readme()
    entrega = next(l for l in texto.splitlines() if l.startswith("| 3 · Sistema funcionando |"))
    como = texto.split("## Como funciona", 1)[1].strip().split("\n\n", 1)[0]
    for trecho in (entrega, como):
        assert "`switch/`" in trecho and "`web/`" in trecho, trecho
        assert "Python" in trecho and "React" in trecho, trecho
        assert "`src/`" in trecho, trecho


# ---------------------------------------------------------------- rodada pendencias-aulao, S3 (critério 26)
def test_how_to_run_says_the_python_the_project_requires_and_how_long_the_tests_take():
    exigido = re.search(r'requires-python = ">=(\d+\.\d+)"', (ROOT / "pyproject.toml").read_text(encoding="utf-8")).group(1)
    secao = _readme().split("## Como rodar", 1)[1].split("\n## ", 1)[0]
    testes = secao[secao.index("Os testes não chamam modelo nenhum"):]
    assert f"Python {exigido} ou mais novo" in testes
    assert "ambiente virtual" in testes
    assert re.search(r"cerca de \d+ minutos", testes)


# ---------------------------------------------------------------- rodada readme-compose (S5 da pendencias-aulao)
def _secao(nome: str) -> str:
    texto = _readme()
    inicio = texto.index(f"## {nome}\n")
    fim = texto.find("\n## ", inicio + 1)
    return texto[inicio: fim if fim != -1 else None]


def test_how_to_run_says_a_new_database_has_no_cap_nor_limit_and_where_each_is_set():
    from switch.limits import COLAB_NO_LIMIT

    rotas = (ROOT / "web" / "src" / "routes.tsx").read_text(encoding="utf-8")
    for grupo in ("Configurações", "Equipe"):
        assert f'label: "{grupo}"' in rotas, grupo
    assert 'label: "Limites"' in rotas
    como = _secao("Como rodar")
    for marca in (
        "nenhum setor tem teto e ninguém tem limite",
        COLAB_NO_LIMIT,
        "As rotas de número e simples não passam pelo limite",
        "Configurações > Limites",
        "Equipe > Limites",
    ):
        assert marca in como, marca


def test_how_to_run_says_the_administrators_have_no_chat():
    como = _secao("Como rodar")
    assert "O administrador não tem chat" in como
    assert "A Renata também não tem chat" in como


def test_the_indicators_section_says_the_prepared_database_is_not_in_the_repository():
    indicadores = _secao("Indicadores")
    assert "não vem com o repositório" in indicadores
    assert "num clone novo" in indicadores


def test_how_to_run_says_the_model_download_size_the_disk_and_how_to_follow_it():
    como = _secao("Como rodar")
    for marca in ("4,7 GB", "17 GB", "docker compose logs -f ollama-pull", "docker compose ps -a"):
        assert marca in como, marca
