import json
from pathlib import Path

PHRASE = (
    "Quando a pergunta, o anexo ou a conversa anterior trazem um CPF ou CNPJ formatado, "
    "a resposta é dada na máquina e o texto não sai da empresa. Fora desse caso não há "
    "garantia: a pergunta pode ser respondida por um modelo de fora, mesmo que traga outro "
    "dado sensível."
)


def test_compose_shows_the_security_phrase_and_the_three_routes_setup():
    text = Path("docker-compose.yml").read_text(encoding="utf-8")
    assert PHRASE in text
    banners = _banners(text)
    assert [item["id"] for item in banners] == ["seguranca"]
    assert "menu-switch" not in text
    assert "ghcr.io/open-webui/open-webui:main" not in text
    assert all(item["dismissible"] is False for item in banners)
    security = banners[0]
    assert security["type"] == "warning"
    assert security["title"] == "Aviso"
    assert security["content"] == PHRASE
    assert "<a" not in security["content"]
    webui = text.split("  open-webui:", 1)[1]
    assert "build: ./open-webui" in webui
    assert "image:" not in webui.split("environment:", 1)[0]
    assert "open-webui:/app/backend/data" in webui
    for flag in (
        'ENABLE_OLLAMA_API: "false"',
        'ENABLE_NOTES: "false"',
        'ENABLE_CODE_EXECUTION: "false"',
        'ENABLE_CODE_INTERPRETER: "false"',
        'ENABLE_COMMUNITY_SHARING: "false"',
        'ENABLE_API_KEYS: "${ENABLE_API_KEYS:-false}"',
        'ENABLE_WEB_SEARCH: "false"',
        'ENABLE_IMAGE_GENERATION: "false"',
        'USER_PERMISSIONS_WORKSPACE_MODELS_ACCESS: "false"',
        'USER_PERMISSIONS_WORKSPACE_KNOWLEDGE_ACCESS: "false"',
        'USER_PERMISSIONS_WORKSPACE_PROMPTS_ACCESS: "false"',
        'USER_PERMISSIONS_WORKSPACE_TOOLS_ACCESS: "false"',
        'USER_PERMISSIONS_WORKSPACE_SKILLS_ACCESS: "false"',
        'USER_PERMISSIONS_CHAT_CONTROLS: "false"',
        'USER_PERMISSIONS_CHAT_EXPORT: "false"',
        'USER_PERMISSIONS_CHAT_IMPORT: "false"',
        'USER_PERMISSIONS_CHAT_FILE_UPLOAD: "true"',
        "WEBUI_SECRET_KEY_FILE: ${WEBUI_SECRET_KEY_FILE:-/app/backend/data/.webui_secret_key}",
    ):
        assert flag in webui
    switch = text.split("  switch:", 1)[1].split("  open-webui:", 1)[0]
    assert "OPENWEBUI_BASE_URL: http://open-webui:8080" in switch
    assert "OPENWEBUI_PUBLIC_URL: http://localhost:3000" in switch
    depends = switch.split("depends_on:", 1)[1].split("volumes:", 1)[0]
    assert "open-webui" not in depends
    assert 'ENABLE_CHANNELS: "True"' in text
    for line in text.splitlines():
        if any(word in line for word in ("KEY", "PASSWORD", "SECRET")):
            assert "${" in line
    for flag in (
        "OPENAI_API_BASE_URL: http://switch:8000/v1",
        'ENABLE_FORWARD_USER_INFO_HEADERS: "True"',
        'BYPASS_EMBEDDING_AND_RETRIEVAL: "True"',
        'RAG_FULL_CONTEXT: "True"',
        "CONTENT_EXTRACTION_ENGINE: external",
        "EXTERNAL_DOCUMENT_LOADER_URL: http://switch:8000",
        "qwen2.5:7b",
    ):
        assert flag in text
    litellm = Path("litellm/config.yaml").read_text(encoding="utf-8")
    assert "ollama_chat/qwen2.5:7b" in litellm
    assert "gemini/gemini-4-carbon" in litellm
    cheap = next(entry for entry in litellm.split("\n  - ") if entry.startswith("model_name: cheap-gemini"))
    assert "model: gemini/gemini-3.1-flash-lite" in cheap
    assert "api_key: os.environ/GEMINI_API_KEY" in cheap
    api_keys = [line.strip() for line in litellm.splitlines() if "api_key" in line]
    assert api_keys == ["api_key: os.environ/GEMINI_API_KEY", "api_key: os.environ/GEMINI_API_KEY"]
    example = Path(".env.example").read_text(encoding="utf-8")
    secret_lines = [line for line in example.splitlines() if line.startswith("GEMINI_API_KEY=")]
    assert secret_lines == ["GEMINI_API_KEY="]


def _banners(text: str) -> list:
    line = next(item for item in text.splitlines() if "WEBUI_BANNERS:" in item)
    raw = line.split(":", 1)[1].strip()
    assert raw.startswith("'") and raw.endswith("'")
    return json.loads(raw[1:-1])
