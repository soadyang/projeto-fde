from decimal import Decimal, ROUND_HALF_UP

# Dólar por 1 milhão de tokens. Vigência do forte: 01/12/2026.
RATES = {
    "local-qwen": (Decimal("0"), Decimal("0")),
    "cheap-gemini": (Decimal("0.25"), Decimal("1.50")),
    "strong-gemini": (Decimal("4"), Decimal("20")),
}

_MILLION = Decimal("1000000")
_QUANT = Decimal("0.000001")


def cost_usd(model_id: str, prompt_tokens: int, completion_tokens: int) -> Decimal:
    prompt_rate, completion_rate = RATES[model_id]
    raw = (
        Decimal(prompt_tokens) * prompt_rate + Decimal(completion_tokens) * completion_rate
    ) / _MILLION
    return raw.quantize(_QUANT, rounding=ROUND_HALF_UP)
