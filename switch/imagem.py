"""A imagem do avatar (R3c, porta 7).

O arquivo fica em `<pasta do banco>/avatares/<id da pessoa>.<png|jpg|webp>`. O nome sai só do `id` e do tipo
conferido pelos primeiros bytes; o nome e o `Content-Type` enviados não contam. Até 1.048.576 bytes.
"""

from __future__ import annotations

import os
from pathlib import Path
from urllib.parse import quote

LIMITE = 1_048_576
GRANDE = "A imagem passa de 1 MB."
TIPO_RECUSADO = "Só aceito imagem PNG, JPEG ou WebP."
SO_A_PROPRIA = "Só a própria pessoa envia a imagem dela."
SEM_IMAGEM = "Esta pessoa não tem imagem."
TIPOS = {"png": "image/png", "jpg": "image/jpeg", "webp": "image/webp"}


class ImagemRecusada(ValueError):
    """A recusa do envio: `status` 413 para o tamanho, 422 para o tipo."""

    def __init__(self, status: int, detail: str):
        super().__init__(detail)
        self.status = status
        self.detail = detail


def tipo(dados: bytes) -> str | None:
    """A extensão pelo começo do conteúdo, ou `None` quando não é PNG, JPEG nem WebP."""
    if dados.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if dados.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if len(dados) >= 12 and dados[:4] == b"RIFF" and dados[8:12] == b"WEBP":
        return "webp"
    return None


def conferir(dados: bytes) -> str:
    """Tamanho, depois tipo. Devolve a extensão ou levanta `ImagemRecusada`."""
    if len(dados) > LIMITE:
        raise ImagemRecusada(413, GRANDE)
    extensao = tipo(dados)
    if extensao is None:
        raise ImagemRecusada(422, TIPO_RECUSADO)
    return extensao


async def ler_corpo(stream) -> bytes:
    """Lê o corpo até o teto e não além: passou de 1 MB, para e recusa com 413."""
    partes = []
    total = 0
    async for parte in stream:
        total += len(parte)
        if total > LIMITE:
            raise ImagemRecusada(413, GRANDE)
        partes.append(parte)
    return b"".join(partes)


def pasta(db_path: str | os.PathLike) -> Path:
    return Path(db_path).resolve().parent / "avatares"


def caminho(db_path: str | os.PathLike, user_id: int, extensao: str) -> Path:
    if extensao not in TIPOS:
        raise ValueError(extensao)
    return pasta(db_path) / f"{int(user_id)}.{extensao}"


def gravar(db_path: str | os.PathLike, user_id: int, extensao: str, dados: bytes) -> None:
    """Grava num arquivo temporário e troca de uma vez; as outras extensões da pessoa saem depois."""
    destino = caminho(db_path, user_id, extensao)
    destino.parent.mkdir(parents=True, exist_ok=True)
    temporario = destino.with_name(destino.name + ".tmp")
    temporario.write_bytes(dados)
    os.replace(temporario, destino)


def apagar(db_path: str | os.PathLike, user_id: int, menos: str | None = None) -> None:
    """Apaga os arquivos da pessoa, exceto o da extensão `menos`."""
    for extensao in TIPOS:
        if extensao == menos:
            continue
        try:
            caminho(db_path, user_id, extensao).unlink()
        except FileNotFoundError:
            pass


def url(user_id: int | None, extensao: str | None, gravada_em: str | None) -> str | None:
    """`avatar.imagem`: o endereço com `v` (a hora da gravação), ou `None` quando a pessoa não tem imagem."""
    if user_id is None or not extensao or not gravada_em:
        return None
    return f"/api/avatares/{int(user_id)}?v={quote(str(gravada_em), safe='')}"
