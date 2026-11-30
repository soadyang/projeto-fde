from decimal import Decimal, ROUND_HALF_UP

from switch.usage import MACHINE_NOTICE, format_usd

EXCEEDS = "máquina sozinha já excede a licença"
TABLE_PRICE = "preço de tabela"
AUTHOR_CHOICE = "escolha do autor"
ALL_STRONG = "100% na rota forte"
ALL_SIMPLE = "100% na rota simples"


def breakeven(
    *,
    strong_cost_per_token,
    simple_cost_per_token,
    mix_cost_per_token,
    avg_turn_tokens,
    employees=200,
    license_min="20",
    license_max="30",
    machine_monthly_usd=None,
) -> dict:
    staff = int(employees)
    low = _money(license_min)
    high = _money(license_max)
    turn = _money(avg_turn_tokens)
    if machine_monthly_usd is None:
        share = Decimal("0.00")
        machine_value = None
        machine_notice = MACHINE_NOTICE
    else:
        machine = _money(machine_monthly_usd)
        share = (machine / Decimal(staff)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        machine_value = f"{machine.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP):.2f}"
        machine_notice = None
    return {
        "employees": staff,
        "license_label": TABLE_PRICE,
        "license_min": f"{low:.2f}",
        "license_max": f"{high:.2f}",
        "machine_monthly_usd": machine_value,
        "machine_notice": machine_notice,
        "machine_share_usd": f"{share:.2f}",
        "avg_turn_tokens": format(turn, "f"),
        "scenarios": [
            _scenario("forte", ALL_STRONG, strong_cost_per_token, low, high, share, turn),
            _scenario("simples", ALL_SIMPLE, simple_cost_per_token, low, high, share, turn),
            _scenario("mix", AUTHOR_CHOICE, mix_cost_per_token, low, high, share, turn),
        ],
    }


def render_breakeven(result: dict) -> str:
    lines = [
        f"{result['employees']} colaboradores. Licença de {format_usd(Decimal(result['license_min']))} a {format_usd(Decimal(result['license_max']))} por usuário no mês, {result['license_label']}.",
    ]
    if result["machine_notice"]:
        lines.append(result["machine_notice"] + ".")
    else:
        lines.append(f"Parcela da máquina: {format_usd(Decimal(result['machine_share_usd']))} por pessoa.")
    lines.append(f"Turno médio medido: {_pt(Decimal(result['avg_turn_tokens']))} tokens.")
    for scenario in result["scenarios"]:
        lines.append(_scenario_line(scenario))
    return "\n".join(lines)


def _scenario(scenario_id, label, cost_per_token, low, high, share, turn) -> dict:
    cost = _money(cost_per_token)
    points = [_point(license_usd, share, cost, turn) for license_usd in (low, high)]
    return {
        "id": scenario_id,
        "label": label,
        "cost_per_token": format(cost, "f"),
        "points": points,
    }


def _point(license_usd, share, cost, turn) -> dict:
    balance = (license_usd - share).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    point = {"license_usd": f"{license_usd:.2f}"}
    if share >= license_usd or cost <= 0 or turn <= 0:
        point["notice"] = EXCEEDS if share >= license_usd else "o custo medido por token é zero"
        return point
    tokens = (balance / cost).to_integral_value(rounding=ROUND_HALF_UP)
    turns = (Decimal(tokens) / turn).to_integral_value(rounding=ROUND_HALF_UP)
    point["balance_usd"] = f"{balance:.2f}"
    point["tokens"] = int(tokens)
    point["turns"] = int(turns)
    return point


def _scenario_line(scenario: dict) -> str:
    points = scenario["points"]
    if all("tokens" in point for point in points):
        return (
            f"{scenario['label']}: {_pt(points[0]['tokens'])} a {_pt(points[1]['tokens'])} "
            f"tokens por pessoa no mês, cerca de {_pt(points[0]['turns'])} a {_pt(points[1]['turns'])} turnos. "
            f"Na licença de {format_usd(Decimal(points[0]['license_usd']))}, o saldo pago por uso é {format_usd(Decimal(points[0]['balance_usd']))}."
        )
    bits = []
    for point in points:
        if "tokens" in point:
            bits.append(
                f"em {format_usd(Decimal(point['license_usd']))}, {_pt(point['tokens'])} tokens por pessoa no mês, cerca de {_pt(point['turns'])} turnos"
            )
        else:
            bits.append(f"em {format_usd(Decimal(point['license_usd']))}, {point['notice']}")
    return f"{scenario['label']}: " + "; ".join(bits) + "."


def _money(value) -> Decimal:
    return value if isinstance(value, Decimal) else Decimal(str(value))


def _pt(value) -> str:
    return f"{Decimal(value).to_integral_value(rounding=ROUND_HALF_UP):,}".replace(",", ".")
