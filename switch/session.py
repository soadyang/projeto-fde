import hashlib
import hmac
import os
import secrets

COOKIE = "switch_sessao"
HOURS = 12
DENIED = "O e-mail ou a senha não conferem."
NO_SESSION = "Entre com seu e-mail e senha."

_N, _R, _P = 2**14, 8, 1


def public_url() -> str:
    return os.environ.get("OPENWEBUI_PUBLIC_URL", "http://localhost:3000").rstrip("/")


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = _scrypt(password, salt, _N, _R, _P)
    return f"scrypt${_N}${_R}${_P}${salt.hex()}${digest.hex()}"


def check_password(password: str, stored: str | None) -> bool:
    if not stored:
        # Mesmo custo de quando a pessoa tem senha: a demora não diz se o e-mail existe.
        _scrypt(password, b"\0" * 16, _N, _R, _P)
        return False
    try:
        scheme, n, r, p, salt, digest = stored.split("$")
        if scheme != "scrypt":
            return False
        got = _scrypt(password, bytes.fromhex(salt), int(n), int(r), int(p))
    except ValueError:
        return False
    return hmac.compare_digest(got, bytes.fromhex(digest))


def new_token() -> str:
    return secrets.token_urlsafe(32)


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def demo_on() -> bool:
    return os.environ.get("SWITCH_DEMO", "").strip() == "1"


def demo_password() -> str:
    return os.environ.get("SWITCH_DEMO_PASSWORD", "")


def _scrypt(password: str, salt: bytes, n: int, r: int, p: int) -> bytes:
    return hashlib.scrypt(
        password.encode("utf-8"), salt=salt, n=n, r=r, p=p, maxmem=64 * 1024 * 1024, dklen=32
    )
