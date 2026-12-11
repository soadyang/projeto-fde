"""R3c, S4: a pessoa envia a própria imagem (critérios 36 a 41 e 45).

Imagens sintéticas, feitas aqui: um quadrado de uma cor em PNG, e cabeçalhos mínimos de JPEG e WebP.
Banco temporário; a pasta `avatares/` nasce ao lado dele.
"""

import asyncio
import sqlite3
import struct
import zlib

import pytest
from fastapi.testclient import TestClient

from switch.api import create_app
from switch.imagem import LIMITE, ImagemRecusada, ler_corpo
from tests.sessao import como

ADMIN = "admin@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
ANA = "ana@empresa.ficticia"
BRUNO = "bruno@empresa.ficticia"
GRANDE = "A imagem passa de 1 MB."
TIPO = "Só aceito imagem PNG, JPEG ou WebP."
SO_A_PROPRIA = "Só a própria pessoa envia a imagem dela."
SO_LEITURA = "Dados de exemplo: só leitura."


def png(lado=8, cor=(240, 200, 0)) -> bytes:
    """Um PNG de verdade, um quadrado de uma cor só."""

    def bloco(tipo, dados):
        return struct.pack(">I", len(dados)) + tipo + dados + struct.pack(">I", zlib.crc32(tipo + dados) & 0xFFFFFFFF)

    linha = b"\x00" + bytes(cor) * lado
    return (
        b"\x89PNG\r\n\x1a\n"
        + bloco(b"IHDR", struct.pack(">IIBBBBB", lado, lado, 8, 2, 0, 0, 0))
        + bloco(b"IDAT", zlib.compress(linha * lado))
        + bloco(b"IEND", b"")
    )


def jpeg() -> bytes:
    return b"\xff\xd8\xff\xe0" + b"\x00\x10JFIF\x00" + b"\x00" * 32 + b"\xff\xd9"


def webp() -> bytes:
    corpo = b"WEBP" + b"VP8 " + struct.pack("<I", 10) + b"\x00" * 10
    return b"RIFF" + struct.pack("<I", len(corpo)) + corpo


def do_tamanho(dados: bytes, total: int) -> bytes:
    return dados + b"\x00" * (total - len(dados))


class Gateway:
    def complete(self, model_id, messages):
        return "resposta sintética", 4, 6


@pytest.fixture
def db(tmp_path):
    return tmp_path / "switch.db"


@pytest.fixture
def client(db):
    return TestClient(create_app(db_path=db, gateway=Gateway(), api_key="k"))


def _id(client, email):
    return client.app.state.store.user_by_email(email)["id"]


def _enviar(client, email, dados, content_type="image/png", **headers):
    return como(client, email).put("/api/perfil/imagem", content=dados, headers={"Content-Type": content_type, **headers})


def _arquivos(db):
    pasta = db.parent / "avatares"
    return sorted(p.name for p in pasta.iterdir()) if pasta.exists() else []


def _eventos(db):
    con = sqlite3.connect(db)
    try:
        return con.execute("SELECT COUNT(*) FROM usage_events").fetchone()[0]
    finally:
        con.close()


# ---------------------------------------------------------------- critério 36


def test_a_png_of_exactly_one_megabyte_is_saved_and_shown(client, db):
    response = _enviar(client, ANA, do_tamanho(png(), LIMITE))
    assert response.status_code == 200, response.text
    imagem = response.json()["pessoa"]["avatar"]["imagem"]
    assert imagem.startswith(f"/api/avatares/{_id(client, ANA)}?v=")
    assert _arquivos(db) == [f"{_id(client, ANA)}.png"]


def test_one_byte_over_is_413_and_nothing_is_saved(client, db):
    response = _enviar(client, ANA, do_tamanho(png(), LIMITE + 1))
    assert response.status_code == 413
    assert response.json()["detail"] == GRANDE
    assert _arquivos(db) == []
    assert como(client, ANA).get("/api/sessao").json()["pessoa"]["avatar"]["imagem"] is None


def test_a_second_upload_replaces_the_first_file(client, db):
    assert _enviar(client, ANA, png()).status_code == 200
    response = _enviar(client, ANA, jpeg(), "image/jpeg")
    assert response.status_code == 200
    assert _arquivos(db) == [f"{_id(client, ANA)}.jpg"]
    assert _enviar(client, ANA, webp(), "image/webp").status_code == 200
    assert _arquivos(db) == [f"{_id(client, ANA)}.webp"]


def test_the_body_is_read_up_to_the_cap_and_not_beyond():
    # Revisão da R3c, P2: passou de 1 MB, a leitura para; o resto do corpo não é pedido.
    lidas = []

    async def corpo():
        for numero in range(8):
            lidas.append(numero)
            yield bytes(LIMITE // 2)

    with pytest.raises(ImagemRecusada) as recusa:
        asyncio.run(ler_corpo(corpo()))
    assert recusa.value.status == 413
    assert lidas == [0, 1, 2]


# ---------------------------------------------------------------- critério 37


@pytest.mark.parametrize(
    ("dados", "content_type"),
    [
        (b'<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>', "image/svg+xml"),
        (b"GIF89a" + b"\x00" * 20, "image/gif"),
        (b"%PDF-1.4\n%sintetico\n", "image/png"),
        (b"", "image/png"),
    ],
    ids=["svg", "gif", "pdf-como-png", "vazio"],
)
def test_content_that_is_not_png_jpeg_or_webp_is_422_without_file_or_event(client, db, dados, content_type):
    antes = _eventos(db)
    response = _enviar(client, ANA, dados, content_type)
    assert response.status_code == 422
    assert response.json()["detail"] == TIPO
    assert _arquivos(db) == []
    assert _eventos(db) == antes


def test_a_png_sent_as_text_is_accepted_because_the_content_counts(client, db):
    assert _enviar(client, ANA, png(), "text/plain").status_code == 200
    assert _arquivos(db) == [f"{_id(client, ANA)}.png"]


# ---------------------------------------------------------------- critério 38


def test_the_file_name_comes_only_from_the_id_and_the_checked_type(client, db):
    response = _enviar(client, ANA, png(), "image/jpeg", **{"Content-Disposition": 'attachment; filename="../../fora.svg"'})
    assert response.status_code == 200
    assert _arquivos(db) == [f"{_id(client, ANA)}.png"]
    assert sorted(p.name for p in db.parent.iterdir() if p.suffix in {".svg", ".png", ".jpg"}) == []


# ---------------------------------------------------------------- critério 39


def test_a_session_from_the_swap_shortcut_cannot_send_or_remove(tmp_path, monkeypatch):
    monkeypatch.setenv("SWITCH_DEMO", "1")
    client = TestClient(create_app(db_path=tmp_path / "demo.db", gateway=Gateway(), api_key="k"))
    como(client, ADMIN)
    assert client.post("/api/trocar", json={"email": ANA}).status_code == 200
    envio = client.put("/api/perfil/imagem", content=png(), headers={"Content-Type": "image/png"})
    assert envio.status_code == 403 and envio.json()["detail"] == SO_A_PROPRIA
    remocao = client.delete("/api/perfil/imagem")
    assert remocao.status_code == 403 and remocao.json()["detail"] == SO_A_PROPRIA
    assert not (tmp_path / "avatares").exists() or list((tmp_path / "avatares").iterdir()) == []


# ---------------------------------------------------------------- critério 40


def test_the_person_removes_their_own_image(client, db):
    assert _enviar(client, ANA, png()).status_code == 200
    response = como(client, ANA).delete("/api/perfil/imagem")
    assert response.status_code == 200
    assert response.json()["pessoa"]["avatar"]["imagem"] is None
    assert _arquivos(db) == []


def test_the_admin_removes_someones_image_and_nobody_else_can(client, db):
    assert _enviar(client, ANA, png()).status_code == 200
    recusa = como(client, HELENA).delete(f"/api/pessoas/{ANA}/imagem")
    assert recusa.status_code == 403
    assert _arquivos(db) == [f"{_id(client, ANA)}.png"]

    response = como(client, ADMIN).delete(f"/api/pessoas/{ANA}/imagem")
    assert response.status_code == 200
    assert response.json()["avatar"]["imagem"] is None
    assert _arquivos(db) == []
    assert como(client, ADMIN).delete("/api/pessoas/ninguem@empresa.ficticia/imagem").status_code == 404


# ---------------------------------------------------------------- critério 41


def test_the_image_is_served_with_the_recorded_type_to_who_has_a_session(client):
    dados = png()
    imagem = _enviar(client, ANA, dados).json()["pessoa"]["avatar"]["imagem"]
    response = como(client, BRUNO).get(imagem)
    assert response.status_code == 200
    assert response.content == dados
    assert response.headers["content-type"] == "image/png"
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["cache-control"] == "private"

    client.cookies.clear()
    assert client.get(imagem).status_code == 401
    assert como(client, ANA).get(f"/api/avatares/{_id(client, BRUNO)}").status_code == 404


# ---------------------------------------------------------------- critério 45


def test_every_place_that_shows_the_avatar_brings_the_image(client):
    imagem = _enviar(client, ANA, png()).json()["pessoa"]["avatar"]["imagem"]
    assert como(client, ANA).get("/api/sessao").json()["pessoa"]["avatar"]["imagem"] == imagem
    pessoas = como(client, ADMIN).get("/api/pessoas").json()["pessoas"]
    assert next(p for p in pessoas if p["email"] == ANA)["avatar"]["imagem"] == imagem
    equipe = como(client, HELENA).get("/api/equipe").json()["pessoas"]
    assert next(p for p in equipe if p["email"] == ANA)["avatar"]["imagem"] == imagem
    uso = como(client, ADMIN).get("/api/uso").json()
    ana = next(u for s in uso["sectors"] for u in s["people"] if u["email"] == ANA)
    assert ana["avatar"]["imagem"] == imagem
    # A cor escolhida continua: ao remover, volta o desenho com ela.
    assert como(client, ANA).put("/api/perfil/cor", json={"cor": "ardosia"}).status_code == 200
    removida = como(client, ANA).delete("/api/perfil/imagem").json()["pessoa"]["avatar"]
    assert removida == {"semente": ANA, "cor": "ardosia", "imagem": None}


# ---------------------------------------------------------------- produto de exemplo: só leitura


def test_the_example_product_refuses_sending_and_removing_with_403(tmp_path, monkeypatch):
    monkeypatch.setenv("SWITCH_EXEMPLO", "1")
    app = create_app(db_path=tmp_path / "exemplo.db", gateway=Gateway(), api_key="k")
    exemplo = TestClient(app)
    pessoa = next(row for row in app.state.store.people()[0] if row["role"] == "colaborador" and row["deactivated_at"] is None)
    como(exemplo, pessoa["email"])
    envio = exemplo.put("/api/perfil/imagem", content=png(), headers={"Content-Type": "image/png"})
    assert envio.status_code == 403 and envio.json()["detail"] == SO_LEITURA
    remocao = exemplo.delete("/api/perfil/imagem")
    assert remocao.status_code == 403 and remocao.json()["detail"] == SO_LEITURA
    assert not (tmp_path / "avatares").exists()
