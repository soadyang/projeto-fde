import os

import httpx
from fastapi import HTTPException, Request

# 401 and 403 are a closed session. Any other failure still has the cookie, so it does not fall back.
UNAVAILABLE = "Não foi possível confirmar sua sessão no chat agora. Tente novamente."
_TIMEOUT = 3.0


class Resolved:
    def __init__(self, email: str, via_cookie: bool):
        self.email = email
        self.via_cookie = via_cookie


def base_url() -> str:
    return os.environ.get("OPENWEBUI_BASE_URL", "http://open-webui:8080").rstrip("/")


def public_url() -> str:
    return os.environ.get("OPENWEBUI_PUBLIC_URL", "http://localhost:3000").rstrip("/")


def resolve(request: Request, user_email: str | None) -> Resolved:
    token = request.cookies.get("token")
    token = token.strip() if isinstance(token, str) else ""
    if token:
        email = _email_from_chat(token)
        if email is not None:
            return Resolved(email, True)
    header = (request.headers.get("x-user-email") or "").strip()
    if header:
        return Resolved(header, False)
    return Resolved((user_email or "").strip(), False)


def _email_from_chat(token: str) -> str | None:
    try:
        response = httpx.get(
            f"{base_url()}/api/v1/auths/",
            headers={"Authorization": f"Bearer {token}"},
            timeout=_TIMEOUT,
        )
    except httpx.HTTPError:
        raise HTTPException(status_code=503, detail=UNAVAILABLE) from None
    if response.status_code in (401, 403):
        return None
    if response.status_code != 200:
        raise HTTPException(status_code=503, detail=UNAVAILABLE)
    email = _email(response)
    if email is None:
        raise HTTPException(status_code=503, detail=UNAVAILABLE)
    return email


def _email(response) -> str | None:
    try:
        body = response.json()
    except ValueError:
        return None
    if not isinstance(body, dict):
        return None
    email = body.get("email")
    if not isinstance(email, str) or not email.strip():
        return None
    return email.strip()
