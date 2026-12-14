"""Vitrine em camadas: o que as cinco telas nunca fazem (critérios 4, 5, 6, 17 e 38 do plano `vitrine-camadas`, AD-088).

Os testes leem os arquivos do front: a vitrine não chama a API, não guarda nada no navegador, não cita setor fora
dos quatro permitidos, não traz endereço fora de `.example` e não tem campo de senha nem valor de segredo.
"""

import re
from pathlib import Path

import pytest

from switch.jornada import AJUDA

WEB = Path(__file__).resolve().parents[1] / "web" / "src"
VITRINE = WEB / "vitrine"
PAGINAS = [WEB / "pages" / f"{nome}.tsx" for nome in ("ApiSwitch", "Assistentes", "Catalogo", "Canais", "Gestao")]
CHAVES = ["api-switch", "assistentes", "catalogo", "canais", "gestao"]

PROIBIDO_NA_REDE = ["fetch(", "XMLHttpRequest", "WebSocket", "localStorage", "sessionStorage", "indexedDB", "document.cookie"]
CLIENTE_DA_API = re.compile(r"""from\s+["'](@/api|\.\./api|\./api)["']""")
SEGREDO_COM_VALOR = re.compile(r"""\b(senha|password|secret|segredo|token|chave|apiKey|api_key)\s*:\s*["'`]""", re.I)
ENDERECO = re.compile(r"""https?://([^/"'`\s]+)""")


def arquivos() -> list[Path]:
    return sorted(VITRINE.glob("*.ts*")) + PAGINAS


def test_the_files_exist():
    assert (VITRINE / "catalogo.ts").exists() and (VITRINE / "dados.ts").exists()
    for pagina in PAGINAS:
        assert pagina.exists(), pagina


# Critério 5
@pytest.mark.parametrize("arquivo", arquivos(), ids=lambda p: p.name)
def test_no_network_and_no_browser_storage(arquivo):
    texto = arquivo.read_text(encoding="utf-8")
    assert [termo for termo in PROIBIDO_NA_REDE if termo in texto] == []
    assert not CLIENTE_DA_API.search(texto)


def test_the_scan_catches_what_it_forbids():
    assert CLIENTE_DA_API.search('import { api } from "@/api";')
    assert SEGREDO_COM_VALOR.search('{ token: "abc" }')
    assert not SEGREDO_COM_VALOR.search('{ nomeDoSegredo: "Token do sistema de RH" }')
    assert ENDERECO.findall("https://rh.intranet.example/mcp") == ["rh.intranet.example"]


# Critério 6
def test_the_data_cites_only_the_allowed_sectors_and_example_addresses():
    texto = (VITRINE / "dados.ts").read_text(encoding="utf-8")
    for setor in ("Comercial", "Operações", "Operacoes", "Vendas", "Marketing"):
        assert setor not in texto, setor
    hosts = ENDERECO.findall(texto)
    assert hosts, "os dados citam os endereços fictícios dos servidores"
    assert [host for host in hosts if not host.endswith(".example")] == []
    assert not SEGREDO_COM_VALOR.search(texto)


@pytest.mark.parametrize("arquivo", arquivos(), ids=lambda p: p.name)
def test_no_address_outside_example_and_no_secret_value(arquivo):
    texto = arquivo.read_text(encoding="utf-8")
    assert [host for host in ENDERECO.findall(texto) if not host.endswith(".example")] == []
    assert not SEGREDO_COM_VALOR.search(texto)


# Critério 17
@pytest.mark.parametrize("arquivo", arquivos(), ids=lambda p: p.name)
def test_no_password_field(arquivo):
    texto = arquivo.read_text(encoding="utf-8")
    assert "Input.Password" not in texto
    assert not re.search(r"""type=["']password["']""", texto)


# Critério 38
FERRAMENTA_DE_TERCEIRO = re.compile(r"whats\s*app|telegram|slack|teams|discord|signal|messenger", re.I)
ENVIO_DE_ARQUIVO = re.compile(r"""\bUpload\b|type=["']file["']""")


def test_channels_name_no_third_party_tool_and_take_no_file():
    canais = (WEB / "pages" / "Canais.tsx").read_text(encoding="utf-8")
    dados = (VITRINE / "dados.ts").read_text(encoding="utf-8")
    bloco = dados[dados.index('"Canais" (S5)'):]
    for texto in (canais, bloco):
        assert not FERRAMENTA_DE_TERCEIRO.search(texto)
        assert not ENVIO_DE_ARQUIVO.search(texto)
    entradas = re.findall(r'entra: "([^"]+)"', bloco)
    assert len(entradas) == 4
    assert all(re.search(r"login|conta da empresa|identificada", e) for e in entradas)
    assert FERRAMENTA_DE_TERCEIRO.search("Chat no Slack") and ENVIO_DE_ARQUIVO.search("<Upload />")


# Critério 4
def test_each_showcase_help_says_what_it_shows_and_that_nothing_works():
    for chave in CHAVES:
        texto = AJUDA[chave]["texto"]
        assert texto.startswith("Vitrine:"), chave
        assert "nada nesta tela funciona" in texto, chave
    assert "skills" not in AJUDA and "mcp" not in AJUDA
