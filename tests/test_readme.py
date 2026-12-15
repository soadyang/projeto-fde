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


TETO_E_LIMITE = (
    "Na primeira subida, nenhum setor tem teto e ninguém tem limite. As rotas de número e simples não passam pelo limite e respondem desde o começo. "
    "A rota forte fica bloqueada até o administrador pôr o teto do setor, em Configurações > Limites, e o gestor do setor dar o limite de cada pessoa, o dele inclusive, em Equipe > Limites. "
    "Até lá, o colaborador vê \"{colab}\", e o gestor vê \"{sem_teto}\" ou, com o teto posto, \"{gestor}\". Teto e limite contam tokens do mês."
)


def test_how_to_run_says_a_new_database_has_no_cap_nor_limit_and_where_each_is_set():
    from switch.limits import COLAB_NO_LIMIT, GESTOR_NO_LIMIT, NO_CAP

    rotas = (ROOT / "web" / "src" / "routes.tsx").read_text(encoding="utf-8")
    admin = next(l for l in rotas.splitlines() if 'key: "configuracoes"' in l)
    gestor = next(l for l in rotas.splitlines() if l.strip().startswith("gestor:"))
    assert 'label: "Configurações"' in admin and '{ key: "limites", label: "Limites" }' in admin
    assert 'label: "Equipe"' in gestor and '{ key: "limites", label: "Limites" }' in gestor
    frase = TETO_E_LIMITE.format(colab=COLAB_NO_LIMIT, sem_teto=NO_CAP, gestor=GESTOR_NO_LIMIT)
    assert frase in _secao("Como rodar")


def test_how_to_run_says_the_administrators_have_no_chat():
    como = _secao("Como rodar")
    assert 'O administrador não tem chat: para perguntar, ele usa "Trocar de pessoa" e passa a um colaborador, como a Ana Lima.' in como
    assert (
        "No chat, a pergunta fica desligada e a busca nas conversas responde. "
        "A Renata não tem chat: para vê-lo só de leitura, troque para uma pessoa do Financeiro, como a Beatriz Rocha."
    ) in como


def test_the_indicators_section_says_the_prepared_database_is_not_in_the_repository():
    assert (
        "no banco preparado em 09/12/2026, que não vem com o repositório: a pasta `data/` fica fora do git, "
        'e num clone novo a tela começa sem uso, com "Ainda não medido" onde não há turno.'
    ) in _secao("Indicadores")


# ---------------------------------------------------------------- rodada readme-visual
IMAGEM = re.compile(r"!\[[^\]]*\]\(([^)\s]+)\)")
IMAGEM_COM_ALT = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)")


def test_every_image_in_the_readme_has_alt_text():
    # Critério 5: cada imagem diz o que mostra.
    imagens = [(alt, c) for alt, c in IMAGEM_COM_ALT.findall(_readme()) if "://" not in c]
    assert len(imagens) == 4
    assert [c for alt, c in imagens if len(alt.split()) < 5] == []


def imagens_que_faltam(texto: str, base: Path) -> list[str]:
    """Os caminhos de imagem citados no markdown que não existem a partir de `base`."""
    return [c for c in IMAGEM.findall(texto) if "://" not in c and not (base / c).is_file()]


def test_every_image_the_readme_cites_exists():
    # Critério 6: imagem citada que não existe faz o teste falhar, com o caminho.
    assert imagens_que_faltam(_readme(), ROOT) == []


def test_a_misspelled_image_path_is_caught():
    texto = _readme().replace("docs/imagens/indicadores.png", "docs/imagens/indicador.png")
    assert imagens_que_faltam(texto, ROOT) == ["docs/imagens/indicador.png"]


def test_the_top_shows_the_indicators_capture_and_the_architecture_before_the_fictitious_note():
    # Critério 2: depois da frase e do selo dos testes, antes da nota de dados fictícios e câmbio.
    secao = _secao("Em uma frase")
    selo, captura, desenho, nota = (
        secao.index("[![Testes]"),
        secao.index("](docs/imagens/indicadores.png)"),
        secao.index("](docs/diagramas/arquitetura.svg)"),
        secao.index("A empresa, as pessoas e os dados são fictícios."),
    )
    assert selo < captura < desenho < nota
    locais = [c for c in IMAGEM.findall(secao) if "://" not in c]
    assert locais == ["docs/imagens/indicadores.png", "docs/diagramas/arquitetura.svg"]
    # "Logo depois": entre o selo e a nota só há as duas imagens.
    meio = secao[secao.index("\n", selo):nota]
    assert IMAGEM.sub("", meio).strip() == ""


def test_how_it_works_shows_the_route_diagram_above_the_table_and_the_chat_below():
    # Critério 8: o desenho da rota acima da tabela, a captura do chat abaixo, e o bloco de texto fica.
    secao = _secao("Como funciona")
    bloco, desenho, tabela, chat = (
        secao.index("navegador ──> switch"),
        secao.index("](docs/diagramas/rotas.svg)"),
        secao.index("| Rota | Quando | Quem responde | Gasta o limite |"),
        secao.index("](docs/imagens/chat.png)"),
    )
    assert bloco < desenho < tabela < chat
    assert IMAGEM.findall(secao) == ["docs/diagramas/rotas.svg", "docs/imagens/chat.png"]


def test_the_system_document_shows_both_diagrams_and_cites_no_missing_image():
    # Critério 10.
    texto = (ROOT / "docs" / "03-sistema.md").read_text(encoding="utf-8")
    assert "](diagramas/arquitetura.svg)" in texto and "](diagramas/rotas.svg)" in texto
    assert imagens_que_faltam(texto, ROOT / "docs") == []


GRUPOS_DOCS = ["Entrega da banca", "Apoio", "Processo"]
LINK = re.compile(r"\]\(<([^>]+)>\)|\]\(([^)\s]+)\)")


def _arquivos_de_docs() -> set[str]:
    """Os arquivos de `docs/` que o git leva (versionados ou novos e não ignorados), menos o próprio índice."""
    import subprocess

    saida = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z", "docs"],
        cwd=ROOT, capture_output=True, check=True,
    ).stdout.decode("utf-8")
    nomes = {n[len("docs/"):] for n in saida.split("\0") if n}
    return {n for n in nomes if (ROOT / "docs" / n).is_file()} - {"README.md"}


def _indice_por_grupo() -> dict[str, list[str]]:
    texto = (ROOT / "docs" / "README.md").read_text(encoding="utf-8")
    assert re.findall(r"^## (.+)$", texto, flags=re.M) == GRUPOS_DOCS
    grupos = {}
    for nome in GRUPOS_DOCS:
        bloco = texto.split(f"## {nome}\n", 1)[1].split("\n## ", 1)[0]
        linhas = [l for l in bloco.splitlines() if l.startswith("| [")]
        grupos[nome] = [next(a or b for a, b in LINK.findall(l)) for l in linhas]
    return grupos


def faltam_no_indice(arquivos: set[str], grupos: dict[str, list[str]]) -> list[str]:
    citados = [c for lista in grupos.values() for c in lista]
    return sorted(arquivos - set(citados))


def test_the_docs_index_lists_every_file_once_in_one_of_three_groups():
    # Critério 11: cada arquivo de docs/ (menos o índice) em exatamente um grupo, com uma linha.
    grupos = _indice_por_grupo()
    citados = [c for lista in grupos.values() for c in lista]
    assert sorted(citados) == sorted(set(citados)), "arquivo citado mais de uma vez"
    assert faltam_no_indice(_arquivos_de_docs(), grupos) == []
    assert sorted(set(citados) - _arquivos_de_docs()) == []
    assert sorted(grupos["Entrega da banca"]) == [
        "01-ontologia.md", "02-contrato-de-sucesso.md", "03-sistema.md", "04-painel-de-evals.md",
        "05-relatorio-de-impacto.md", "06-case.md", "06-case.pdf",
    ]
    assert sorted(grupos["Processo"]) == [
        "Checklist de finalização · Chat corporativo com switch.md", "analise-do-prd-2026-12-02.md",
    ]
    # Cada linha diz o que o arquivo é.
    texto = (ROOT / "docs" / "README.md").read_text(encoding="utf-8")
    vazias = [l for l in texto.splitlines() if l.startswith("| [") and not l.rstrip(" |").split("|")[-1].strip()]
    assert vazias == []


def test_a_new_file_in_docs_without_a_line_in_the_index_is_named():
    # Critério 12: o teste aponta o arquivo que entrou sem linha no índice.
    arquivos = _arquivos_de_docs() | {"novo-documento.md"}
    assert faltam_no_indice(arquivos, _indice_por_grupo()) == ["novo-documento.md"]


def test_the_team_section_links_the_docs_index_and_explains_specs_and_claude():
    # Critério 13.
    equipe = _secao("Equipe")
    assert "](docs/README.md)" in equipe
    assert "`.specs/`" in equipe and "`.claude/`" in equipe


def test_how_to_run_says_the_model_download_size_the_disk_and_how_to_follow_it():
    como = _secao("Como rodar")
    for frase in (
        "Na primeira subida o Compose baixa o `qwen2.5:7b`, de cerca de 4,7 GB, que levou uns 4 minutos no ensaio de 14/12/2026.",
        "Somados os tamanhos que o Docker mostrou nesse ensaio (o modelo e as imagens do Ollama, do LiteLLM e do switch), são perto de 17 GB de disco; deixe folga além disso.",
        "Para acompanhar, em outro terminal, `docker compose logs -f ollama-pull` mostra o download e `docker compose ps -a` mostra o estado de cada serviço.",
    ):
        assert frase in como, frase
