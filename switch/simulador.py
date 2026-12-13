"""Simulador de retorno (plano `simulador-retorno`, S1 e S2, critérios 1 a 10 e 23 a 26).

O administrador informa pessoas, preço da licença e perguntas por pessoa por dia, em texto. O
custo por turno é o medido no conjunto de 30/11/2026, o mesmo do indicador "Custo por turno", e
entra na conta sem arredondar. O ponto de empate sai de `switch.breakeven.breakeven`, com a
licença informada e o custo por token de cada cenário gravado no arquivo da medição. A tela não
calcula nem formata número: tudo sai daqui pronto.
"""

import re
from decimal import Decimal, ROUND_HALF_UP

from switch.breakeven import ALL_SIMPLE, ALL_STRONG, breakeven
from switch.indicators import NAO_MEDIDO
from switch.usage import with_brl

ONLY_ADMIN = "Só o administrador vê o simulador."
DIAS_MES = 22
INICIAL = {"pessoas": "200", "licenca_usd": "20.00", "perguntas_dia": "10"}

PESSOAS_MAX = 100_000
LICENCA_MIN = Decimal("0.01")
LICENCA_MAX = Decimal("1000.00")
PERGUNTAS_MAX = 1_000

RECUSA = {
    "pessoas": "Informe de 1 a 100.000 pessoas.",
    "licenca_usd": "Informe o preço da licença em dólar, de 0,01 a 1.000,00.",
    "perguntas_dia": "Informe de 1 a 1.000 perguntas por pessoa por dia.",
}

AVISO_SIMULACAO = "Isto é uma simulação: os valores saem das premissas informadas e nenhum foi medido na empresa."
AVISO_MAQUINA = "O custo da máquina não está incluído."
AVISO_CONJUNTO = (
    "O custo por turno vem de um conjunto de {perguntas} perguntas, com turno médio de {turno} tokens, "
    "que não passou por PDF longo."
)

ROTULO_MISTURA = "mistura do conjunto, escolha do autor"
UNIDADE_UMA = "pergunta por pessoa por dia"
UNIDADE_VARIAS = "perguntas por pessoa por dia"
AVISO_SEM_CUSTO_TOKEN = "O arquivo da medição não traz o custo por token deste cenário."
SITUACAO_TEXTO = {"abaixo": "abaixo da", "acima": "acima da", "no ponto": "igual à"}

# Inteiro sem separador ou com ponto de milhar ("1000", "1.000"); preço com até duas casas,
# vírgula ou ponto ("24,90", "24.90"). Só algarismos ASCII.
_INTEIRO = re.compile(r"[0-9]+|[0-9]{1,3}(?:\.[0-9]{3})+")
_PRECO = re.compile(r"[0-9]+(?:[.,][0-9]{1,2})?")

_Q6 = Decimal("0.000001")
_Q4 = Decimal("0.0001")
_Q2 = Decimal("0.01")


class SimuladorInputError(ValueError):
    def __init__(self, campo: str):
        super().__init__(RECUSA[campo])
        self.campo = campo


# ---------------------------------------------------------------- leitura do que foi digitado
def _inteiro(campo: str, text: str, maximo: int) -> int:
    value = text.strip()
    if not _INTEIRO.fullmatch(value):
        raise SimuladorInputError(campo)
    number = int(value.replace(".", ""))
    if not 1 <= number <= maximo:
        raise SimuladorInputError(campo)
    return number


def _preco(text: str) -> Decimal:
    value = text.strip()
    if not _PRECO.fullmatch(value):
        raise SimuladorInputError("licenca_usd")
    amount = Decimal(value.replace(",", "."))
    if not LICENCA_MIN <= amount <= LICENCA_MAX:
        raise SimuladorInputError("licenca_usd")
    return amount.quantize(_Q2)


def parse_entrada(pessoas: str | None, licenca_usd: str | None, perguntas_dia: str | None) -> dict:
    """Lê os três valores; o que não veio vale o do cenário inicial. Recusa o primeiro inválido."""
    return {
        "pessoas": _inteiro("pessoas", INICIAL["pessoas"] if pessoas is None else pessoas, PESSOAS_MAX),
        "licenca": _preco(INICIAL["licenca_usd"] if licenca_usd is None else licenca_usd),
        "perguntas_dia": _inteiro(
            "perguntas_dia", INICIAL["perguntas_dia"] if perguntas_dia is None else perguntas_dia, PERGUNTAS_MAX
        ),
    }


# ---------------------------------------------------------------- rótulos
def money_label(amount: Decimal, prefix: str = "US$") -> str:
    """Duas casas e ponto de milhar: "US$ 4.000,00", "-US$ 8.416,32"."""
    quantized = amount.quantize(_Q2, rounding=ROUND_HALF_UP)
    sign = "-" if quantized < 0 else ""
    whole, frac = f"{abs(quantized):.2f}".split(".")
    return f"{sign}{prefix} {int(whole):,}".replace(",", ".") + f",{frac}"


def _usd(amount: Decimal) -> str:
    return f"{amount.quantize(_Q6, rounding=ROUND_HALF_UP):.6f}"


def _q4_label(amount: Decimal, prefix: str) -> str:
    return f"{prefix} " + f"{amount.quantize(_Q4, rounding=ROUND_HALF_UP):.4f}".replace(".", ",")


# ---------------------------------------------------------------- a conta
def _premissas(medicao: dict | None) -> dict | None:
    if medicao is None or not medicao["switch_turnos"]:
        return None
    custo_turno = medicao["switch_usd"] / medicao["switch_turnos"]
    return {
        "dias_mes": DIAS_MES,
        "custo_turno": custo_turno,
        "custo_turno_usd": _usd(custo_turno),
        "custo_turno_label": _q4_label(custo_turno, "US$"),
        "turno_medio_tokens": int(medicao["turno_medio"].quantize(Decimal("1"), rounding=ROUND_HALF_UP)),
        "origem": _origem(medicao),
        "perguntas_conjunto": medicao["switch_turnos"],
    }


def _origem(medicao: dict) -> str:
    """De onde vem o custo por turno; a data sai do `run_id` do arquivo e fica de fora se ilegível."""
    origem = f"conjunto de {medicao['switch_turnos']} perguntas pelo switch"
    data = medicao.get("data_medicao")
    return origem if data is None else f"{origem}, medição de {data}"


def _resultado(entrada: dict, custo_turno: Decimal) -> dict:
    turnos = entrada["perguntas_dia"] * DIAS_MES
    uso_pessoa = turnos * custo_turno
    uso_total = entrada["pessoas"] * uso_pessoa
    licencas = entrada["pessoas"] * entrada["licenca"]
    diferenca = licencas - uso_total
    percentual = int((uso_total * 100 / licencas).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    out: dict = {"turnos_pessoa_mes": turnos}
    for key, amount in (
        ("uso_pessoa", uso_pessoa),
        ("uso_total", uso_total),
        ("licencas_total", licencas),
        ("diferenca", diferenca),
    ):
        out[f"{key}_usd"] = _usd(amount)
        out[f"{key}_label"] = money_label(amount)
    out["percentual"] = percentual
    out["percentual_label"] = f"{_milhar(percentual)}%"
    out["cenario"] = _cenario(entrada, custo_turno)
    out["situacao"] = _situacao(uso_pessoa, entrada["licenca"])
    out["frase"] = _frase(money_label(uso_pessoa), out["situacao"], money_label(entrada["licenca"]))
    return out


def _frase(uso: str, situacao: str, licenca: str) -> str:
    return f"Neste cenário o pago por uso custa {uso} por pessoa no mês, {SITUACAO_TEXTO[situacao]} licença de {licenca}."


def _situacao(uso_pessoa: Decimal, licenca: Decimal) -> str:
    """Compara nos centavos, os mesmos que a frase mostra (critério 24)."""
    uso = uso_pessoa.quantize(_Q2, rounding=ROUND_HALF_UP)
    if uso < licenca:
        return "abaixo"
    if uso > licenca:
        return "acima"
    return "no ponto"


def _empate(licenca: Decimal, medicao: dict) -> dict:
    """O ponto de empate na licença informada (critérios 23, 25 e 26).

    Depende só da licença e do arquivo: pessoas e perguntas por dia não entram. Cenário sem custo
    por token, ou com ele zero, vem com `aviso` no lugar dos números.
    """
    custo_token = medicao.get("custo_token") or {}
    result = breakeven(
        strong_cost_per_token=custo_token.get("forte") or 0,
        simple_cost_per_token=custo_token.get("simples") or 0,
        mix_cost_per_token=custo_token.get("mix") or 0,
        avg_turn_tokens=medicao["turno_medio"],
        license_min=licenca,
        license_max=licenca,
        machine_monthly_usd=None,
    )
    rotulos = {"forte": ALL_STRONG, "simples": ALL_SIMPLE, "mix": ROTULO_MISTURA}
    cenarios = {}
    for scenario in result["scenarios"]:
        point = scenario["points"][0]
        item = {"id": scenario["id"], "rotulo": rotulos[scenario["id"]]}
        if "tokens" in point:
            perguntas = (Decimal(point["turns"]) / DIAS_MES).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
            item.update(
                {
                    "tokens_mes": point["tokens"],
                    "tokens_mes_label": _milhar(point["tokens"]),
                    "turnos_mes": point["turns"],
                    "turnos_mes_label": _milhar(point["turns"]),
                    "perguntas_dia": int(perguntas),
                    "perguntas_dia_label": _milhar(int(perguntas)),
                    "perguntas_dia_unidade": UNIDADE_UMA if perguntas == 1 else UNIDADE_VARIAS,
                    "aviso": None,
                }
            )
        else:
            item.update(
                {
                    "tokens_mes": None,
                    "tokens_mes_label": None,
                    "turnos_mes": None,
                    "turnos_mes_label": None,
                    "perguntas_dia": None,
                    "perguntas_dia_label": None,
                    "perguntas_dia_unidade": None,
                    "aviso": AVISO_SEM_CUSTO_TOKEN,
                }
            )
        cenarios[scenario["id"]] = item
    return {
        "ponto": cenarios["mix"],
        "faixa": [cenarios["forte"], cenarios["simples"]],
    }


def _milhar(number: int) -> str:
    return f"{number:,}".replace(",", ".")


def _cenario(entrada: dict, custo_turno: Decimal) -> str:
    """A linha do cenário calculado (critério 13): "200 pessoas, licença de US$ 20,00, ..."."""
    return _cenario_texto(entrada, money_label(entrada["licenca"]), _q4_label(custo_turno, "US$"))


def _cenario_texto(entrada: dict, licenca: str, turno: str) -> str:
    pessoas = entrada["pessoas"]
    perguntas = entrada["perguntas_dia"]
    return (
        f"{_milhar(pessoas)} {'pessoa' if pessoas == 1 else 'pessoas'}, "
        f"licença de {licenca}, "
        f"{_milhar(perguntas)} {'pergunta' if perguntas == 1 else 'perguntas'} por dia, "
        f"{DIAS_MES} dias no mês, {turno} por turno"
    )


def simular(entrada: dict, medicao: dict | None, rate: Decimal | None) -> dict:
    """A resposta de `GET /api/simulador` para valores já lidos por `parse_entrada`."""
    shown_entrada = {
        "pessoas": entrada["pessoas"],
        "licenca_usd": f"{entrada['licenca']:.2f}",
        "licenca_label": money_label(entrada["licenca"]),
        "perguntas_dia": entrada["perguntas_dia"],
    }
    premissas = _premissas(medicao)
    avisos = [AVISO_SIMULACAO, AVISO_MAQUINA]
    if premissas is None:
        payload = {
            "entrada": shown_entrada,
            "premissas": None,
            "resultado": None,
            "empate": None,
            "avisos": avisos,
            "nao_medido": NAO_MEDIDO,
        }
        return _brl(payload, rate)
    custo_turno = premissas.pop("custo_turno")
    perguntas = premissas.pop("perguntas_conjunto")
    avisos.append(AVISO_CONJUNTO.format(perguntas=perguntas, turno=premissas["turno_medio_tokens"]))
    payload = {
        "entrada": shown_entrada,
        "premissas": premissas,
        "resultado": _resultado(entrada, custo_turno),
        "empate": _empate(entrada["licenca"], medicao),
        "avisos": avisos,
        "nao_medido": None,
    }
    return _brl(payload, rate)


def _brl(payload: dict, rate: Decimal | None) -> dict:
    """O real ao lado do dólar (AD-033), com o rótulo no mesmo número de casas do dólar."""
    shown = with_brl(payload, rate)
    if rate is None:
        return shown
    for block in ("entrada", "resultado"):
        part = shown.get(block)
        for key in list(part or {}):
            if key.endswith("_brl"):
                part[f"{key}_label"] = money_label(Decimal(part[key]), "R$")
    premissas = shown.get("premissas")
    if premissas is not None:
        premissas["custo_turno_brl_label"] = _q4_label(Decimal(premissas["custo_turno_brl"]), "R$")
    # Os três textos com o real na frente e o dólar ao lado (AD-058). O nome termina em `_real`, não em
    # `_brl`, porque o laço acima passa toda chave `_brl` por `Decimal`.
    entrada = shown["entrada"]
    entrada["licenca_real"] = f"{entrada['licenca_brl_label']} ({entrada['licenca_label']})"
    resultado = shown.get("resultado")
    if resultado is not None:
        # Com a cotação, a Tag e a frase em real comparam os centavos de real que o rótulo mostra; a
        # `frase` em dólar continua com a decisão em dólar (plano `pendencias-pre-tag`, porta 2).
        resultado["situacao"] = _situacao(
            Decimal(resultado["uso_pessoa_brl"]),
            Decimal(entrada["licenca_brl"]).quantize(_Q2, rounding=ROUND_HALF_UP),
        )
        uso = f"{resultado['uso_pessoa_brl_label']} ({resultado['uso_pessoa_label']})"
        resultado["frase_real"] = _frase(uso, resultado["situacao"], entrada["licenca_real"])
        turno = f"{premissas['custo_turno_brl_label']} ({premissas['custo_turno_label']})"
        resultado["cenario_real"] = _cenario_texto(entrada, entrada["licenca_real"], turno)
    return shown
