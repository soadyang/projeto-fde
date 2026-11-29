import json
import os
import secrets
import threading
import time
from urllib.parse import unquote
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import StreamingResponse

from switch.auth import allowed
from switch.gateway import GatewayError, LiteLLMGateway
from switch.pdf import REFUSAL, Rejected, extract_text
from switch.pricing import cost_usd
from switch.router import LOCAL_MODEL, decide
from switch.store import Store

MODEL_SECTOR = {
    "setor-financeiro": "financeiro",
    "setor-juridico": "juridico",
    "setor-rh": "rh",
}

GATEWAY_FAILURE = "Não foi possível obter resposta do modelo agora. Tente novamente."
CACHE_TTL = 120


class AttachmentCache:
    def __init__(self):
        self._items: dict[str, tuple[str, float]] = {}
        self._lock = threading.Lock()

    def put(self, email: str, text: str) -> None:
        with self._lock:
            self._items[email.casefold()] = (text, time.monotonic())

    def match(self, email: str, blob: str) -> str | None:
        with self._lock:
            item = self._items.get(email.casefold())
        if not item:
            return None
        text, stored_at = item
        if time.monotonic() - stored_at > CACHE_TTL:
            return None
        if text and text in blob:
            return text
        return None


def create_app(*, db_path: str, gateway, api_key: str) -> FastAPI:
    app = FastAPI()
    store = Store(db_path)
    store.init()
    app.state.store = store
    app.state.gateway = gateway
    app.state.api_key = api_key
    app.state.cache = AttachmentCache()

    @app.get("/v1/models")
    def models(request: Request):
        _require_key(request)
        data = [
            {"id": model_id, "object": "model", "owned_by": "switch"}
            for model_id in MODEL_SECTOR
        ]
        return {"object": "list", "data": data}

    @app.post("/v1/chat/completions")
    async def chat(request: Request):
        _require_key(request)
        body = await _json_body(request)
        model = body.get("model")
        if not isinstance(model, str) or model not in MODEL_SECTOR:
            raise HTTPException(status_code=422, detail="Este setor não existe.")
        user = _user(request)
        sector = app.state.store.sector_by_slug(MODEL_SECTOR[model])
        if not allowed(user, sector["slug"]):
            app.state.store.add_event(
                user_id=user["id"],
                sector_id=sector["id"],
                event_type="access_denied",
            )
            raise HTTPException(status_code=403, detail="Você não tem acesso a este setor.")

        messages = body.get("messages")
        if not isinstance(messages, list) or not messages:
            raise HTTPException(status_code=422, detail="Envie uma pergunta.")
        current, history = split_messages(messages)
        blob = "\n".join([current, *history])
        attachment = app.state.cache.match(user["email"], blob)
        question = current.replace(attachment, " ").strip() if attachment and attachment in current else current
        if not question.strip() and not attachment:
            raise HTTPException(status_code=422, detail="Envie uma pergunta.")

        # shortcut: prompt interno do Open WebUI começa com "### Task:", upgrade se uma pergunta real usar esse prefixo.
        if question.lstrip().startswith("### Task:"):
            return await _complete(
                app, body, model, messages, LOCAL_MODEL, record=None
            )

        decision = decide(question, attachment, history)
        return await _complete(
            app,
            body,
            model,
            messages,
            decision.model_id,
            record=(user, sector, decision),
        )

    @app.put("/process")
    async def process(request: Request):
        _require_key(request)
        user = _user(request)
        data = await request.body()
        try:
            text = extract_text(request.headers.get("content-type", ""), data)
        except Rejected:
            app.state.store.add_event(
                user_id=user["id"],
                sector_id=user["sector_id"],
                event_type="attachment_rejected",
            )
            raise HTTPException(status_code=422, detail=REFUSAL) from None
        app.state.cache.put(user["email"], text)
        filename = unquote(request.headers.get("x-filename") or "")
        return {"page_content": text, "metadata": {"source": filename}}

    return app


async def _complete(app, body, model, messages, model_id, record):
    try:
        text, prompt_tokens, completion_tokens = app.state.gateway.complete(model_id, messages)
    except GatewayError:
        raise HTTPException(status_code=502, detail=GATEWAY_FAILURE) from None
    total = prompt_tokens + completion_tokens
    visible = text
    if record is not None:
        user, sector, decision = record
        visible = text + footer(decision, prompt_tokens, completion_tokens, total)
        app.state.store.add_event(
            user_id=user["id"],
            sector_id=sector["id"],
            event_type="turn",
            route=decision.route,
            route_reason=decision.reason,
            model_id=decision.model_id,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            cost_usd=float(cost_usd(decision.model_id, prompt_tokens, completion_tokens)),
        )
    if body.get("stream") is True:
        return StreamingResponse(_sse(visible, model), media_type="text/event-stream")
    return _completion(visible, model, prompt_tokens, completion_tokens, total)


def _require_key(request: Request) -> None:
    expected = request.app.state.api_key or ""
    got = _bearer(request.headers.get("authorization"))
    if not expected or not got or not secrets.compare_digest(got, expected):
        raise HTTPException(status_code=401, detail="Credencial inválida.")


def _bearer(header: str | None) -> str:
    if not header:
        return ""
    scheme, _, value = header.partition(" ")
    if scheme.lower() != "bearer":
        return ""
    return value.strip()


def _user(request: Request) -> dict:
    email = (request.headers.get("x-openwebui-user-email") or "").strip()
    user = request.app.state.store.user_by_email(email)
    if user is None:
        raise HTTPException(status_code=401, detail="Não reconheço este usuário.")
    return user


async def _json_body(request: Request) -> dict:
    try:
        body = await request.json()
    except Exception:
        raise HTTPException(status_code=422, detail="Envie uma pergunta.") from None
    if not isinstance(body, dict):
        raise HTTPException(status_code=422, detail="Envie uma pergunta.")
    return body


def split_messages(messages: list) -> tuple[str, list[str]]:
    last_user = None
    for index, message in enumerate(messages):
        if isinstance(message, dict) and message.get("role") == "user":
            last_user = index
    if last_user is None:
        return "", [_content(message) for message in messages]
    current = _content(messages[last_user])
    history = [_content(message) for index, message in enumerate(messages) if index != last_user]
    return current, history


def _content(message) -> str:
    if not isinstance(message, dict):
        return ""
    content = message.get("content") or ""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for part in content:
            if isinstance(part, dict) and part.get("type") == "text":
                parts.append(part.get("text") or "")
        return "\n".join(parts)
    return ""


ROUTE_LABEL = {"numero": "número", "simples": "simples", "forte": "forte"}


def footer(decision, prompt_tokens: int, completion_tokens: int, total: int) -> str:
    return (
        f"\n\nRota: {ROUTE_LABEL[decision.route]}\n"
        f"Motivo: {decision.reason}\n"
        f"Modelo: {decision.model_id}\n"
        f"Tokens: {prompt_tokens} + {completion_tokens} = {total}"
    )


def _completion(text, model, prompt_tokens, completion_tokens, total) -> dict:
    return {
        "id": f"chatcmpl-{uuid4().hex}",
        "object": "chat.completion",
        "model": model,
        "choices": [
            {
                "index": 0,
                "message": {"role": "assistant", "content": text},
                "finish_reason": "stop",
            }
        ],
        "usage": {
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": total,
        },
    }


def _sse(text: str, model: str):
    chunk = {
        "id": f"chatcmpl-{uuid4().hex}",
        "object": "chat.completion.chunk",
        "model": model,
        "choices": [{"index": 0, "delta": {"role": "assistant", "content": text}, "finish_reason": None}],
    }
    done = {
        "id": chunk["id"],
        "object": "chat.completion.chunk",
        "model": model,
        "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}],
    }
    yield f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"
    yield f"data: {json.dumps(done, ensure_ascii=False)}\n\n"
    yield "data: [DONE]\n\n"


def _default_gateway() -> LiteLLMGateway:
    return LiteLLMGateway(
        os.environ.get("LITELLM_BASE_URL", "http://litellm:4000"),
        os.environ.get("LITELLM_API_KEY", ""),
    )


app = create_app(
    db_path=os.environ.get("SWITCH_DB_PATH", "data/switch.db"),
    gateway=_default_gateway(),
    api_key=os.environ.get("SWITCH_API_KEY", ""),
)
