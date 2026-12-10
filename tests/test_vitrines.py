"""R3a, S1: as vitrines da entrada e da tela de modelos (critérios 6 e 7 do plano `versao-banca-r3`)."""

import re

import pytest
from fastapi.testclient import TestClient

from switch.api import create_app
from tests.sessao import como

ADMIN = "admin@empresa.ficticia"


class _Gateway:
    def complete(self, model_id, messages):
        return "texto", 1, 1


@pytest.fixture
def client(tmp_path):
    return TestClient(create_app(db_path=tmp_path / "switch.db", gateway=_Gateway(), api_key="k"))


# Critério 7


def test_modelos_trazem_os_dois_controles_em_breve_na_ordem(client):
    body = como(client, ADMIN).get("/api/modelos").json()
    assert body["controles"] == [
        {"rotulo": "Trocar modelo", "marca": "Em breve"},
        {"rotulo": "Modelo por pessoa", "marca": "Em breve"},
    ]


def test_controles_iguais_em_duas_chamadas(client):
    como(client, ADMIN)
    assert client.get("/api/modelos").json()["controles"] == client.get("/api/modelos").json()["controles"]


def test_a_nota_de_so_leitura_continua(client):
    assert "Esta tela é só de leitura." in como(client, ADMIN).get("/api/modelos").json()["nota"]


# Critério 6


def test_nenhuma_rota_de_sso_google_nem_recuperacao_de_senha(client):
    # A documentação automática do FastAPI (`/docs`, `/docs/oauth2-redirect`) não é rota do `switch`.
    caminhos = [getattr(rota, "path", "") for rota in client.app.routes if not getattr(rota, "path", "").startswith(("/docs", "/redoc", "/openapi"))]
    proibido = {"sso", "google", "oauth", "senha", "recuperar", "recuperacao", "esqueci", "reset", "forgot", "password"}
    achados = [caminho for caminho in caminhos if proibido & set(re.split(r"[/\-_{}.]+", caminho.lower()))]
    assert achados == []
    assert "/api/entrar" in caminhos


@pytest.mark.parametrize("caminho", ["/api/sso", "/api/google", "/api/recuperar-senha", "/api/esqueci-senha"])
def test_pedidos_a_esses_caminhos_nao_chegam_a_uma_rota(client, caminho):
    assert client.post(caminho, json={"email": "x@empresa.ficticia"}).status_code in (404, 405)
