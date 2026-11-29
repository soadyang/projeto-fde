from io import BytesIO

from pypdf import PdfReader

REFUSAL = "Só aceito PDF de texto. Este arquivo não pôde ser lido."


class Rejected(Exception):
    pass


def extract_text(content_type: str, data: bytes) -> str:
    mime = (content_type or "").split(";", 1)[0].strip().lower()
    if mime != "application/pdf" or not data.startswith(b"%PDF"):
        raise Rejected()
    try:
        reader = PdfReader(BytesIO(data))
        parts = [(page.extract_text() or "") for page in reader.pages]
    except Exception:
        raise Rejected() from None
    text = "\n".join(parts).strip()
    if not text:
        raise Rejected()
    return text
