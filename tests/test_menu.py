import re

from fastapi.testclient import TestClient

from switch.api import create_app
from tests.sessao import como

ANA = "ana@empresa.ficticia"
HELENA = "gestor.financeiro@empresa.ficticia"
ADMIN = "admin@empresa.ficticia"
CHAT = "http://localhost:3000"
PROFILES = (
    (HELENA, "Helena Prado · Gestor"),
    (ANA, "Ana Lima · Colaborador"),
    (ADMIN, "Administrador · Administrador"),
)


class _Gateway:
    def complete(self, model_id, messages):
        return "texto da resposta", 4, 6


def _client(tmp_path):
    app = create_app(db_path=tmp_path / "switch.db", gateway=_Gateway(), api_key="test-key")
    return TestClient(app)


def _nav(html: str) -> str:
    return html.split("<nav", 1)[1].split("</nav>", 1)[0]


def _hrefs(html: str) -> list[str]:
    return re.findall(r'href="([^"]*)"', _nav(html))


def test_each_profile_sees_the_menu_on_both_pages(tmp_path, monkeypatch):
    monkeypatch.setenv("OPENWEBUI_PUBLIC_URL", CHAT)
    client = _client(tmp_path)
    for email, who in PROFILES:
        for path, current in (("/uso", "Uso e limites"), ("/registros", "Registros")):
            page = como(client, email).get(path, params={"month": "2026-11"})
            assert page.status_code == 200
            html = page.text
            nav = _nav(html)
            assert who in nav
            assert f'aria-current="page">{current}' in nav
            assert "Chat" in nav and "Uso e limites" in nav and "Registros" in nav
            assert _hrefs(html)[0] == CHAT
            assert "target=" not in nav
            assert "#f5f5f5" in html and "#2d3142" in html
            assert "#4f5d75" in html and "#bf4520" in html
            assert "Geist" in html and "Instrument Serif" in html and "Geist Mono" in html
            assert ".menu a { color: var(--color-accent);" in html
            if email == ANA:
                assert "US$" not in html
                assert "cost_usd" not in html
                assert "cost_label" not in html
                assert ">Custo<" not in html
            if path == "/registros":
                assert 'id="back-uso"' in nav
            else:
                assert 'id="nav-registros"' in nav
                assert 'id="back-uso"' not in nav


def test_the_session_keeps_user_email_out_of_the_links(tmp_path, monkeypatch):
    monkeypatch.delenv("OPENWEBUI_PUBLIC_URL", raising=False)
    client = _client(tmp_path)
    como(client, HELENA)
    cookie_page = client.get("/uso", params={"user_email": ADMIN, "month": "2026-11"})
    assert cookie_page.status_code == 200
    html = cookie_page.text
    assert 'href="/registros?month=2026-11"' in _nav(html)
    assert "user_email" not in _nav(html)
    assert 'data-user-email=""' in html
    assert 'if (email) params.set("user_email", email)' in html
    cookie_records = client.get("/registros", params={"month": "2026-11"})
    assert 'href="/uso?month=2026-11"' in _nav(cookie_records.text)
    assert "user_email" not in _nav(cookie_records.text)
    assert 'data-user-email=""' in cookie_records.text
    assert "Helena Prado · Gestor" in _nav(html)

    client.cookies.clear()
    for path in ("/uso", "/registros"):
        assert client.get(path, params={"user_email": ADMIN, "month": "2026-11"}).status_code == 401


def _month_script(html: str) -> str:
    scripts = re.findall(r"<script>(.*?)</script>", html, re.S)
    return next(script for script in scripts if "nav-registros" in script)


def test_the_month_control_rewrites_the_sibling_link(tmp_path, monkeypatch):
    monkeypatch.setenv("OPENWEBUI_PUBLIC_URL", CHAT)
    client = _client(tmp_path)
    page = como(client, HELENA).get("/uso", params={"month": "2026-11"}).text
    script = _month_script(page)
    assert 'id="nav-registros"' in page
    assert 'month.addEventListener("change"' in script
    assert 'url.searchParams.set("month", month.value)' in script
    assert 'getElementById("nav-registros") || document.getElementById("back-uso")' in script
    records = como(client, ANA).get("/registros", params={"month": "2026-11"}).text
    records_script = _month_script(records)
    assert 'id="back-uso"' in records
    assert 'month.addEventListener("change"' in records_script
    assert 'url.searchParams.set("month", month.value)' in records_script
