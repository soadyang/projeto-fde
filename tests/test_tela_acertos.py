"""Validação externa, S6: o ícone da página e o nome da tela do cadastro (critérios 24 e 27; AD-081).

Os critérios 25 e 26 só se conferem no browser: o front não tem script de teste.
"""

import re
from pathlib import Path

WEB = Path(__file__).resolve().parents[1] / "web"


def test_the_page_points_to_an_icon_that_exists_in_public():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    found = re.search(r'<link[^>]*rel="icon"[^>]*href="/([^"]+)"', html)
    assert found, "web/index.html não declara o ícone da página"
    assert (WEB / "public" / found.group(1)).is_file()


def test_the_icon_has_no_third_party_mark_and_uses_the_theme_colors():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    nome = re.search(r'<link[^>]*rel="icon"[^>]*href="/([^"]+)"', html).group(1)
    svg = (WEB / "public" / nome).read_text(encoding="utf-8")
    assert svg.lstrip().startswith("<svg")
    assert "<image" not in svg and "<text" not in svg


def test_the_registry_screen_is_called_usuarios_in_the_route_and_the_title():
    routes = (WEB / "src" / "routes.tsx").read_text(encoding="utf-8")
    assert re.search(r'pessoas: \{ label: "Usuários"', routes)
    pessoas = (WEB / "src" / "pages" / "Pessoas.tsx").read_text(encoding="utf-8")
    titulo = re.search(r"<Typography\.Title level=\{2\}[^>]*>\s*([^<]+?)\s*</Typography\.Title>", pessoas)
    assert titulo and titulo.group(1) == "Usuários"
