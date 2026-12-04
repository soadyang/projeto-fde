"""Conversas guardadas: histórico, mensagens ao modelo e a resposta do turno em duas linhas (door 7)."""

import json
import sqlite3
from decimal import Decimal

from switch.gateway import GatewayError
from switch.limits import percent, usage_counter
from switch.pricing import cost_usd
from switch.usage import format_usd, rate_info, with_brl

ADMIN_DENIED = "O administrador não pergunta no chat."
NOT_YOURS = "Esta conversa não é sua."
NOT_FOUND = "Esta conversa não existe."
EMPTY = "Envie uma pergunta."
GATEWAY_FAILURE = "Não foi possível obter resposta do modelo agora. Tente novamente."


def history(turns: list[dict]) -> list[str]:
    """A conversa anterior que `decide` lê: pergunta, anexo e resposta de cada turno gravado."""
    texts = []
    for turn in turns:
        texts.append(turn["question"])
        if turn["attachment_text"]:
            texts.append(turn["attachment_text"])
        texts.append(turn["answer"])
    return texts


def user_content(question: str, attachment: dict | None) -> str:
    if not attachment:
        return question
    name = attachment.get("name") or attachment.get("attachment_name")
    text = attachment.get("text") or attachment.get("attachment_text")
    return f"{question}\n\n[Anexo: {name}]\n{text}".strip()


def messages(turns: list[dict], question: str, attachment: dict | None) -> list[dict]:
    out = []
    for turn in turns:
        earlier = (
            {"attachment_name": turn["attachment_name"], "attachment_text": turn["attachment_text"]}
            if turn["attachment_text"]
            else None
        )
        out.append({"role": "user", "content": user_content(turn["question"], earlier)})
        out.append({"role": "assistant", "content": turn["answer"]})
    out.append({"role": "user", "content": user_content(question, attachment)})
    return out


def present_turn(row: dict, rate) -> dict:
    cost = Decimal(str(round(float(row["cost_usd"] or 0), 6))).quantize(Decimal("0.000001"))
    return with_brl(
        {
            "id": row["id"],
            "criado_em": row["created_at"],
            "pergunta": row["question"],
            "anexo": row["attachment_name"],
            "resposta": row["answer"],
            "rota": row["route"],
            "motivo": row["route_reason"],
            "modelo": row["model_id"],
            "tokens_entrada": int(row["prompt_tokens"] or 0),
            "tokens_saida": int(row["completion_tokens"] or 0),
            "tokens_total": int(row["total_tokens"] or 0),
            "cost_usd": f"{cost:.6f}",
            "cost_label": format_usd(cost),
        },
        rate,
    )


def present_conversation(row: dict) -> dict:
    return {"id": row["id"], "titulo": row["title"], "atualizada_em": row["updated_at"]}


def account_view(user: dict, account: dict) -> dict:
    text, warning = usage_counter(user["role"], account["cap"], account["limit"], account["spent"])
    limit = account["limit"]
    pct = None if limit is None or account["cap"] is None else percent(account["spent"], limit)
    return {"limite": limit, "gasto": account["spent"], "percentual": pct, "aviso": warning, "texto": text}


def _line(payload: dict) -> str:
    return json.dumps(payload, ensure_ascii=False) + "\n"


def turn_lines(*, store, gateway, user, conversation_id, question, attachment, decision, earlier, rate):
    """Linha 1 com a rota antes de chamar o modelo; linha 2 com o turno gravado ou o erro."""
    yield _line({"tipo": "rota", "rota": decision.route, "motivo": decision.reason, "modelo": decision.model_id})
    try:
        text, prompt_tokens, completion_tokens = gateway.complete(
            decision.model_id, messages(earlier, question, attachment)
        )
        row = store.add_turn(
            conversation_id=conversation_id,
            user_id=user["id"],
            sector_id=user["sector_id"],
            question=question,
            attachment=attachment,
            answer=text,
            route=decision.route,
            route_reason=decision.reason,
            model_id=decision.model_id,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            cost_usd=float(cost_usd(decision.model_id, prompt_tokens, completion_tokens)),
        )
    except (GatewayError, sqlite3.Error):
        yield _line({"tipo": "erro", "detalhe": GATEWAY_FAILURE})
        return
    yield _line(
        {
            "tipo": "resposta",
            "turno": present_turn(row, rate),
            "conversa": present_conversation(store.conversation(conversation_id)),
            "conta": account_view(user, store.account(user["id"])),
            "cotacao": rate_info(rate),
        }
    )
