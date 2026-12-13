"""Painel de indicadores (S4 do núcleo, critérios 64 a 76).

Os números de custo do conjunto e de custo por turno vêm da medição de 30/11/2026. O custo por
pessoa e as pessoas ativas saem de `usage.report`, o mesmo relatório que `GET /api/uso` devolve,
para os dois baterem. Os casos de avaliação passam por `decide` como está. A proteção conta o
registro inteiro. Indicador sem valor medido vem com `medido` nulo e nenhum número.
"""

import json
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

from switch.router import LOCAL_MODEL, decide
from switch.usage import format_usd, with_brl

NOTA_METAS = "As metas foram fixadas em 02/12/2026, depois da medição de 30/11/2026."
NAO_MEDIDO = "Ainda não medido."
ATINGIDA = "meta atingida"
NAO_ATINGIDA = "meta não atingida"
ROUTES = ("numero", "simples", "forte")
ROUTE_LABEL = {"numero": "número", "simples": "simples", "forte": "forte"}

# Metas do PRD. As de custo são frações dos números medidos; as outras são contagens fixas.
META_FRACAO_CUSTO = Decimal("0.5")
META_ATIVAS = 6
META_ROTAS_PCT = Decimal("90")

_Q6 = Decimal("0.000001")
_Q4 = Decimal("0.0001")


# ---------------------------------------------------------------- leitura dos arquivos
def load_medicao(path: str | Path) -> dict | None:
    """Os números da medição, ou `None` se o arquivo não pode ser lido."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        forte = data["passes"]["A"]
        switch = data["passes"]["B"]
        breakeven = data["breakeven"]
        return {
            "forte_usd": Decimal(str(forte["cost_usd"])),
            "forte_turnos": len(forte["calls"]),
            "switch_usd": Decimal(str(switch["cost_usd"])),
            "switch_turnos": len(switch["calls"]),
            "turno_medio": Decimal(str(breakeven["avg_turn_tokens"])),
            "licenca_min": Decimal(str(breakeven["license_min"])),
            "licenca_max": Decimal(str(breakeven["license_max"])),
            "licenca_rotulo": str(breakeven["license_label"]),
            "custo_token": _custo_token(breakeven.get("scenarios")),
            "data_medicao": _data_medicao(data.get("run_id")),
        }
    except (OSError, UnicodeError, ValueError, KeyError, TypeError, InvalidOperation):
        return None


def _data_medicao(run_id) -> str | None:
    """A data do `run_id` gravado por `switch.medicao` ("20261130T..." vira "30/11/2026"); `None` se ilegível."""
    try:
        return datetime.strptime(str(run_id)[:8], "%Y%m%d").strftime("%d/%m/%Y")
    except ValueError:
        return None


def _custo_token(scenarios) -> dict:
    """O custo por token dos cenários forte, simples e mistura; `None` no que o arquivo não traz."""
    found = {"forte": None, "simples": None, "mix": None}
    for scenario in scenarios if isinstance(scenarios, list) else []:
        try:
            value = Decimal(str(scenario["cost_per_token"]))
            if scenario["id"] in found and value.is_finite():
                found[scenario["id"]] = value
        except (KeyError, TypeError, InvalidOperation):
            continue
    return found


def load_casos(path: str | Path) -> list[dict] | None:
    """Os casos de `evals/casos.jsonl`, ou `None` se o arquivo não pode ser lido."""
    try:
        casos = []
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            caso = json.loads(line)
            turnos = caso["turnos"]
            if not isinstance(caso["id"], str) or not isinstance(turnos, list) or not turnos:
                raise ValueError(caso)
            for turno in turnos:
                if turno["rota_esperada"] not in ROUTES or not isinstance(turno["pergunta"], str):
                    raise ValueError(turno)
            casos.append(caso)
        return casos or None
    except (OSError, UnicodeError, ValueError, KeyError, TypeError):
        return None


# ---------------------------------------------------------------- casos de avaliação
def run_casos(casos: list[dict]) -> list[dict]:
    """Passa cada turno por `decide`, com os turnos anteriores do caso como conversa anterior."""
    results = []
    for caso in casos:
        earlier: list[str] = []
        turnos = []
        for turno in caso["turnos"]:
            decision = decide(turno["pergunta"], turno.get("anexo"), list(earlier))
            turnos.append(
                {
                    "esperada": turno["rota_esperada"],
                    "obtida": decision.route,
                    "motivo": decision.reason,
                    "bate": decision.route == turno["rota_esperada"],
                }
            )
            earlier.append(turno["pergunta"])
            if turno.get("anexo"):
                earlier.append(turno["anexo"])
        numero = any(t["esperada"] == "numero" for t in turnos)
        results.append(
            {
                "id": caso["id"],
                "bate": all(t["bate"] for t in turnos),
                "falha_conhecida": bool(caso.get("falha_conhecida")),
                "caso_de_numero": numero,
                "numero_ok": numero and all(t["obtida"] == "numero" for t in turnos if t["esperada"] == "numero"),
                "esperada": " / ".join(ROUTE_LABEL[t["esperada"]] for t in turnos),
                "obtida": " / ".join(ROUTE_LABEL[t["obtida"]] for t in turnos),
            }
        )
    return results


# ---------------------------------------------------------------- montagem
def build(
    report: dict,
    medicao: dict | None,
    casos: list[dict] | None,
    number_models: dict[str, int],
    rate: Decimal | None = None,
) -> dict:
    people = _uma_vez(report)
    return {
        "month": report["month"],
        "nota_metas": NOTA_METAS,
        "nao_medido": NAO_MEDIDO,
        "indicadores": [
            _custo_conjunto(medicao, rate),
            _custo_turno(medicao, rate),
            _custo_pessoa(people, report, medicao, rate),
            _ativas(people),
            _rotas(casos),
        ],
        "protecao": _protecao(number_models),
    }


def com_real(panel: dict, rate: Decimal | None) -> dict:
    """O real ao lado de cada dólar do painel; o do custo por turno com quatro casas, como o dólar dele (AD-081)."""
    shown = with_brl(panel, rate)
    for card in shown["indicadores"]:
        if card["id"] == "custo_turno" and card.get("medido_brl") is not None:
            real = Decimal(card["medido_brl"]).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)
            card["medido_brl_label"] = "R$ " + f"{real:.4f}".replace(".", ",")
    return shown


def _uma_vez(report: dict) -> list[dict]:
    """As pessoas do relatório, cada uma uma vez (critério 6 da R3c).

    Quem mudou de setor no mês aparece nos dois setores de "Uso"; aqui as duas linhas viram uma,
    com o custo, os tokens e os turnos somados. A linha do setor atual dá o resto.
    """
    juntas: dict[str, dict] = {}
    for sector in report["sectors"]:
        for person in sector["people"]:
            chave = person["email"].casefold()
            atual = juntas.get(chave)
            if atual is None:
                juntas[chave] = {**person, "turns": dict(person["turns"])}
                continue
            base = atual if not atual.get("mudou_de_setor") else {**person, "turns": dict(person["turns"])}
            outra = person if base is atual else atual
            custo = Decimal(base["cost_usd"]) + Decimal(outra["cost_usd"])
            base["cost_usd"] = f"{custo:.6f}"
            base["cost_label"] = format_usd(custo)
            base["tokens"] = int(base["tokens"]) + int(outra["tokens"])
            base["turns"] = {route: base["turns"].get(route, 0) + outra["turns"].get(route, 0) for route in base["turns"]}
            juntas[chave] = base
    return list(juntas.values())


def _card(id_: str, titulo: str, baseline: str | None, meta: str | None) -> dict:
    return {
        "id": id_,
        "titulo": titulo,
        "baseline": baseline,
        "meta": meta,
        "medido": None,
        "atingida": None,
        "estado": None,
        "detalhe": None,
        "barra": None,
    }


def _judge(card: dict, ok: bool) -> None:
    card["atingida"] = ok
    card["estado"] = ATINGIDA if ok else NAO_ATINGIDA


def _usd4(amount: Decimal) -> str:
    return "US$ " + f"{amount.quantize(_Q4, rounding=ROUND_HALF_UP):.4f}".replace(".", ",")


def _usd(amount: Decimal) -> str:
    return f"{amount.quantize(_Q6, rounding=ROUND_HALF_UP):.6f}"


def _whole_usd(amount: Decimal) -> str:
    return format_usd(amount).removesuffix(",00")


def _brl_like(number: str, rate: Decimal) -> str:
    """O número em dólar ("0,0246", "20") em real, com as mesmas casas: o real sai do valor que se lê."""
    places = len(number.partition(",")[2])
    brl = (Decimal(number.replace(",", ".")) * rate).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
    return f"{brl:.{places}f}".replace(".", ",")


def _em_real(usd: str, rate: Decimal | None) -> str:
    """ "US$ 0,0246" vira "R$ 0,1353 (US$ 0,0246)" com a cotação; sem ela, fica só o dólar (critérios 1 e 2)."""
    if rate is None:
        return usd
    numbers = usd.removeprefix("US$ ").split(" a ")
    return "R$ " + " a ".join(_brl_like(n, rate) for n in numbers) + f" ({usd})"


def _pct(part: int, whole: int) -> Decimal:
    return (Decimal(part) * 100 / Decimal(whole)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


def _pct_label(value: Decimal) -> str:
    text = f"{value:.1f}".replace(".", ",").removesuffix(",0")
    return f"{text}%"


def _barra(part: Decimal, whole: Decimal, rotulo: str) -> dict:
    percent = 0 if whole <= 0 else int((part * 100 / whole).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    return {"percent": percent, "rotulo": rotulo.format(percent=percent)}


def _custo_conjunto(medicao: dict | None, rate: Decimal | None) -> dict:
    if medicao is None:
        return _card("custo_conjunto", "Custo do conjunto pelo switch", None, None)
    baseline = medicao["forte_usd"]
    meta = baseline * META_FRACAO_CUSTO
    medido = medicao["switch_usd"]
    card = _card(
        "custo_conjunto",
        "Custo do conjunto pelo switch",
        f"{_em_real(format_usd(baseline), rate)}, o conjunto todo no modelo forte",
        f"até {_em_real(format_usd(meta), rate)}, a metade do baseline",
    )
    card.update(
        baseline_usd=_usd(baseline),
        meta_usd=_usd(meta),
        medido_usd=_usd(medido),
        medido=format_usd(medido),
        detalhe=f"{medicao['switch_turnos']} perguntas, medição de 30/11/2026",
        barra=_barra(medido, baseline, "{percent}% do custo no modelo forte"),
    )
    _judge(card, medido <= meta)
    return card


def _custo_turno(medicao: dict | None, rate: Decimal | None) -> dict:
    if medicao is None or not medicao["forte_turnos"] or not medicao["switch_turnos"]:
        return _card("custo_turno", "Custo por turno", None, None)
    baseline = medicao["forte_usd"] / medicao["forte_turnos"]
    meta = baseline * META_FRACAO_CUSTO
    medido = medicao["switch_usd"] / medicao["switch_turnos"]
    turno = int(medicao["turno_medio"].quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    card = _card(
        "custo_turno",
        "Custo por turno",
        f"{_em_real(_usd4(baseline), rate)}, a média do conjunto no modelo forte",
        f"até {_em_real(_usd4(meta), rate)}, a metade",
    )
    card.update(
        baseline_usd=_usd(baseline),
        meta_usd=_usd(meta),
        medido_usd=_usd(medido),
        medido=_usd4(medido),
        turno_medio_tokens=turno,
        detalhe=f"turno médio de {turno} tokens",
        barra=_barra(medido, baseline, "{percent}% do custo por turno no modelo forte"),
    )
    _judge(card, medido <= meta)
    return card


def _custo_pessoa(people: list[dict], report: dict, medicao: dict | None, rate: Decimal | None) -> dict:
    if medicao is None:
        card = _card("custo_pessoa", "Custo por pessoa no mês", None, None)
        meta = None
    else:
        meta = medicao["licenca_min"] * META_FRACAO_CUSTO
        card = _card(
            "custo_pessoa",
            "Custo por pessoa no mês",
            f"{_em_real(_whole_usd(medicao['licenca_min']) + ' a ' + _whole_usd(medicao['licenca_max']).removeprefix('US$ '), rate)}, licença a {medicao['licenca_rotulo']}",
            f"até {_em_real(_whole_usd(meta), rate)}",
        )
        card["meta_usd"] = _usd(meta)
    card["pessoas"] = []
    if sum(report["company"]["turns"].values()) == 0:
        return card
    rows = sorted(people, key=lambda p: (-Decimal(p["cost_usd"]), p["name"].casefold()))
    top = rows[0]
    card["pessoas"] = [
        {
            "nome": p["name"],
            "email": p["email"],
            "avatar": p["avatar"],
            "cost_usd": p["cost_usd"],
            "cost_label": p["cost_label"],
            "destaque": p is top,
        }
        for p in rows
    ]
    card.update(
        medido=top["cost_label"],
        medido_usd=top["cost_usd"],
        detalhe=f"{top['name']}, a mais cara das {len(rows)} pessoas com chat",
    )
    if meta is not None:
        _judge(card, Decimal(top["cost_usd"]) <= meta)
        card["barra"] = _barra(Decimal(top["cost_usd"]), meta, "{percent}% da meta")
    return card


def _ativas(people: list[dict]) -> dict:
    total = len(people)
    active = [p for p in people if sum(p["turns"].values()) > 0]
    card = _card("pessoas_ativas", "Pessoas ativas no mês", "0, o chat novo ainda não tinha sido usado", f"{META_ATIVAS} de {total}")
    card.update(
        medido=f"{len(active)} de {total}",
        ativas=len(active),
        total=total,
        detalhe="com ao menos um turno no mês",
        barra=_barra(Decimal(len(active)), Decimal(total), "{percent}% das pessoas com chat"),
    )
    _judge(card, len(active) >= META_ATIVAS)
    return card


def _rotas(casos: list[dict] | None) -> dict:
    card = _card(
        "rotas_certas",
        "Rotas certas nos casos de avaliação",
        "os casos ainda não tinham rodado por inteiro",
        "90% dos casos na rota esperada, e todos os casos com CPF ou CNPJ formatado na rota de número",
    )
    card["casos"] = []
    if not casos:
        return card
    results = run_casos(casos)
    hits = sum(1 for r in results if r["bate"])
    numero = [r for r in results if r["caso_de_numero"]]
    numero_ok = sum(1 for r in numero if r["numero_ok"])
    pct = _pct(hits, len(results))
    card.update(
        medido=f"{hits} de {len(results)} ({_pct_label(pct)})",
        certos=hits,
        total=len(results),
        percentual=f"{pct}",
        numero_certos=numero_ok,
        numero_total=len(numero),
        detalhe=f"{numero_ok} de {len(numero)} casos de número na rota de número",
        casos=results,
        barra=_barra(Decimal(hits), Decimal(len(results)), "{percent}% dos casos"),
    )
    _judge(card, pct >= META_ROTAS_PCT and numero_ok == len(numero))
    return card


def _protecao(number_models: dict[str, int]) -> dict:
    total = sum(number_models.values())
    fora = sum(n for model, n in number_models.items() if model != LOCAL_MODEL)
    card = _card(
        "protecao",
        "Proteção",
        None,
        "nenhum turno com CPF ou CNPJ formatado respondido por modelo de fora",
    )
    card["periodo"] = "todo o registro"
    if total == 0:
        return card
    card.update(
        medido=f"{fora} de {total} respondidos fora",
        fora=fora,
        na_maquina=total - fora,
        total=total,
        detalhe=f"{total - fora} de {total} turnos com CPF ou CNPJ formatado ficaram na máquina",
    )
    _judge(card, fora == 0)
    return card


# ---------------------------------------------------------------- produto com dados de exemplo (R3b)
NOTA_MEDICAO = "O que foi medido está no produto da demonstração."


def build_exemplo(report: dict, number_models: dict[str, int], rate: Decimal | None = None) -> dict:
    """O painel no exemplo (critério 21): custo por pessoa, pessoas ativas e proteção do banco de exemplo.

    Sem baseline e sem meta; os cartões da medição e dos casos de avaliação não vêm.
    """
    people = _uma_vez(report)
    cards = [_custo_pessoa(people, report, None, rate), _ativas(people), _protecao(number_models)]
    for card in cards:
        card.update(baseline=None, meta=None, atingida=None, estado=None)
        card.pop("meta_usd", None)
    return {
        "month": report["month"],
        "nota_metas": None,
        "nao_medido": NAO_MEDIDO,
        "nota_medicao": NOTA_MEDICAO,
        "indicadores": cards[:2],
        "protecao": cards[2],
    }
