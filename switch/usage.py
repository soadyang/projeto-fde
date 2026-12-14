import re
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from switch.avatar import avatar
from switch.imagem import url
from switch.pricing import cost_usd
from switch.limits import (
    AT_LIMIT_COLAB,
    AT_LIMIT_GESTOR,
    COLAB_NO_LIMIT,
    NO_CAP_PAGE,
    WARNING,
    effective,
    faixa,
    limit_state,
    month_distributed,
    percent,
)


MOVED = "mudou de setor"


def _mil(n: int) -> str:
    return f"{int(n):,}".replace(",", ".")


def tokens_label(prompt: int, completion: int, total: int) -> str:
    """O que cada parcela dos tokens mede (critério 40): "entrada 1.160 · saída 2.416 · total 3.576"."""
    return f"entrada {_mil(prompt)} · saída {_mil(completion)} · total {_mil(total)}"


SAFETY = (
    "Quando a pergunta, o anexo ou a conversa anterior trazem um CPF ou CNPJ formatado, "
    "a resposta é dada na máquina e o texto não sai da empresa. Fora desse caso não há "
    "garantia: a pergunta pode ser respondida por um modelo de fora, mesmo que traga outro "
    "dado sensível."
)
EMPTY_MONTH = "nenhum uso neste mês"
MACHINE_NOTICE = "custo da máquina não incluído"
ROUTES = ("numero", "simples", "forte")
ROUTE_LABEL = {"numero": "número", "simples": "simples", "forte": "forte"}
EVENT_LABEL = {
    "turn": "turno",
    "access_denied": "entrada recusada",
    "attachment_rejected": "anexo recusado",
    "blocked_by_limit": "bloqueado por limite",
    "person_swap": "troca de pessoa",
}
_QUANT = Decimal("0.000001")


class UsageInputError(ValueError):
    pass


def parse_month(value: str | None, *, now: datetime | None = None) -> str:
    if value is None or not value.strip():
        moment = now or datetime.now().astimezone()
        return moment.strftime("%Y-%m")
    text = value.strip()
    if not re.fullmatch(r"\d{4}-\d{2}", text):
        raise UsageInputError("Informe o mês como AAAA-MM.")
    if not 1 <= int(text[5:]) <= 12:
        raise UsageInputError("Informe o mês como AAAA-MM.")
    return text


def today_local():
    """O dia de hoje no relógio que grava `created_at` e `month_key` (séries no tempo, R3b)."""
    return datetime.now().astimezone().date()


def parse_machine(value: str | None) -> Decimal | None:
    if value is None or not str(value).strip():
        return None
    text = str(value).strip()
    if "," in text and "." in text:
        raise UsageInputError("Informe o custo da máquina em dólares.")
    text = text.replace(",", ".")
    try:
        amount = Decimal(text)
    except InvalidOperation:
        raise UsageInputError("Informe o custo da máquina em dólares.") from None
    if not amount.is_finite() or amount < 0:
        raise UsageInputError("Informe o custo da máquina em dólares.")
    return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def machine_from_env(value: str | None) -> Decimal | None:
    """Custo da máquina informado por quem instala; vazio ou inválido conta como não informado."""
    try:
        return parse_machine(value)
    except UsageInputError:
        return None


def format_usd(amount: Decimal) -> str:
    quantized = Decimal(amount).quantize(_QUANT, rounding=ROUND_HALF_UP)
    sign = "-" if quantized < 0 else ""
    whole, frac = f"{abs(quantized):.6f}".split(".")
    frac = frac.rstrip("0")
    if len(frac) < 2:
        frac = frac.ljust(2, "0")
    return f"{sign}US$ {whole},{frac}"


def format_brl(amount: Decimal) -> str:
    usd = format_usd(amount)
    sign = "-" if usd.startswith("-") else ""
    return f"{sign}R$ " + usd.removeprefix("-").removeprefix("US$ ")


def parse_rate(value: str | None) -> Decimal | None:
    if value is None or not str(value).strip():
        return None
    text = str(value).strip()
    if "," in text and "." in text:
        return None
    try:
        rate = Decimal(text.replace(",", "."))
    except InvalidOperation:
        return None
    if not rate.is_finite() or rate <= 0:
        return None
    return rate


def with_brl(payload, rate: Decimal | None):
    """Põe ao lado de cada custo em dólar (`*_usd`) o valor em real, pela cotação informada."""
    if isinstance(payload, list):
        return [with_brl(item, rate) for item in payload]
    if not isinstance(payload, dict):
        return payload
    out = {}
    for key, value in payload.items():
        out[key] = with_brl(value, rate)
        if rate is None or not key.endswith("_usd") or not isinstance(value, str):
            continue
        stem = key.removesuffix("_usd")
        brl = (Decimal(value) * rate).quantize(_QUANT, rounding=ROUND_HALF_UP)
        out[f"{stem}_brl"] = f"{brl:.6f}"
        out[f"{stem}_brl_label"] = format_brl(brl)
    return out


def rate_info(rate: Decimal | None) -> dict | None:
    if rate is None:
        return None
    stated = rate.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return {"usd_brl": f"{rate}", "label": "R$ " + f"{stated:.2f}".replace(".", ",")}


def _money(value) -> Decimal:
    if value is None or value == "":
        return Decimal("0.000000")
    return Decimal(str(round(float(value), 6))).quantize(_QUANT)


def _blank() -> dict:
    return {
        "tokens": 0,
        "prompt_tokens": 0,
        "completion_tokens": 0,
        "cost": Decimal("0"),
        "turns": {route: 0 for route in ROUTES},
    }


def _add(bucket: dict, event: dict) -> None:
    bucket["tokens"] += int(event.get("total_tokens") or 0)
    bucket["prompt_tokens"] += int(event.get("prompt_tokens") or 0)
    bucket["completion_tokens"] += int(event.get("completion_tokens") or 0)
    bucket["cost"] += _money(event.get("cost_usd"))
    route = event.get("route")
    if route in bucket["turns"]:
        bucket["turns"][route] += 1


def _public(bucket: dict) -> dict:
    cost = bucket["cost"].quantize(_QUANT, rounding=ROUND_HALF_UP)
    return {
        "tokens": bucket["tokens"],
        "cost_usd": f"{cost:.6f}",
        "cost_label": format_usd(cost),
        "turns": dict(bucket["turns"]),
    }


def _when(value: str) -> str:
    if len(value) >= 16:
        return value[:16].replace("T", " ")
    return value


def _strong_spent(events) -> dict:
    spent: dict = {}
    for event in events:
        if event.get("event_type") != "turn" or event.get("route") != "forte":
            continue
        user_id = event.get("user_id")
        spent[user_id] = spent.get(user_id, 0) + int(event.get("total_tokens") or 0)
    return spent


def own_month(events) -> dict:
    """Total do mês de uma pessoa, em todas as rotas: a mesma soma que "Uso" faz (critério 49)."""
    bucket = _blank()
    for event in events:
        if event.get("event_type") == "turn":
            _add(bucket, event)
    total = _public(bucket)
    total["prompt_tokens"] = bucket["prompt_tokens"]
    total["completion_tokens"] = bucket["completion_tokens"]
    return total


def _viewer_dict(viewer: dict) -> dict:
    return {
        "email": viewer["email"],
        "name": viewer["name"],
        "role": viewer["role"],
        "sector_slug": viewer.get("sector_slug"),
    }


def report(sectors, users, events, *, month: str, machine_monthly_usd: Decimal | None) -> dict:
    turns = [event for event in events if event.get("event_type") == "turn"]
    by_sector: dict = {}
    by_user: dict = {}
    by_model: dict = {}
    strong = _strong_spent(events)
    for event in turns:
        by_sector.setdefault(event.get("sector_id"), []).append(event)
        by_user.setdefault(event.get("user_id"), []).append(event)
        by_model.setdefault(event.get("model_id") or "", []).append(event)

    company = _blank()
    for event in turns:
        _add(company, event)

    sector_rows = []
    for sector in sectors:
        bucket = _blank()
        sector_events = by_sector.get(sector["id"], [])
        for event in sector_events:
            _add(bucket, event)
        pairs = []
        people = []
        # Porta 6 da R3c: quem tem turno gravado no setor no mês entra na lista, mesmo que esteja noutro
        # setor ou perfil hoje; a soma das pessoas continua igual ao total do setor.
        with_turns = {event.get("user_id") for event in sector_events}
        for user in users:
            member = user.get("sector_id") == sector["id"] and user.get("role") != "admin"
            if not member and user["id"] not in with_turns:
                continue
            person = _blank()
            person_events = [
                event for event in by_user.get(user["id"], []) if event.get("sector_id") == sector["id"]
            ]
            for event in person_events:
                _add(person, event)
            base_limit = user.get("monthly_limit_tokens") if member else None
            bonus = int(user.get("bonus_tokens") or 0) if member else 0
            if member:
                pairs.append((base_limit, bonus))
            deactivated = user.get("deactivated_at") is not None
            # A desativada só aparece no mês em que tem turno no setor (critério 25).
            if deactivated and not person_events:
                continue
            limit = effective(base_limit, bonus)
            spent = user["spent_strong_tokens"] if "spent_strong_tokens" in user else strong.get(user["id"], 0)
            pct = None if limit is None else percent(spent, limit)
            row = _public(person)
            row["name"] = user["name"]
            row["email"] = user["email"]
            row["cargo"] = user.get("job_title")
            row["avatar"] = avatar(user["email"], user.get("avatar_color"), url(user.get("id"), user.get("avatar_image"), user.get("avatar_image_at")))
            row["role"] = user.get("role")
            row["desativada"] = deactivated
            row["monthly_limit_tokens"] = base_limit
            row["bonus_tokens"] = bonus
            row["effective_limit_tokens"] = limit
            row["spent_strong_tokens"] = spent
            state = limit_state(pct)
            row["percent"] = pct
            row["faixa"] = faixa(pct)
            row["state"] = state
            label = "sem limite" if limit is None else f"{_mil(spent)} / {_mil(limit)} ({pct}%)"
            row["percent_label"] = label if not state else f"{label} {state}"
            # Quem está na lista só pelo turno gravado aqui: sem limite e sem percentual neste setor.
            row["mudou_de_setor"] = not member
            if not member:
                row["percent_label"] = MOVED
            # A mesma frase que o chat mostra no estado (AD-035): 100% do perfil, ou o aviso de 80%.
            if pct is not None and pct >= 100:
                row["warning"] = AT_LIMIT_GESTOR if user.get("role") == "gestor" else AT_LIMIT_COLAB
            else:
                row["warning"] = WARNING if pct is not None and pct >= 80 else None
            row.update(_estimate_part(person_events, PERSON_ESTIMATE))
            people.append(row)
        people.sort(key=lambda row: (-row["tokens"], row["name"].casefold()))
        base_cap = sector.get("monthly_cap_tokens")
        sector_bonus = int(sector.get("bonus_tokens") or 0)
        room = effective(base_cap, sector_bonus)
        distributed = month_distributed(pairs)
        public = _public(bucket)
        public["name"] = sector["name"]
        public["slug"] = sector["slug"]
        public["people"] = people
        public["monthly_cap_tokens"] = base_cap
        public["bonus_tokens"] = sector_bonus
        public["effective_cap_tokens"] = room
        public["distributed_tokens"] = distributed
        public["reserve_tokens"] = None if room is None else room - distributed
        public["cap_notice"] = NO_CAP_PAGE if base_cap is None else None
        public["notice"] = EMPTY_MONTH if sum(public["turns"].values()) == 0 else None
        public.update(_estimate_part(sector_events, SECTOR_ESTIMATE))
        sector_rows.append(public)
    sector_rows.sort(key=lambda row: (row["notice"] is not None, row["name"].casefold()))

    model_rows = []
    for model_id, group in by_model.items():
        bucket = _blank()
        for event in group:
            _add(bucket, event)
        row = _public(bucket)
        row["model_id"] = model_id
        model_rows.append(row)
    model_rows.sort(key=lambda row: row["model_id"])

    recent = sorted(
        events,
        key=lambda event: (event.get("created_at") or "", event.get("id") or 0),
        reverse=True,
    )
    event_rows = []
    for event in recent:
        cost = _money(event.get("cost_usd"))
        prompt = int(event.get("prompt_tokens") or 0)
        completion = int(event.get("completion_tokens") or 0)
        total = int(event.get("total_tokens") or (prompt + completion))
        route = event.get("route")
        event_rows.append(
            {
                "id": event.get("id"),
                "created_at": event.get("created_at") or "",
                "when": _when(event.get("created_at") or ""),
                "name": event.get("user_name") or "",
                "email": event.get("user_email") or "",
                "avatar": avatar(event.get("user_email") or "", event.get("user_avatar_color"), url(event.get("user_id"), event.get("user_avatar_image"), event.get("user_avatar_image_at"))),
                "sector": event.get("sector_name") or "sem setor",
                "event_type": event.get("event_type"),
                "event_label": EVENT_LABEL.get(event.get("event_type"), ""),
                "route": route,
                "route_label": ROUTE_LABEL.get(route, ""),
                "route_reason": event.get("route_reason") or "",
                "model_id": event.get("model_id") or "",
                "prompt_tokens": prompt,
                "completion_tokens": completion,
                "total_tokens": total,
                "tokens_label": tokens_label(prompt, completion, total),
                "cost_usd": f"{cost:.6f}",
                "cost_label": format_usd(cost),
            }
        )

    if machine_monthly_usd is None:
        machine_value = None
        machine_notice = MACHINE_NOTICE
        machine_label = None
    else:
        stated = machine_monthly_usd.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        machine_value = f"{stated:.2f}"
        machine_notice = None
        machine_label = format_usd(stated)

    return {
        "month": month,
        "safety": SAFETY,
        "machine_monthly_usd": machine_value,
        "machine_notice": machine_notice,
        "machine_label": machine_label,
        "company": _public(company),
        "sectors": sector_rows,
        "models": model_rows,
        "events": event_rows,
        "estimated_empty": not any(_saves(event) for event in events),
        **_estimate(events, machine_monthly_usd),
    }


def _saves(event: dict) -> bool:
    return event.get("event_type") == "turn" and event.get("route") in ("simples", "numero")


def _estimate(events, machine: Decimal | None) -> dict:
    simples = Decimal("0")
    numero = Decimal("0")
    for event in events:
        if not _saves(event):
            continue
        gross = cost_usd(
            "strong-gemini",
            int(event.get("prompt_tokens") or 0),
            int(event.get("completion_tokens") or 0),
        )
        delta = gross - _money(event.get("cost_usd"))
        if event.get("route") == "simples":
            simples += delta
        else:
            numero += delta
    gross_total = simples + numero
    result = {
        "estimated_simples_usd": f"{simples.quantize(_QUANT):.6f}",
        "estimated_simples_label": f"{format_usd(simples)} estimado",
        "estimated_numero_usd": f"{numero.quantize(_QUANT):.6f}",
        "estimated_numero_label": f"{format_usd(numero)} estimado",
        "estimated_gross_usd": f"{gross_total.quantize(_QUANT):.6f}",
        "estimated_gross_label": f"{format_usd(gross_total)} estimado",
        "estimated_net_usd": None,
        "estimated_net_label": None,
    }
    if machine is not None:
        net = (gross_total - machine).quantize(_QUANT)
        result["estimated_net_usd"] = f"{net:.6f}"
        result["estimated_net_label"] = f"{format_usd(net)} estimado"
    return result


# Porta 2: setor e pessoa usam os nomes do total; nenhum dos dois tem saldo.
SECTOR_ESTIMATE = (
    "estimated_numero_usd",
    "estimated_numero_label",
    "estimated_simples_usd",
    "estimated_simples_label",
    "estimated_gross_usd",
    "estimated_gross_label",
)
PERSON_ESTIMATE = ("estimated_gross_usd", "estimated_gross_label")


def _estimate_part(events, keys) -> dict:
    full = _estimate(events, None)
    return {key: full[key] for key in keys}


def parse_event_type(value: str | None) -> str | None:
    if value is None or not value.strip():
        return None
    if value not in EVENT_LABEL:
        raise UsageInputError("Informe um tipo de registro válido.")
    return value


def parse_route_filter(value: str | None) -> str | None:
    if value is None or not value.strip():
        return None
    if value not in ROUTES:
        raise UsageInputError("Informe uma rota válida.")
    return value


SUMMARY_TYPES = ("turn", "blocked_by_limit", "access_denied", "attachment_rejected")
MODELOS = ("local-qwen", "cheap-gemini", "strong-gemini")
MODELO_DESCONHECIDO = "Modelo desconhecido."


def parse_model_filter(value: str | None) -> str | None:
    """O filtro de modelo do registro (critério 64): um dos três apelidos que o registro grava, ou nada."""
    if value is None or not value.strip():
        return None
    if value not in MODELOS:
        raise UsageInputError(MODELO_DESCONHECIDO)
    return value


PAGE_SIZE = 20
PAGINA_INVALIDA = "Página inválida."


def parse_page(value: str | None) -> int | None:
    """A página do registro (porta 1 do plano `pontos-abertos-20261214`): um inteiro a partir de 1, ou nada."""
    if value is None:
        return None
    if not value.isascii() or not value.isdigit() or int(value) < 1:
        raise UsageInputError(PAGINA_INVALIDA)
    return int(value)


EVENTS_INVALIDO = "Valor inválido para events."


def parse_events(value: str | None) -> bool:
    """`events` de `GET /api/uso` (porta 2 do plano `pontos-abertos-20261214`): sem ele ou `1`, a lista vem; `0`, não."""
    if value is None or value == "1":
        return True
    if value == "0":
        return False
    raise UsageInputError(EVENTS_INVALIDO)


def pagina_registros(events: list, page: int) -> list:
    """As linhas da página `page` da lista já filtrada, na ordem dela; depois da última, nenhuma."""
    inicio = (page - 1) * PAGE_SIZE
    return events[inicio : inicio + PAGE_SIZE]


def registros_totais(events) -> dict:
    """Os totais do mês no formato de `company` de "Uso": os turnos da lista, por rota, com tokens e custo."""
    bucket = _blank()
    for event in events:
        if event.get("event_type") == "turn":
            _add(bucket, event)
    return _public(bucket)


def pessoa_contem(event: dict, pessoa: str | None) -> bool:
    """A busca por pessoa do registro (critério 63): o trecho no nome ou no e-mail, sem diferenciar maiúsculas."""
    trecho = (pessoa or "").strip().casefold()
    return not trecho or trecho in (event.get("name") or "").casefold() or trecho in (event.get("email") or "").casefold()


def swap_rows(swaps: list[dict]) -> list[dict]:
    """As trocas de pessoa como linhas do registro (porta 3): quem entrou e `visto`, sem setor, rota, modelo, tokens ou custo."""
    return [
        {
            "id": f"troca-{swap['id']}",
            "created_at": swap["created_at"],
            "when": _when(swap["created_at"]),
            "name": swap["actor_name"],
            "email": swap["actor_email"],
            "avatar": avatar(swap["actor_email"], swap["actor_avatar_color"], url(swap.get("actor_id"), swap.get("actor_avatar_image"), swap.get("actor_avatar_image_at"))),
            "event_type": "person_swap",
            "event_label": EVENT_LABEL["person_swap"],
            "visto": {
                "nome": swap["target_name"],
                "email": swap["target_email"],
                "avatar": avatar(swap["target_email"], swap["target_avatar_color"], url(swap.get("target_id"), swap.get("target_avatar_image"), swap.get("target_avatar_image_at"))),
            },
            "sector": None,
            "route": None,
            "route_reason": None,
            "model_id": None,
            "tokens_label": None,
            "cost_usd": None,
            "cost_label": None,
        }
        for swap in swaps
    ]


def _casa_troca(event: dict, pessoa: str | None) -> bool:
    """A busca por pessoa casa a troca por quem entrou ou por quem foi visto (critério 35)."""
    visto = event.get("visto")
    return pessoa_contem(event, pessoa) or (visto is not None and pessoa_contem({"name": visto["nome"], "email": visto["email"]}, pessoa))


def present_registros(payload: dict, viewer: dict, event_type: str | None, route: str | None, pessoa: str | None = None, modelo: str | None = None, trocas: list[dict] | None = None, page: int | None = None) -> dict:
    """`trocas` vem só para o administrador (critérios 35 e 36); `None` deixa a lista e a contagem sem troca.

    Com `page`, a resposta ganha `page`, `page_size`, `total` (a lista filtrada) e `totais` (os turnos que
    `summary.turn` conta); `events` continua inteira aqui, e quem chama corta com `pagina_registros`
    depois de tirar dela o que é do mês (porta 1 do plano `pontos-abertos-20261214`).
    """
    kinds = SUMMARY_TYPES if trocas is None else (*SUMMARY_TYPES, "person_swap")
    everything = payload["events"] if trocas is None else sorted(
        [*payload["events"], *trocas],
        key=lambda event: event.get("created_at") or "",
        reverse=True,
    )
    # `empty` é do mês no alcance, antes de qualquer recorte: a busca sem resultado não vira o vazio do mês.
    empty = not any(event.get("event_type") in kinds for event in everything)
    # A busca por pessoa recorta também as contagens (critério 63); tipo, rota e modelo recortam só a lista.
    events = [event for event in everything if _casa_troca(event, pessoa)]
    # Porta 1: a contagem é do alcance no mês, antes dos filtros de tipo e rota, com os quatro tipos sempre.
    summary = {kind: 0 for kind in kinds}
    for event in events:
        if event.get("event_type") in summary:
            summary[event["event_type"]] += 1
    summary = {"total": sum(summary.values()), **summary}
    totais = registros_totais(events) if page is not None else None
    if event_type:
        events = [event for event in events if event.get("event_type") == event_type]
    if route:
        events = [event for event in events if event.get("route") == route]
    if modelo:
        events = [event for event in events if event.get("model_id") == modelo]
    shown = {
        "viewer": _viewer_dict(viewer),
        "month": payload["month"],
        "event_type": event_type,
        "route": route,
        "pessoa": (pessoa or "").strip() or None,
        "modelo": modelo,
        "events": events,
        "summary": summary,
        "empty": empty,
    }
    if page is not None:
        shown.update({"page": page, "page_size": PAGE_SIZE, "total": len(events), "totais": totais})
    return shown


def scope_snapshot(snap: dict, viewer: dict) -> dict:
    role = viewer["role"]
    if role == "admin":
        return snap
    sector_id = viewer.get("sector_id")
    todos = snap["sectors"]
    snap["sectors"] = [sector for sector in todos if sector["id"] == sector_id]
    if role == "gestor":
        # A barra do limite conta a rota forte do mês em todos os setores (critério 3 da R3c): o gasto
        # sai antes do recorte, que deixa só os eventos do setor.
        strong = _strong_spent(snap["events"])
        for user in snap["users"]:
            user["spent_strong_tokens"] = strong.get(user["id"], 0)
        snap["events"] = [event for event in snap["events"] if event.get("sector_id") == sector_id]
        # Quem saiu do setor e tem evento nele no mês continua na lista do gestor (porta 6 da R3c).
        here = {event.get("user_id") for event in snap["events"]}
        snap["users"] = [user for user in snap["users"] if user.get("sector_id") == sector_id or user["id"] in here]
        return snap
    snap["users"] = [user for user in snap["users"] if user["id"] == viewer["id"]]
    snap["events"] = [event for event in snap["events"] if event.get("user_id") == viewer["id"]]
    # A pessoa vê o próprio mês inteiro, também o que fez no setor de antes (revisão da R3c, P1): o setor
    # dela vem primeiro, e os outros entram só onde ela tem evento no mês.
    onde = {event.get("sector_id") for event in snap["events"]}
    snap["sectors"] = snap["sectors"] + [sector for sector in todos if sector["id"] != sector_id and sector["id"] in onde]
    return snap


def present(payload: dict, viewer: dict) -> dict:
    view = _viewer_dict(viewer)
    if viewer["role"] == "colaborador":
        return _colaborador(payload, view)
    payload["viewer"] = view
    if viewer["role"] == "gestor":
        payload.pop("company", None)
        # P4: o custo da máquina é da empresa; o saldo de um setor contra ele engana.
        payload["machine_monthly_usd"] = None
        payload["machine_label"] = None
        payload["machine_notice"] = MACHINE_NOTICE
        payload["estimated_net_usd"] = None
        payload["estimated_net_label"] = None
    return payload


def _colaborador(payload: dict, view: dict) -> dict:
    # A linha do setor de hoje dá o limite; as do setor de antes (`mudou_de_setor`) somam tokens, custo e
    # turnos, para "Uso" bater com Registros e Ranking (revisão da R3c, P1).
    linhas = [
        person
        for sector in payload["sectors"]
        for person in sector["people"]
        if person["email"].casefold() == view["email"].casefold()
    ]
    found = None
    if linhas:
        base = next((row for row in linhas if not row.get("mudou_de_setor")), linhas[0])
        custo = sum((Decimal(row["cost_usd"]) for row in linhas), Decimal("0"))
        found = {
            **base,
            "tokens": sum(row["tokens"] for row in linhas),
            "cost_usd": f"{custo:.6f}",
            "cost_label": format_usd(custo),
            "turns": {route: sum(row["turns"][route] for row in linhas) for route in ROUTES},
        }
    if found is None:
        found = {
            "name": view["name"],
            "email": view["email"],
            "tokens": 0,
            "cost_usd": "0.000000",
            "cost_label": format_usd(Decimal("0")),
            "turns": {route: 0 for route in ROUTES},
            "spent_strong_tokens": 0,
            "monthly_limit_tokens": None,
            "effective_limit_tokens": None,
            "percent": None,
            "warning": None,
        }
    events = []
    for event in payload["events"]:
        if event["email"].casefold() != view["email"].casefold():
            continue
        events.append(event)
    notice = COLAB_NO_LIMIT if found.get("monthly_limit_tokens") is None else None
    return {
        "viewer": view,
        "month": payload["month"],
        "safety": payload["safety"],
        "person": {
            "name": found["name"],
            "email": found["email"],
            "avatar": found.get("avatar") or avatar(view["email"], None),
            "tokens": found["tokens"],
            "cost_usd": found["cost_usd"],
            "cost_label": found["cost_label"],
            "turns": found["turns"],
            "spent_strong_tokens": found.get("spent_strong_tokens", 0),
            "monthly_limit_tokens": found.get("monthly_limit_tokens"),
            "effective_limit_tokens": found.get("effective_limit_tokens"),
            "percent": found.get("percent"),
            "faixa": found.get("faixa"),
            "state": found.get("state"),
            "notice": notice,
            "warning": found.get("warning"),
        },
        "events": events,
    }
