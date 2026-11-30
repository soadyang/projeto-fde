import argparse
import json
import os
import sys
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from switch.breakeven import breakeven, render_breakeven
from switch.gateway import GatewayError, LiteLLMGateway
from switch.pricing import cost_usd
from switch.router import CHEAP_MODEL, STRONG_MODEL, decide
from switch.usage import format_usd


class MedicaoError(Exception):
    def __init__(self, message: str, code: int):
        super().__init__(message)
        self.code = code


def main(argv=None, gateway=None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.employees <= 0:
            raise MedicaoError("Informe um número de colaboradores maior que zero.", 2)
        items = load_items(args.dataset)
        if gateway is None:
            gateway = LiteLLMGateway(
                os.environ.get("LITELLM_BASE_URL", "http://litellm:4000"),
                os.environ.get("LITELLM_API_KEY", ""),
            )
        report = measure(
            items,
            gateway,
            employees=args.employees,
            license_min=args.license_min,
            license_max=args.license_max,
            machine_monthly_usd=args.machine_monthly_usd,
        )
    except MedicaoError as exc:
        print(exc, file=sys.stderr)
        return exc.code
    run_id = datetime.now().astimezone().strftime("%Y%m%dT%H%M%S%f")
    report["run_id"] = run_id
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{run_id}.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / f"{run_id}.md").write_text(render_report(report), encoding="utf-8")
    return 0


def load_items(path: str) -> list[dict]:
    file = Path(path)
    if not file.is_file():
        raise MedicaoError(f"Não encontrei o conjunto: {file}", 2)
    try:
        data = json.loads(file.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        raise MedicaoError("O conjunto está malformado.", 2) from None
    if not isinstance(data, dict) or not isinstance(data.get("conversations"), list):
        raise MedicaoError("O conjunto está malformado.", 2)
    items = []
    seen = set()
    for conversation in data["conversations"]:
        turns = conversation.get("turns") if isinstance(conversation, dict) else None
        if not isinstance(turns, list) or not turns:
            raise MedicaoError("O conjunto está malformado.", 2)
        history: list[str] = []
        for turn in turns:
            question = turn.get("question") if isinstance(turn, dict) else None
            qid = turn.get("id") if isinstance(turn, dict) else None
            attachment = turn.get("attachment") if isinstance(turn, dict) else None
            if not isinstance(qid, str) or not qid.strip():
                raise MedicaoError("O conjunto está malformado.", 2)
            if not isinstance(question, str) or not question.strip():
                raise MedicaoError("O conjunto está malformado.", 2)
            if attachment is not None and not isinstance(attachment, str):
                raise MedicaoError("O conjunto está malformado.", 2)
            if qid in seen:
                raise MedicaoError("O conjunto está malformado.", 2)
            seen.add(qid)
            text = attachment.strip() if isinstance(attachment, str) and attachment.strip() else None
            items.append(
                {
                    "id": qid,
                    "question": question.strip(),
                    "attachment": text,
                    "history": list(history),
                }
            )
            history.append(question.strip())
            if text:
                history.append(text)
    if not items:
        raise MedicaoError("O conjunto está malformado.", 2)
    return items


def measure(items, gateway, *, employees, license_min, license_max, machine_monthly_usd) -> dict:
    classified = []
    for item in items:
        decision = decide(item["question"], item["attachment"], item["history"])
        classified.append((item, decision))
    passagem_a = _run(classified, gateway, "A", force_strong=True)
    passagem_b = _run(classified, gateway, "B", force_strong=False)
    quality = []
    numero = []
    for (item, decision), left, right in zip(classified, passagem_a, passagem_b):
        if decision.route == "simples":
            quality.append(
                {
                    "id": item["id"],
                    "question": item["question"],
                    "reference": left["text"],
                    "local": right["text"],
                }
            )
        elif decision.route == "numero":
            numero.append({"id": item["id"], "question": item["question"]})
    tokens_a = sum(call["total_tokens"] for call in passagem_a)
    tokens_b = sum(call["total_tokens"] for call in passagem_b)
    cost_a = sum((Decimal(call["cost_usd"]) for call in passagem_a), Decimal("0"))
    cost_b = sum((Decimal(call["cost_usd"]) for call in passagem_b), Decimal("0"))
    strong_cost = (cost_a / Decimal(tokens_a)) if tokens_a else Decimal("0")
    mix_cost = (cost_b / Decimal(tokens_b)) if tokens_b else Decimal("0")
    simple_cost = Decimal("0")
    simple_tokens = 0
    for call in passagem_b:
        if call["route"] != "simples":
            continue
        simple_tokens += call["total_tokens"]
        simple_cost += cost_usd(CHEAP_MODEL, call["prompt_tokens"], call["completion_tokens"])
    simple_cost_per_token = (simple_cost / Decimal(simple_tokens)) if simple_tokens else Decimal("0")
    avg_turn = (Decimal(tokens_b) / Decimal(len(items))) if items else Decimal("0")
    point = breakeven(
        strong_cost_per_token=strong_cost,
        simple_cost_per_token=simple_cost_per_token,
        mix_cost_per_token=mix_cost,
        avg_turn_tokens=avg_turn,
        employees=employees,
        license_min=license_min,
        license_max=license_max,
        machine_monthly_usd=machine_monthly_usd,
    )
    return {
        "passes": {
            "A": {"cost_usd": f"{cost_a:.6f}", "tokens": tokens_a, "calls": passagem_a},
            "B": {
                "cost_usd": f"{cost_b:.6f}",
                "tokens": tokens_b,
                "by_route": _by_route(passagem_b),
                "calls": passagem_b,
            },
        },
        "quality": quality,
        "numero": numero,
        "breakeven": point,
    }


def render_report(report: dict) -> str:
    passagem_a = report["passes"]["A"]
    passagem_b = report["passes"]["B"]
    lines = [
        "# Medição",
        "",
        f"Passagem A, tudo no modelo forte: {format_usd(Decimal(passagem_a['cost_usd']))}.",
        f"Passagem B, pelo switch: {format_usd(Decimal(passagem_b['cost_usd']))}.",
        "",
        "## Turnos por rota na passagem B",
        "",
    ]
    for route, bucket in passagem_b["by_route"].items():
        lines.append(
            f"{route}: {bucket['turns']} turnos, {bucket['tokens']} tokens, {format_usd(Decimal(bucket['cost_usd']))}."
        )
    numero_ids = ", ".join(item["id"] for item in report["numero"])
    numero_line = (
        f"A rota de número fica fora da qualidade. Perguntas: {numero_ids}."
        if numero_ids
        else "Nenhuma pergunta caiu na rota de número."
    )
    lines.extend(
        [
            "",
            "## Rota de número",
            "",
            numero_line,
            "",
            "## Qualidade da rota simples",
            "",
            "A referência de cada par é a resposta da passagem A.",
            "",
        ]
    )
    for pair in report["quality"]:
        lines.extend(
            [
                f"### {pair['id']}",
                pair["question"],
                f"Referência forte: {pair['reference']}",
                f"Resposta na rota simples: {pair['local']}",
                "",
            ]
        )
    lines.extend(["## Ponto de empate", "", render_breakeven(report["breakeven"]), ""])
    return "\n".join(lines)


def _run(classified, gateway, label, *, force_strong: bool) -> list[dict]:
    calls = []
    for item, decision in classified:
        model_id = STRONG_MODEL if force_strong else decision.model_id
        try:
            text, prompt, completion = gateway.complete(model_id, _messages(item))
        except GatewayError:
            raise MedicaoError(f"Falhou na passagem {label}, pergunta {item['id']}.", 1) from None
        prompt = int(prompt)
        completion = int(completion)
        cost = cost_usd(model_id, prompt, completion)
        calls.append(
            {
                "id": item["id"],
                "route": decision.route,
                "model_id": model_id,
                "prompt_tokens": prompt,
                "completion_tokens": completion,
                "total_tokens": prompt + completion,
                "cost_usd": f"{cost:.6f}",
                "text": text,
            }
        )
    return calls


def _messages(item: dict) -> list[dict]:
    messages = [{"role": "user", "content": past} for past in item["history"]]
    content = item["question"] if not item["attachment"] else item["question"] + "\n\n" + item["attachment"]
    messages.append({"role": "user", "content": content})
    return messages


def _by_route(calls: list[dict]) -> dict:
    labels = {"numero": "número", "simples": "simples", "forte": "forte"}
    buckets = {
        labels[route]: {"turns": 0, "tokens": 0, "cost": Decimal("0")}
        for route in ("numero", "simples", "forte")
    }
    for call in calls:
        bucket = buckets[labels[call["route"]]]
        bucket["turns"] += 1
        bucket["tokens"] += call["total_tokens"]
        bucket["cost"] += Decimal(call["cost_usd"])
    return {
        name: {"turns": bucket["turns"], "tokens": bucket["tokens"], "cost_usd": f"{bucket['cost']:.6f}"}
        for name, bucket in buckets.items()
    }


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Mede o conjunto nas duas passagens e calcula o ponto de empate.")
    parser.add_argument("--dataset", default="data/conjunto_medicao.json")
    parser.add_argument("--out-dir", default="medicoes")
    parser.add_argument("--machine-monthly-usd", default=None)
    parser.add_argument("--license-min", default="20")
    parser.add_argument("--license-max", default="30")
    parser.add_argument("--employees", type=int, default=200)
    return parser


if __name__ == "__main__":
    sys.exit(main())
