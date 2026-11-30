import json
import os
import secrets
import threading
import time
from urllib.parse import unquote
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, StreamingResponse

from switch.auth import allowed
from switch.gateway import GatewayError, LiteLLMGateway
from switch.limits import LimitRejected, forte_block, parse_token_amount, usage_counter
from switch.page import render_page, render_registros
from switch.pdf import REFUSAL, Rejected, extract_text
from switch.pricing import cost_usd
from switch.router import LOCAL_MODEL, decide
from switch.session import public_url, resolve
from switch.store import Store
from switch.usage import (
    UsageInputError,
    parse_event_type,
    parse_machine,
    parse_month,
    parse_route_filter,
    present,
    present_registros,
    report,
    scope_snapshot,
)

MODEL_SECTOR = {
    "setor-financeiro": "financeiro",
    "setor-juridico": "juridico",
    "setor-rh": "rh",
}

GATEWAY_FAILURE = "Não foi possível obter resposta do modelo agora. Tente novamente."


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
        text = item[0]
        # The stamp stays so a late chat still sees the PDF. The route does not expire.
        if text and text in blob:
            return text
        return None


def create_app(*, db_path: str, gateway, api_key: str) -> FastAPI:
    app = FastAPI()
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[public_url()],
        allow_credentials=True,
        allow_methods=["GET", "PUT", "POST", "OPTIONS"],
        allow_headers=["Content-Type", "X-User-Email"],
    )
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
        if decision.route == "forte":
            account = app.state.store.account(user["id"])
            blocked = forte_block(user["role"], account["cap"], account["limit"], account["spent"])
            if blocked:
                app.state.store.add_event(
                    user_id=user["id"],
                    sector_id=sector["id"],
                    event_type="blocked_by_limit",
                    route="forte",
                    route_reason="bloqueado por limite",
                )
                raise HTTPException(status_code=429, detail=blocked)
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

    @app.get("/api/uso")
    def api_uso(
        request: Request,
        month: str | None = None,
        machine_monthly_usd: str | None = None,
        user_email: str | None = None,
    ):
        return _usage(request, month, machine_monthly_usd, user_email)

    @app.put("/api/setores/{slug}/teto")
    async def put_cap(request: Request, slug: str, user_email: str | None = None):
        viewer = _viewer(request, user_email)
        if viewer["role"] != "admin":
            raise HTTPException(status_code=403, detail="Só o administrador define o teto do setor.")
        sector = request.app.state.store.sector_by_slug(slug)
        if sector is None:
            raise HTTPException(status_code=404, detail="Este setor não existe.")
        body = await _object_body(request)
        try:
            tokens = parse_token_amount(body.get("monthly_cap_tokens"), allow_null=False)
            return request.app.state.store.set_cap(sector["id"], tokens)
        except LimitRejected as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from None

    @app.put("/api/pessoas/{email}/limite")
    async def put_limit(request: Request, email: str, user_email: str | None = None):
        viewer = _viewer(request, user_email)
        if viewer["role"] != "gestor":
            raise HTTPException(status_code=403, detail="Só o gestor do setor define o limite.")
        target = request.app.state.store.user_by_email(email)
        if target is None:
            raise HTTPException(status_code=404, detail="Esta pessoa não existe.")
        if target["role"] == "admin":
            raise HTTPException(status_code=422, detail="O administrador não tem limite neste setor.")
        if target["sector_id"] != viewer["sector_id"]:
            raise HTTPException(status_code=403, detail="Só o gestor do setor define o limite.")
        body = await _object_body(request)
        try:
            tokens = parse_token_amount(body.get("monthly_limit_tokens"), allow_null=True)
            return request.app.state.store.set_limit(target["id"], tokens)
        except LimitRejected as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from None

    @app.post("/api/pessoas/{email}/bonus")
    async def post_person_bonus(request: Request, email: str, user_email: str | None = None):
        viewer = _viewer(request, user_email)
        if viewer["role"] != "gestor":
            raise HTTPException(status_code=403, detail="Só o gestor do setor dá o bônus.")
        target = request.app.state.store.user_by_email(email)
        if target is None:
            raise HTTPException(status_code=404, detail="Esta pessoa não existe.")
        if target["role"] == "admin":
            raise HTTPException(status_code=422, detail="O administrador não tem limite neste setor.")
        if target["sector_id"] != viewer["sector_id"]:
            raise HTTPException(status_code=403, detail="Só o gestor do setor dá o bônus.")
        tokens, month = await _bonus_input(request)
        try:
            return request.app.state.store.add_user_bonus(target["id"], tokens, month)
        except LimitRejected as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from None

    @app.post("/api/setores/{slug}/bonus")
    async def post_sector_bonus(request: Request, slug: str, user_email: str | None = None):
        viewer = _viewer(request, user_email)
        if viewer["role"] != "admin":
            raise HTTPException(status_code=403, detail="Só o administrador sobe o teto do mês.")
        sector = request.app.state.store.sector_by_slug(slug)
        if sector is None:
            raise HTTPException(status_code=404, detail="Este setor não existe.")
        tokens, month = await _bonus_input(request)
        try:
            return request.app.state.store.add_sector_bonus(sector["id"], tokens, month)
        except LimitRejected as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from None

    @app.get("/api/registros")
    def api_registros(
        request: Request,
        month: str | None = None,
        event_type: str | None = None,
        route: str | None = None,
        user_email: str | None = None,
    ):
        return _registros(request, month, event_type, route, user_email)

    @app.get("/registros")
    def registros_page(
        request: Request,
        month: str | None = None,
        event_type: str | None = None,
        route: str | None = None,
        user_email: str | None = None,
    ):
        payload = _registros(request, month, event_type, route, user_email)
        viewer, via_cookie = _identity(request, user_email)
        return HTMLResponse(
            render_registros(payload, user_email="" if via_cookie else viewer["email"])
        )

    @app.get("/uso")
    def uso_page(
        request: Request,
        month: str | None = None,
        machine_monthly_usd: str | None = None,
        user_email: str | None = None,
    ):
        payload = _usage(request, month, machine_monthly_usd, user_email)
        viewer, via_cookie = _identity(request, user_email)
        return HTMLResponse(
            render_page(
                payload,
                user_email="" if via_cookie else viewer["email"],
                machine_query=payload.get("machine_monthly_usd") or "",
            )
        )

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
        account = app.state.store.account(user["id"])
        counter, warning = usage_counter(
            user["role"], account["cap"], account["limit"], account["spent"]
        )
        visible = text + footer(decision, prompt_tokens, completion_tokens, total, counter, warning)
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


def _viewer(request: Request, user_email: str | None) -> dict:
    user, _via_cookie = _identity(request, user_email)
    return user


def _identity(request: Request, user_email: str | None) -> tuple[dict, bool]:
    found = getattr(request.state, "switch_identity", None)
    if found is not None:
        return found
    resolved = resolve(request, user_email)
    user = request.app.state.store.user_by_email(resolved.email) if resolved.email else None
    if user is None:
        raise HTTPException(status_code=403, detail="Não reconheço este usuário.")
    found = (user, resolved.via_cookie)
    request.state.switch_identity = found
    return found


def _usage(request: Request, month: str | None, machine_raw: str | None, user_email: str | None):
    viewer = _viewer(request, user_email)
    try:
        month_key = parse_month(month)
        machine = parse_machine(machine_raw)
    except UsageInputError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from None
    snap = scope_snapshot(request.app.state.store.snapshot(month_key), viewer)
    payload = report(
        snap["sectors"],
        snap["users"],
        snap["events"],
        month=month_key,
        machine_monthly_usd=machine,
    )
    return present(payload, viewer)


def _registros(request, month, event_type, route, user_email):
    viewer = _viewer(request, user_email)
    try:
        month_key = parse_month(month)
        kind = parse_event_type(event_type)
        chosen = parse_route_filter(route)
    except UsageInputError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from None
    snap = scope_snapshot(request.app.state.store.snapshot(month_key), viewer)
    payload = report(
        snap["sectors"],
        snap["users"],
        snap["events"],
        month=month_key,
        machine_monthly_usd=None,
    )
    return present_registros(payload, viewer, kind, chosen)


async def _bonus_input(request: Request) -> tuple[int, str]:
    body = await _object_body(request)
    try:
        tokens = parse_token_amount(body.get("tokens"), allow_null=False)
        month = parse_month(body.get("month"))
    except (LimitRejected, UsageInputError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from None
    return tokens, month


async def _object_body(request: Request) -> dict:
    try:
        body = await request.json()
    except Exception:
        raise HTTPException(status_code=422, detail="Informe um número inteiro de tokens.") from None
    if not isinstance(body, dict):
        raise HTTPException(status_code=422, detail="Informe um número inteiro de tokens.")
    return body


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


def footer(decision, prompt_tokens: int, completion_tokens: int, total: int, counter: str, warning: str | None) -> str:
    text = (
        f"\n\nRota: {ROUTE_LABEL[decision.route]}\n"
        f"Motivo: {decision.reason}\n"
        f"Modelo: {decision.model_id}\n"
        f"Tokens: {prompt_tokens} + {completion_tokens} = {total}\n"
        f"{counter}"
    )
    if warning:
        text += f"\n{warning}"
    return text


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
