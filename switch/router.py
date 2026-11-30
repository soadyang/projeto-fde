import re
from dataclasses import dataclass

CPF_RE = re.compile(r"\d{3}\.\d{3}\.\d{3}-\d{2}")
CNPJ_RE = re.compile(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}")

# Palavra inteira, com um s de plural. "compareço" não é "compare".
KEYWORDS = (
    "contrato",
    "cláusula",
    "parecer",
    "relatório",
    "analise",
    "análise",
    "compare",
    "comparação",
    "estratégia",
    "plano detalhado",
    "reescreva o documento",
)

SIMPLE_LIMIT = 200
LOCAL_MODEL = "local-qwen"
CHEAP_MODEL = "cheap-gemini"
STRONG_MODEL = "strong-gemini"


@dataclass(frozen=True)
class Decision:
    route: str
    reason: str
    model_id: str


def decide(message: str, attachment_text: str | None, history: list[str]) -> Decision:
    reason = _number_reason(message or "", attachment_text, history)
    if reason:
        return Decision("numero", reason, LOCAL_MODEL)
    if _is_simple(message or "", attachment_text):
        return Decision("simples", "pedido curto e direto", CHEAP_MODEL)
    return Decision("forte", "nenhum dos dois", STRONG_MODEL)


def _number_reason(message: str, attachment: str | None, history: list[str]) -> str | None:
    # Mensagem, depois anexo, depois conversa anterior. CPF antes de CNPJ.
    if CPF_RE.search(message):
        return "havia CPF na mensagem"
    if CNPJ_RE.search(message):
        return "havia CNPJ na mensagem"
    if attachment and CPF_RE.search(attachment):
        return "havia CPF no anexo"
    if attachment and CNPJ_RE.search(attachment):
        return "havia CNPJ no anexo"
    if any(CPF_RE.search(turn or "") for turn in history):
        return "havia CPF na conversa anterior"
    if any(CNPJ_RE.search(turn or "") for turn in history):
        return "havia CNPJ na conversa anterior"
    return None


def _has_keyword(text: str) -> bool:
    folded = text.casefold()
    for word in KEYWORDS:
        needle = re.escape(word.casefold())
        if re.search(rf"(?<!\w){needle}s?(?!\w)", folded):
            return True
    return False


def _is_simple(message: str, attachment: str | None) -> bool:
    if attachment:
        return False
    text = message.strip()
    if len(text) > SIMPLE_LIMIT:
        return False
    return not _has_keyword(text)
