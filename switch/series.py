"""As séries no tempo (portas 5, 6 e 9 do plano `versao-banca-r3b`, AD-070).

A janela de cada período, a soma por período e por rota e os rótulos saem daqui; o front só
entrega os pontos ao gráfico. O dia de um evento é o dia escrito em `created_at`, como foi
gravado: o mesmo relógio que grava `month_key` (`switch/store.py`, `add_event` e `add_turn`).
"""

from calendar import monthrange
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal

from switch.meses import NOMES, mes_label, meses_recentes
from switch.usage import ROUTE_LABEL, ROUTES, _QUANT, _mil, _money, format_brl, format_usd

PERIODOS = (("dia", "Dia"), ("semana", "Semana"), ("mes", "Mês"), ("ano", "Ano"))
PERIODO_DESCONHECIDO = "Período desconhecido."
SEMANAS = 12


class SeriesInputError(ValueError):
    pass


def parse_periodo(value: str | None) -> str:
    if value is None or not value.strip():
        return "dia"
    if value not in dict(PERIODOS):
        raise SeriesInputError(PERIODO_DESCONHECIDO)
    return value


def _ddmm(day: date) -> str:
    return day.strftime("%d/%m")


def _mes_curto(chave: str) -> str:
    """"2026-11" vira "nov/26"."""
    return f"{NOMES[int(chave[5:7]) - 1][:3]}/{chave[2:4]}"


def janela(periodo: str, month_key: str, hoje: date, anos_com_turno: list[int]) -> dict:
    """Os períodos da janela, do mais antigo ao mais novo, e os meses que o banco precisa ler.

    `dia`: os dias de `month_key`; `semana`: as 12 semanas de segunda a domingo que terminam na
    corrente; `mes`: os 12 meses que terminam no corrente, os de `switch/meses.py`; `ano`: do ano
    mais antigo com turno no alcance até o corrente.
    """
    if periodo == "dia":
        ano, mes = int(month_key[:4]), int(month_key[5:7])
        dias = [date(ano, mes, d) for d in range(1, monthrange(ano, mes)[1] + 1)]
        periodos = [{"chave": d.isoformat(), "rotulo": _ddmm(d)} for d in dias]
        return {
            "periodos": periodos,
            "titulo": f"{mes_label(month_key)}, por dia",
            "meses": (month_key, month_key),
        }
    if periodo == "semana":
        ultima = hoje - timedelta(days=hoje.weekday())
        segundas = [ultima - timedelta(weeks=n) for n in range(SEMANAS - 1, -1, -1)]
        periodos = [
            {"chave": s.isoformat(), "rotulo": f"{_ddmm(s)} a {_ddmm(s + timedelta(days=6))}"}
            for s in segundas
        ]
        fim = segundas[-1] + timedelta(days=6)
        return {
            "periodos": periodos,
            "titulo": f"{SEMANAS} semanas, de {segundas[0].strftime('%d/%m/%Y')} a {fim.strftime('%d/%m/%Y')}",
            "meses": (segundas[0].strftime("%Y-%m"), fim.strftime("%Y-%m")),
        }
    if periodo == "mes":
        atual = hoje.strftime("%Y-%m")
        chaves = [m["valor"] for m in reversed(meses_recentes(atual))]
        periodos = [{"chave": c, "rotulo": _mes_curto(c)} for c in chaves]
        return {
            "periodos": periodos,
            "titulo": f"{len(chaves)} meses, de {mes_label(chaves[0])} a {mes_label(chaves[-1])}",
            "meses": (chaves[0], chaves[-1]),
        }
    primeiro = min([hoje.year, *anos_com_turno])
    anos = list(range(primeiro, hoje.year + 1))
    periodos = [{"chave": str(a), "rotulo": str(a)} for a in anos]
    titulo = str(anos[0]) if len(anos) == 1 else f"De {anos[0]} a {anos[-1]}"
    return {"periodos": periodos, "titulo": titulo, "meses": (f"{anos[0]}-01", f"{anos[-1]}-12")}


def meses_para_ler(periodo: str, month_key: str, hoje: date) -> tuple[str | None, str]:
    """O primeiro e o último `month_key` que a janela precisa; `None` no ano: do primeiro turno gravado."""
    if periodo == "ano":
        return None, hoje.strftime("%Y-%m")
    return janela(periodo, month_key, hoje, [])["meses"]


def chave_do_evento(periodo: str, created_at: str) -> str:
    """O período de um evento, pelo que está escrito em `created_at` (sem converter fuso)."""
    dia = created_at[:10]
    if periodo == "dia":
        return dia
    if periodo == "semana":
        d = date.fromisoformat(dia)
        return (d - timedelta(days=d.weekday())).isoformat()
    if periodo == "mes":
        return dia[:7]
    return dia[:4]


def _turnos(events) -> list[dict]:
    return [e for e in events if e.get("event_type") == "turn" and e.get("route") in ROUTES]


def anos_com_turno(events) -> list[int]:
    return sorted({int((e.get("created_at") or "")[:4]) for e in _turnos(events) if e.get("created_at")})


def _custo(usd: Decimal, rate: Decimal | None) -> tuple[float, str]:
    usd = usd.quantize(_QUANT, rounding=ROUND_HALF_UP)
    if rate is None:
        return float(usd), format_usd(usd)
    brl = (usd * rate).quantize(_QUANT, rounding=ROUND_HALF_UP)
    return float(brl), format_brl(brl)


def _tokens_label(n: int) -> str:
    return f"{_mil(n)} tokens"


def uso_serie(events, periodo: str, month_key: str, hoje: date, rate: Decimal | None) -> dict:
    """A série de "Uso" (porta 5): um ponto por período da janela e por rota, com zero onde não houve turno.

    `events` já vem no alcance de quem pede (`usage.scope_snapshot`) e cobre os meses da janela.
    """
    turnos = _turnos(events)
    jan = janela(periodo, month_key, hoje, anos_com_turno(turnos))
    chaves = {p["chave"] for p in jan["periodos"]}
    soma: dict = {}
    for e in turnos:
        chave = chave_do_evento(periodo, e.get("created_at") or "")
        if chave not in chaves:
            continue
        b = soma.setdefault((chave, e["route"]), {"tokens": 0, "turnos": 0, "usd": Decimal("0")})
        b["tokens"] += int(e.get("total_tokens") or 0)
        b["turnos"] += 1
        b["usd"] += _money(e.get("cost_usd"))
    pontos = []
    total = {rota: {"tokens": 0, "usd": Decimal("0")} for rota in ROUTES}
    for p in jan["periodos"]:
        for rota in ROUTES:
            b = soma.get((p["chave"], rota), {"tokens": 0, "turnos": 0, "usd": Decimal("0")})
            custo, custo_label = _custo(b["usd"], rate)
            total[rota]["tokens"] += b["tokens"]
            total[rota]["usd"] += b["usd"]
            pontos.append(
                {
                    "chave": p["chave"],
                    "rotulo": p["rotulo"],
                    "rota": rota,
                    "rota_nome": ROUTE_LABEL[rota],
                    "tokens": b["tokens"],
                    "tokens_label": _tokens_label(b["tokens"]),
                    "turnos": b["turnos"],
                    "custo": custo,
                    "custo_label": custo_label,
                }
            )
    vazio = not any(p["turnos"] for p in pontos)
    return {
        "periodo": periodo,
        "periodos": [{"valor": v, "label": l} for v, l in PERIODOS],
        "janela": jan["titulo"],
        "vazio": vazio,
        "medida_custo": "usd" if rate is None else "brl",
        "pontos": pontos,
        "resumo_tokens": _resumo(jan["titulo"], vazio, {r: _tokens_label(t["tokens"]) for r, t in total.items()}),
        "resumo_custo": _resumo(jan["titulo"], vazio, {r: _custo(t["usd"], rate)[1] for r, t in total.items()}),
    }


def _resumo(titulo: str, vazio: bool, por_rota: dict) -> str:
    """A frase para leitor de tela: o total da janela por rota (critério 9)."""
    if vazio:
        return f"{titulo}: nenhum uso neste período."
    partes = "; ".join(f"rota {ROUTE_LABEL[r]}, {por_rota[r]}" for r in ROUTES)
    return f"{titulo}. Total da janela: {partes}."
