"""Pesquisa nas próprias conversas (porta 1 do plano `pesquisa`): a regra inteira, sem banco.

Recebe as linhas de `Store.search_turns` e devolve a resposta de `POST /api/pesquisa`. A tela
desenha `antes`, `achado` e `depois` como vieram: não compara, não ordena e não corta.
"""

import unicodedata

MIN_CHARS = 2
MAX_CHARS = 100
MAX_RESULTS = 50
BEFORE = 40
AFTER = 80
ELLIPSIS = "…"

TOO_SHORT = "Digite ao menos 2 caracteres."
TOO_LONG = "A pesquisa tem até 100 caracteres."

# Dentro do turno, o trecho sai do primeiro campo que tiver o texto, nesta ordem (A3).
FIELDS = (("question", "pergunta"), ("attachment_name", "anexo"), ("answer", "resposta"))


class PesquisaInputError(ValueError):
    pass


def squash(text: str) -> str:
    """Qualquer sequência de espaços, tabulações e quebras de linha vira um espaço; sem espaço nas pontas."""
    return " ".join(text.split())


def parse_texto(body) -> str:
    """O texto do corpo, sem espaços nas pontas e com os do meio reduzidos; recusa fora de 2 a 100 (critério 3)."""
    texto = body.get("texto") if isinstance(body, dict) else None
    if not isinstance(texto, str):
        raise PesquisaInputError(TOO_SHORT)
    texto = squash(texto)
    if len(texto) < MIN_CHARS:
        raise PesquisaInputError(TOO_SHORT)
    if len(texto) > MAX_CHARS:
        raise PesquisaInputError(TOO_LONG)
    return texto


def _fold_char(ch: str) -> str:
    """Sem caixa e sem acento ou cedilha: "Ç" vira "c", "Ã" vira "a"."""
    decomposed = unicodedata.normalize("NFD", ch.casefold())
    return "".join(c for c in decomposed if not unicodedata.combining(c))


def fold(text: str) -> str:
    return "".join(_fold_char(ch) for ch in text)


def _find(stored: str | None, needle: str):
    """A primeira ocorrência de `needle` (já dobrado) em `stored`, como (texto reduzido, início, fim) nele; senão `None`.

    A comparação é feita no texto dobrado, e a posição volta para o texto reduzido, para o
    `achado` sair com a caixa e os acentos de quem escreveu.
    """
    if not stored or not needle:
        return None
    text = squash(stored)
    folded = []
    origin = []
    for index, ch in enumerate(text):
        for piece in _fold_char(ch):
            folded.append(piece)
            origin.append(index)
    at = "".join(folded).find(needle)
    if at < 0:
        return None
    start = origin[at]
    end = origin[at + len(needle) - 1] + 1
    # Um acento guardado separado da letra fica com ela.
    while end < len(text) and not _fold_char(text[end]):
        end += 1
    return text, start, end


def _trecho(turno_id, onde: str, found) -> dict:
    text, start, end = found
    left = max(0, start - BEFORE)
    right = min(len(text), end + AFTER)
    antes = text[left:start]
    depois = text[end:right]
    return {
        "turno_id": turno_id,
        "onde": onde,
        "antes": (ELLIPSIS + antes) if left > 0 else antes,
        "achado": text[start:end],
        "depois": (depois + ELLIPSIS) if right < len(text) else depois,
    }


def search(texto: str, rows: list[dict]) -> dict:
    """Uma linha por conversa em que o texto aparece, na ordem da lista do chat, até 50 (critérios 1, 2, 6 a 11).

    `rows` são turnos com `conversation_id`, `title`, `updated_at`, `turn_id`, `question`,
    `attachment_name` e `answer`; só conversas com turno chegam aqui (AD-037). O texto de
    dentro do PDF não está nas linhas e não é pesquisado.
    """
    needle = fold(texto)
    conversations: dict[int, dict] = {}
    for row in rows:
        entry = conversations.setdefault(
            row["conversation_id"],
            {"row": row, "count": 0, "best_turn": None, "trecho": None},
        )
        hit = None
        for column, onde in FIELDS:
            found = _find(row.get(column), needle)
            if found:
                hit = (onde, found)
                break
        if hit is None:
            continue
        entry["count"] += 1
        if entry["best_turn"] is None or row["turn_id"] > entry["best_turn"]:
            entry["best_turn"] = row["turn_id"]
            entry["trecho"] = _trecho(row["turn_id"], *hit)

    found_rows = []
    for entry in conversations.values():
        row = entry["row"]
        trecho = entry["trecho"]
        if trecho is None:
            in_title = _find(row["title"], needle)
            if in_title is None:
                continue
            trecho = _trecho(None, "titulo", in_title)
        found_rows.append(
            {
                "id": row["conversation_id"],
                "titulo": row["title"],
                "atualizada_em": row["updated_at"],
                "turnos_com_texto": entry["count"],
                "trecho": trecho,
            }
        )

    found_rows.sort(key=lambda item: (item["atualizada_em"], item["id"]), reverse=True)
    total = len(found_rows)
    return {
        "texto": texto,
        "resultados": found_rows[:MAX_RESULTS],
        "total": total,
        "mais": total > MAX_RESULTS,
        "vazio": total == 0,
    }
