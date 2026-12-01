import json
from pathlib import Path

ROOT = Path("open-webui")
DIGEST = (
    "ghcr.io/open-webui/open-webui"
    "@sha256:ff7f7cbb4545aacec2c22d085b2bc406b299c119bd98747421124a1a6c03795f"
)
PHRASE = (
    "Quando a pergunta, o anexo ou a conversa anterior trazem um CPF ou CNPJ formatado, "
    "a resposta é dada na máquina e o texto não sai da empresa. Fora desse caso não há "
    "garantia: a pergunta pode ser respondida por um modelo de fora, mesmo que traga outro "
    "dado sensível."
)


def test_the_frontend_copy_stays_pinned_to_the_running_digest():
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert f"FROM {DIGEST}" in dockerfile
    assert "open-webui:main" not in dockerfile
    assert "node:22-alpine3.20" in dockerfile
    assert "COPY --from=build /app/build /app/build" in dockerfile
    package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    assert package["version"] == "0.13.5"
    for name in ("LICENSE", "LICENSE_HISTORY", "LICENSE_NOTICE"):
        assert (ROOT / name).read_text(encoding="utf-8").strip()
    sidebar = (ROOT / "src/lib/components/layout/Sidebar.svelte").read_text(encoding="utf-8")
    assert 'id="sidebar-webui-name"' in sidebar
    assert "/static/favicon.png" in sidebar
    assert "LICENSE covers this Open WebUI sidebar logo." in sidebar


def test_the_left_column_keeps_usage_and_records_and_drops_notes():
    sidebar = (ROOT / "src/lib/components/layout/Sidebar.svelte").read_text(encoding="utf-8")
    assert "label: 'Uso e limites', href: '/uso'" in sidebar
    assert "label: 'Registros', href: '/registros'" in sidebar
    assert "'sidebar-uso-button'" in sidebar
    assert "'sidebar-registros-button'" in sidebar
    assert "aria-current={$page.url.pathname === meta.href ? 'page' : undefined}" in sidebar
    hidden = sidebar.split("case 'notes':", 1)[1].split("case 'automations':", 1)[0]
    assert "case 'workspace':" in hidden
    assert "return false" in hidden
    assert "return true" not in hidden
    assert "enable_notes" not in hidden
    assert "permissions?.workspace" not in hidden
    assert "!['notes', 'workspace', 'uso', 'registros'].includes(id)" in sidebar
    assert "{#if false}" in sidebar
    for route in ("notes", "workspace"):
        load = (ROOT / f"src/routes/(app)/{route}/+layout.ts").read_text(encoding="utf-8")
        assert "redirect(307, '/')" in load
    menu = (ROOT / "src/lib/components/layout/Sidebar/UserMenu.svelte").read_text(encoding="utf-8")
    assert menu.count("{#if false}") >= 2


def test_banners_and_models_drop_the_menu_and_the_local_model():
    layout = (ROOT / "src/routes/(app)/+layout.svelte").read_text(encoding="utf-8")
    assert "banner?.id !== 'menu-switch'" in layout
    assert "model?.owned_by !== 'ollama'" in layout
    models = (ROOT / "src/lib/apis/index.ts").read_text(encoding="utf-8")
    assert "model?.owned_by !== 'ollama'" in models
    router = Path("switch/router.py").read_text(encoding="utf-8")
    assert 'LOCAL_MODEL = "local-qwen"' in router
    litellm = Path("litellm/config.yaml").read_text(encoding="utf-8")
    assert "ollama_chat/qwen2.5:7b" in litellm
    banners = json.loads(
        next(
            line.split(":", 1)[1].strip()[1:-1]
            for line in Path("docker-compose.yml").read_text(encoding="utf-8").splitlines()
            if "WEBUI_BANNERS:" in line
        )
    )
    assert banners[0]["id"] == "seguranca"
    assert banners[0]["content"] == PHRASE
    banner = (ROOT / "src/lib/components/common/Banner.svelte").read_text(encoding="utf-8")
    assert "{#if banner.dismissible !== false}" in banner
    navbar = (ROOT / "src/lib/components/chat/Navbar.svelte").read_text(encoding="utf-8")
    assert "if (banner.dismissible === false) return;" in navbar
