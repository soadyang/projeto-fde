"""Conversas guardadas: histórico, mensagens ao modelo e a resposta do turno em duas linhas (door 7)."""

import json
import sqlite3
from decimal import Decimal

from switch.gateway import GatewayError
from switch.jornada import NOTA_LIMITE, dica_do_motivo
from switch.limits import WARNING, faixa, forte_block, percent
from switch.pricing import cost_usd
from switch.usage import _mil, format_usd, own_month, rate_info, tokens_label, with_brl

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
            "motivo_dica": dica_do_motivo(row["route_reason"]),
            "modelo": row["model_id"],
            "tokens_entrada": int(row["prompt_tokens"] or 0),
            "tokens_saida": int(row["completion_tokens"] or 0),
            "tokens_total": int(row["total_tokens"] or 0),
            "tokens_label": tokens_label(row["prompt_tokens"] or 0, row["completion_tokens"] or 0, row["total_tokens"] or 0),
            "cost_usd": f"{cost:.6f}",
            "cost_label": format_usd(cost),
        },
        rate,
    )


def present_conversation(row: dict) -> dict:
    return {"id": row["id"], "titulo": row["title"], "atualizada_em": row["updated_at"]}


PREVIA_MAX = 140


def present_historico(row: dict) -> dict:
    """Uma conversa do histórico do chat (critérios 68 e 70): o total de tokens dos turnos e a prévia,
    os primeiros 140 caracteres da primeira pergunta. A data e a hora ficam com a tela, no fuso de quem lê."""
    total = int(row.get("tokens_total") or 0)
    return {
        **present_conversation(row),
        "tokens_total": total,
        "tokens_total_label": f"{_mil(total)} tokens",
        "previa": (row.get("first_question") or "")[:PREVIA_MAX],
    }


def esta_conversa(turns: list[dict]) -> str:
    """A linha abaixo do campo de pergunta (critério 69): entrada e saída somadas dos turnos da conversa."""
    entrada = sum(int(turn.get("prompt_tokens") or 0) for turn in turns)
    saida = sum(int(turn.get("completion_tokens") or 0) for turn in turns)
    return f"Esta conversa: entrada {_mil(entrada)} · saída {_mil(saida)} tokens"


def account_view(store, user: dict, rate) -> dict:
    """A conta da pessoa no mês: total na rota forte contra o limite, e o total em todas as rotas.

    `GET /api/conta` e a linha 2 do turno devolvem o mesmo formato, para a barra do chat
    mudar sem outro pedido (critérios 48 a 53).
    """
    account = store.account(user["id"])
    cap, limit, spent = account["cap"], account["limit"], account["spent"]
    blocked = forte_block(user["role"], cap, limit, spent)
    if limit is None or cap is None:
        pct, state, text = None, "sem_limite", blocked
    else:
        pct = percent(spent, limit)
        state = "bloqueio" if pct >= 100 else "aviso" if pct >= 80 else "normal"
        text = f"{_mil(spent)} / {_mil(limit)} tokens ({pct}%)"
    return {
        "limite": limit,
        "gasto": spent,
        "percentual": pct,
        "faixa": faixa(pct),
        "estado": state,
        "aviso": WARNING if state in ("aviso", "bloqueio") else None,
        "mensagem": blocked,
        "texto": text,
        "nota": NOTA_LIMITE,
        "mes": with_brl(own_month(store.month_turns(user["id"])), rate),
    }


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
    turns = store.turns(conversation_id)
    yield _line(
        {
            "tipo": "resposta",
            "turno": present_turn(row, rate),
            # O item do histórico sobe com o total e a prévia já somados (critérios 68 e 70). Só a conversa
            # em que se escreve chega a responder, então ela nunca é só para leitura (R3c, porta 5).
            "conversa": {
                **present_historico(
                    {
                        **store.conversation(conversation_id),
                        "tokens_total": sum(int(turn.get("total_tokens") or 0) for turn in turns),
                        "first_question": turns[0]["question"] if turns else "",
                    }
                ),
                "somente_leitura": False,
                "aviso": None,
            },
            "esta_conversa": esta_conversa(turns),
            "conta": account_view(store, user, rate),
            "cotacao": rate_info(rate),
        }
    )
