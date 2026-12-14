"""S9 da versão da banca: a ajuda de cada tela vem do switch (critério 55)."""

import re
from pathlib import Path

from fastapi.testclient import TestClient

from switch.api import create_app
from switch.jornada import AVISO_PERCENTUAL
from tests.sessao import como

ROUTES = Path(__file__).resolve().parents[1] / "web" / "src" / "routes.tsx"


def chaves_de_rota(texto: str) -> list[str]:
    """As chaves do tipo `RouteKey` em `web/src/routes.tsx`."""
    tipo = re.search(r"export type RouteKey\s*=\s*([^;]+);", texto)
    assert tipo, "routes.tsx não declara o tipo RouteKey"
    return re.findall(r'"([^"]+)"', tipo.group(1))


def faltando(ajuda: dict, chaves: list[str]) -> list[str]:
    return [chave for chave in chaves if not (ajuda.get(chave) or {}).get("texto")]


def test_reads_the_route_keys_from_the_front():
    chaves = chaves_de_rota(ROUTES.read_text(encoding="utf-8"))
    assert "inicio" in chaves and "como-funciona" in chaves and "ranking" in chaves and len(chaves) == 17
    # Vitrine em camadas (critério 4, AD-092): saem "skills" e "mcp", entram as cinco vitrines.
    assert "skills" not in chaves and "mcp" not in chaves
    assert {"api-switch", "assistentes", "catalogo", "canais", "gestao"} <= set(chaves)


def test_a_route_key_without_help_is_caught():
    chaves = chaves_de_rota('export type RouteKey = "inicio" | "nova";')
    assert faltando({"inicio": {"titulo": "Início", "texto": "algo"}}, chaves) == ["nova"]
    assert faltando({"inicio": {"titulo": "Início", "texto": ""}}, ["inicio"]) == ["inicio"]


def test_every_route_key_has_help_in_the_api(tmp_path):
    client = TestClient(create_app(db_path=str(tmp_path / "switch.db"), gateway=None, api_key="k"))
    como(client, "ana@empresa.ficticia")
    body = client.get("/api/como-funciona").json()
    chaves = chaves_de_rota(ROUTES.read_text(encoding="utf-8"))
    assert faltando(body["ajuda"], chaves) == []
    assert set(body["ajuda"]) == set(chaves)
    for entrada in body["ajuda"].values():
        assert set(entrada) == {"titulo", "texto"} and entrada["titulo"]


def test_help_uses_the_warning_percentage_of_the_rule():
    from switch.jornada import AJUDA

    assert f"{AVISO_PERCENTUAL}%" in AJUDA["inicio"]["texto"]
