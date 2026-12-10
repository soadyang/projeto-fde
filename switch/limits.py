class LimitRejected(ValueError):
    pass


NO_CAP = "O administrador ainda não definiu o teto do setor."
NO_CAP_PAGE = "o administrador ainda não definiu o teto do setor"
COLAB_NO_LIMIT = "Seu gestor ainda não definiu o seu limite."
GESTOR_NO_LIMIT = "Defina seu limite na página de limites antes de usar a rota forte."
WARNING = "Aviso: você atingiu 80% do seu limite mensal na rota forte."
AT_LIMIT_COLAB = (
    "Você atingiu 100% do seu limite mensal na rota forte. "
    "Peça aumento ao gestor do seu setor."
)
AT_LIMIT_GESTOR = (
    "Você atingiu 100% do seu limite mensal na rota forte. "
    "Ajuste seu limite ou use a reserva na página de limites."
)
COUNTER_PREFIX = "Limite do mês (rota forte): "


def parse_token_amount(value, *, allow_null: bool) -> int | None:
    if value is None and allow_null:
        return None
    if isinstance(value, bool) or not isinstance(value, int):
        raise LimitRejected("Informe um número inteiro de tokens.")
    return value


def base_distributed(values) -> int:
    return sum(int(value) for value in values if value is not None)


def month_distributed(pairs) -> int:
    total = 0
    for base, bonus in pairs:
        if base is None:
            continue
        total += int(base) + int(bonus or 0)
    return total


def effective(base, bonus: int = 0):
    if base is None:
        return None
    return int(base) + int(bonus or 0)


def percent(spent: int, limit: int) -> int:
    if limit <= 0:
        return 100
    return (spent * 100) // limit


def assert_cap_fits(new_cap: int, base_sum: int, months: list[tuple[int, int]]) -> None:
    if new_cap < 0:
        raise LimitRejected("O teto não pode ser negativo.")
    if new_cap < base_sum:
        raise LimitRejected(f"Já estão distribuídos {base_sum} tokens neste setor.")
    for distributed, bonus in months:
        if distributed > new_cap + bonus:
            raise LimitRejected(f"Já estão distribuídos {distributed} tokens neste setor.")


def assert_limit_fits(
    new_limit,
    cap,
    others_base: int,
    months: list[tuple[int, int, int]],
) -> None:
    if cap is None:
        raise LimitRejected(NO_CAP)
    if new_limit is not None and new_limit < 0:
        raise LimitRejected("O limite não pode ser negativo.")
    if new_limit is None:
        return
    base_total = others_base + new_limit
    if base_total > cap:
        raise LimitRejected(
            f"A soma dos limites ficaria em {base_total} e o teto do setor é {cap}."
        )
    for others_dist, own_bonus, sector_bonus in months:
        total = others_dist + new_limit + own_bonus
        room = cap + sector_bonus
        if total > room:
            raise LimitRejected(
                f"A soma dos limites ficaria em {total} e o teto do setor é {room}."
            )


def limit_state(pct) -> str | None:
    if pct is None:
        return None
    if pct >= 100:
        return "bloqueado"
    if pct >= 80:
        return "acima de 80%"
    return None


def faixa(pct) -> str | None:
    """A faixa de cor do limite (AD-057), sobre o mesmo percentual inteiro que a tela mostra."""
    if pct is None:
        return None
    if pct >= 100:
        return "bloqueio"
    if pct >= 80:
        return "alta"
    if pct >= 50:
        return "media"
    return "baixa"


def forte_block(role: str, cap, limit, spent: int = 0) -> str | None:
    if role == "colaborador" and limit is None:
        return COLAB_NO_LIMIT
    if cap is None:
        return NO_CAP
    if limit is None:
        return GESTOR_NO_LIMIT
    if spent >= limit:
        if role == "gestor":
            return AT_LIMIT_GESTOR
        return AT_LIMIT_COLAB
    return None


def usage_counter(role: str, cap, limit, spent: int) -> tuple[str, str | None]:
    if role == "colaborador" and limit is None:
        return COUNTER_PREFIX + "sem limite definido", None
    if cap is None:
        return COUNTER_PREFIX + "setor sem teto", None
    if limit is None:
        return COUNTER_PREFIX + "sem limite definido", None
    pct = percent(spent, limit)
    warning = WARNING if pct >= 80 else None
    return f"{COUNTER_PREFIX}{spent} / {limit} tokens ({pct}%)", warning
