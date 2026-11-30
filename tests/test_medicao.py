import json
import os
import sqlite3
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

from switch.breakeven import breakeven, render_breakeven
from switch.gateway import GatewayError
from switch.medicao import load_items, main, measure, render_report
from switch.pricing import cost_usd
from switch.router import CNPJ_RE, CPF_RE, decide
from switch.store import Store

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "data" / "conjunto_medicao.json"


class Spy:
    def __init__(self):
        self.calls = []
        self.n = 0

    def complete(self, model_id, messages):
        self.n += 1
        self.calls.append(model_id)
        return f"resposta-{self.n}-{model_id}", 100, 50


class Boom:
    def __init__(self, fail_at):
        self.fail_at = fail_at
        self.n = 0

    def complete(self, model_id, messages):
        self.n += 1
        if self.n == self.fail_at:
            raise GatewayError("falhou")
        return "ok", 10, 10


def _decisions(items):
    return [decide(item["question"], item["attachment"], item["history"]) for item in items]


def _count(path):
    con = sqlite3.connect(path)
    total = con.execute("SELECT COUNT(*) FROM usage_events").fetchone()[0]
    con.close()
    return total


def test_dataset_covers_twenty_questions_three_routes_and_a_contract():
    raw = json.loads(DATASET.read_text(encoding="utf-8"))
    multi = [item for item in raw["conversations"] if len(item["turns"]) >= 2]
    assert len(multi) >= 3
    items = load_items(DATASET)
    assert len(items) == 20
    assert len({item["id"] for item in items}) == 20
    routes = set()
    contract = False
    for item, decision in zip(items, _decisions(items)):
        routes.add(decision.route)
        blob = "\n".join([item["question"], item["attachment"] or "", *item["history"]])
        numbered = bool(CPF_RE.search(blob) or CNPJ_RE.search(blob))
        folded = f"{item['question']} {item['attachment'] or ''}".casefold()
        if "contrato" in folded and not numbered and decision.route == "forte":
            contract = True
    assert routes == {"numero", "simples", "forte"}
    assert contract
    rewrite = next(item for item in items if "reescreva o documento" in item["question"].casefold())
    assert decide(rewrite["question"], rewrite["attachment"], rewrite["history"]).route == "forte"
    assert not any(CPF_RE.search(turn or "") for turn in rewrite["history"])


def test_two_passes_price_the_switch_and_pair_only_the_simple_route(tmp_path):
    items = load_items(DATASET)
    decisions = _decisions(items)
    spy = Spy()
    out = tmp_path / "out"
    assert main(["--dataset", str(DATASET), "--out-dir", str(out)], gateway=spy) == 0
    assert spy.calls[:20] == ["strong-gemini"] * 20
    assert spy.calls[20:] == [decision.model_id for decision in decisions]
    written = list(out.glob("*.json"))
    assert len(written) == 1
    body = json.loads(written[0].read_text(encoding="utf-8"))
    text = written[0].with_suffix(".md").read_text(encoding="utf-8")
    simple = [item["id"] for item, decision in zip(items, decisions) if decision.route == "simples"]
    numero = [item["id"] for item, decision in zip(items, decisions) if decision.route == "numero"]
    assert [pair["id"] for pair in body["quality"]] == simple
    assert set(numero).isdisjoint(pair["id"] for pair in body["quality"])
    assert {call["model_id"] for call in body["passes"]["A"]["calls"]} == {"strong-gemini"}
    for call in body["passes"]["B"]["calls"]:
        if call["route"] == "numero":
            assert call["model_id"] == "local-qwen"
            assert call["cost_usd"] == "0.000000"
        elif call["route"] == "simples":
            priced = cost_usd("cheap-gemini", call["prompt_tokens"], call["completion_tokens"])
            assert call["model_id"] == "cheap-gemini"
            assert call["cost_usd"] == f"{priced:.6f}"
        else:
            assert call["model_id"] == "strong-gemini"
    each = cost_usd("strong-gemini", 100, 50)
    cheap = cost_usd("cheap-gemini", 100, 50)
    fortes = sum(1 for decision in decisions if decision.route == "forte")
    assert Decimal(body["passes"]["A"]["cost_usd"]) == each * 20
    assert Decimal(body["passes"]["B"]["cost_usd"]) == each * fortes + cheap * len(simple)
    by_route = body["passes"]["B"]["by_route"]
    assert Decimal(by_route["número"]["cost_usd"]) == 0
    assert Decimal(by_route["simples"]["cost_usd"]) == cheap * len(simple)
    assert sum(bucket["turns"] for bucket in by_route.values()) == 20
    assert sum(bucket["tokens"] for bucket in by_route.values()) == body["passes"]["B"]["tokens"]
    measured = Decimal(body["passes"]["A"]["cost_usd"]) / Decimal(body["passes"]["A"]["tokens"])
    assert Decimal(body["breakeven"]["scenarios"][0]["cost_per_token"]) == measured
    pair = body["quality"][0]
    assert pair["reference"] != pair["local"]
    quality = text.split("## Qualidade da rota simples")[1].split("## Ponto de empate")[0]
    assert pair["reference"] in quality
    assert pair["local"] in quality
    assert pair["id"] in quality
    assert "123.456.789-00" not in quality
    assert "12.345.678/0001-99" not in quality
    assert "Passagem A, tudo no modelo forte" in text
    assert "Passagem B, pelo switch" in text
    assert "100% na rota forte" in text
    assert "escolha do autor" in text
    assert "preço de tabela" in text
    assert "custo da máquina não incluído" in text


def test_measurement_does_not_write_usage_events(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    db_path = Path("data") / "switch.db"
    store = Store(db_path)
    store.init()
    ana = store.user_by_email("ana@empresa.ficticia")
    sector = store.sector_by_slug("financeiro")
    store.add_event(
        user_id=ana["id"],
        sector_id=sector["id"],
        event_type="turn",
        route="simples",
        route_reason="pedido curto e direto",
        model_id="local-qwen",
        prompt_tokens=1,
        completion_tokens=1,
    )
    before = _count(db_path)
    assert main(["--dataset", str(DATASET), "--out-dir", str(tmp_path / "ok")], gateway=Spy()) == 0
    assert _count(db_path) == before
    assert main(["--dataset", str(DATASET), "--out-dir", str(tmp_path / "fail")], gateway=Boom(1)) == 1
    assert _count(db_path) == before
    err = capsys.readouterr().err
    assert "q01" in err
    assert "passagem A" in err
    assert list((tmp_path / "fail").glob("*")) == []


def test_breakeven_for_the_table_price_and_a_machine():
    result = breakeven(
        strong_cost_per_token=Decimal("0.000010"),
        simple_cost_per_token=Decimal("0.000001"),
        mix_cost_per_token=Decimal("0.000005"),
        avg_turn_tokens=Decimal("1000"),
        employees=200,
        license_min="20",
        license_max="30",
        machine_monthly_usd="400",
    )
    assert result["license_label"] == "preço de tabela"
    assert result["machine_notice"] is None
    assert result["machine_share_usd"] == "2.00"
    forte, _simple, mix = result["scenarios"]
    assert forte["label"] == "100% na rota forte"
    assert forte["points"][0]["balance_usd"] == "18.00"
    assert forte["points"][0]["tokens"] == 1_800_000
    assert forte["points"][0]["turns"] == 1_800
    assert forte["points"][1]["tokens"] == 2_800_000
    assert forte["points"][1]["turns"] == 2_800
    assert mix["label"] == "escolha do autor"
    assert mix["points"][0]["tokens"] == 3_600_000
    assert mix["points"][1]["tokens"] == 5_600_000
    text = render_breakeven(result)
    assert "100% na rota forte: 1.800.000 a 2.800.000 tokens por pessoa no mês, cerca de 1.800 a 2.800 turnos." in text
    assert "escolha do autor: 3.600.000 a 5.600.000 tokens por pessoa no mês, cerca de 3.600 a 5.600 turnos." in text
    assert "preço de tabela" in text
    assert "US$ 2,00" in text
    assert "US$ 18,00" in text


def test_machine_above_the_license_does_not_divide():
    result = breakeven(
        strong_cost_per_token=Decimal("0.000010"),
        simple_cost_per_token=Decimal("0.000010"),
        mix_cost_per_token=Decimal("0.000010"),
        avg_turn_tokens=1000,
        machine_monthly_usd="5000",
    )
    blocked = result["scenarios"][0]["points"][0]
    assert result["machine_share_usd"] == "25.00"
    assert blocked["notice"] == "máquina sozinha já excede a licença"
    assert "tokens" not in blocked
    assert "balance_usd" not in blocked
    assert result["scenarios"][0]["points"][1]["tokens"] == 500_000
    text = render_breakeven(result)
    assert "máquina sozinha já excede a licença" in text
    assert "-" not in text


def test_omitted_machine_is_named_and_counted_as_zero():
    result = breakeven(
        strong_cost_per_token=Decimal("0.000010"),
        simple_cost_per_token=Decimal("0.000010"),
        mix_cost_per_token=Decimal("0.000010"),
        avg_turn_tokens=1000,
    )
    assert result["machine_notice"] == "custo da máquina não incluído"
    assert result["machine_monthly_usd"] is None
    assert result["machine_share_usd"] == "0.00"
    assert result["scenarios"][0]["points"][0]["balance_usd"] == "20.00"
    assert result["scenarios"][0]["points"][0]["tokens"] == 2_000_000
    text = render_breakeven(result)
    assert "custo da máquina não incluído" in text
    assert "Parcela da máquina" not in text


def test_simple_extreme_sits_between_strong_and_author():
    result = breakeven(
        strong_cost_per_token=Decimal("0.000010"),
        simple_cost_per_token=Decimal("0.000001"),
        mix_cost_per_token=Decimal("0.000005"),
        avg_turn_tokens=1000,
        license_min="20",
        license_max="30",
    )
    assert [item["label"] for item in result["scenarios"]] == [
        "100% na rota forte",
        "100% na rota simples",
        "escolha do autor",
    ]
    text = render_breakeven(result)
    assert (
        "100% na rota simples: 20.000.000 a 30.000.000 tokens por pessoa no mês, "
        "cerca de 20.000 a 30.000 turnos."
    ) in text
    assert "custo da máquina não incluído" in text


def test_pass_b_prices_one_simple_turn_at_the_cheap_rate(tmp_path):
    path = tmp_path / "turns.json"
    path.write_text(
        json.dumps(
            {
                "conversations": [
                    {
                        "id": "c",
                        "turns": [
                            {"id": "s1", "question": "Qual o prazo?"},
                            {"id": "f1", "question": "Revise este contrato"},
                        ],
                    }
                ]
            }
        ),
        encoding="utf-8",
    )

    class Gateway:
        def complete(self, model_id, messages):
            if model_id == "cheap-gemini":
                return "barata", 500, 200
            return "outra", 100, 50

    report = measure(
        load_items(path),
        Gateway(),
        employees=200,
        license_min="20",
        license_max="30",
        machine_monthly_usd=None,
    )
    priced = cost_usd("cheap-gemini", 500, 200)
    bucket = report["passes"]["B"]["by_route"]["simples"]
    assert priced == Decimal("0.000425")
    assert Decimal(bucket["cost_usd"]) == priced
    assert bucket["tokens"] == 700
    simple = next(item for item in report["breakeven"]["scenarios"] if item["label"] == "100% na rota simples")
    assert Decimal(simple["cost_per_token"]) == priced / Decimal(bucket["tokens"])


def test_report_labels_the_simple_answer_and_leaves_number_out(tmp_path):
    path = tmp_path / "pair.json"
    path.write_text(
        json.dumps(
            {
                "conversations": [
                    {
                        "id": "c",
                        "turns": [
                            {"id": "s1", "question": "Qual o prazo?"},
                            {"id": "n1", "question": "Confira o CPF 123.456.789-00"},
                        ],
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    report = measure(
        load_items(path),
        Spy(),
        employees=200,
        license_min="20",
        license_max="30",
        machine_monthly_usd=None,
    )
    text = render_report(report)
    quality = text.split("## Qualidade da rota simples")[1].split("## Ponto de empate")[0]
    pair = report["quality"][0]
    assert pair["id"] == "s1"
    assert f"Resposta na rota simples: {pair['local']}" in quality
    assert "n1" not in quality
    assert "Resposta na máquina" not in text


def test_simple_extreme_says_zero_without_simple_tokens(tmp_path):
    path = tmp_path / "forte.json"
    path.write_text(
        json.dumps(
            {"conversations": [{"id": "c", "turns": [{"id": "f1", "question": "Revise este contrato"}]}]}
        ),
        encoding="utf-8",
    )
    report = measure(
        load_items(path),
        Spy(),
        employees=200,
        license_min="20",
        license_max="30",
        machine_monthly_usd=None,
    )
    assert report["passes"]["B"]["by_route"]["simples"]["tokens"] == 0
    text = render_breakeven(report["breakeven"])
    line = next(item for item in text.splitlines() if item.startswith("100% na rota simples:"))
    assert "o custo medido por token é zero" in line


def _cli(args):
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run(
        [sys.executable, "-m", "switch.medicao", *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        timeout=30,
    )


def test_bad_dataset_and_employees_exit_2(tmp_path):
    missing = _cli(["--dataset", str(tmp_path / "nope.json")])
    assert missing.returncode == 2
    assert "Não encontrei o conjunto" in missing.stderr
    bad = tmp_path / "bad.json"
    bad.write_text("{", encoding="utf-8")
    malformed = _cli(["--dataset", str(bad)])
    assert malformed.returncode == 2
    assert "malformado" in malformed.stderr
    tiny = tmp_path / "tiny.json"
    tiny.write_text(
        json.dumps(
            {"conversations": [{"id": "c", "turns": [{"id": "p1", "question": "Qual o prazo?"}]}]}
        ),
        encoding="utf-8",
    )
    for employees in ("0", "-1"):
        proc = _cli(["--dataset", str(tiny), "--employees", employees])
        assert proc.returncode == 2
        assert "colaboradores" in proc.stderr


def test_gateway_failure_names_the_pass_and_the_question(tmp_path, capsys):
    tiny = tmp_path / "tiny.json"
    tiny.write_text(
        json.dumps(
            {
                "conversations": [
                    {
                        "id": "c",
                        "turns": [
                            {"id": "p1", "question": "Qual o prazo?"},
                            {"id": "p2", "question": "E o boleto?"},
                        ],
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    out = tmp_path / "out"
    assert main(["--dataset", str(tiny), "--out-dir", str(out)], gateway=Boom(3)) == 1
    err = capsys.readouterr().err
    assert "p1" in err
    assert "passagem B" in err
    assert list(out.glob("*")) == []
