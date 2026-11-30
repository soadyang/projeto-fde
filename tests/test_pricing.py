from decimal import Decimal

from switch.pricing import cost_usd


def test_local_model_costs_zero():
    assert cost_usd("local-qwen", 500, 200) == Decimal("0.000000")


def test_official_gemini_table_on_real_tokens():
    # 500 de entrada a US$ 4 / MTok + 200 de saída a US$ 20 / MTok.
    assert cost_usd("strong-gemini", 500, 200) == Decimal("0.006000")


def test_zero_tokens_cost_zero():
    assert cost_usd("strong-gemini", 0, 0) == Decimal("0.000000")


def test_cheap_gemini_text_rate():
    # 500 de entrada a US$ 0,25 / MTok + 200 de saída a US$ 1,50 / MTok.
    assert cost_usd("cheap-gemini", 500, 200) == Decimal("0.000425")
    assert cost_usd("cheap-gemini", 0, 0) == Decimal("0.000000")
