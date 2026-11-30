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
    assert '<a href=\\"http://localhost:8000/uso\\" target=\\"_blank\\">Ver uso e limites</a>' in text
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
