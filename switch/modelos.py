"""Os três modelos, para a tela "Modelos" (porta 1 do plano `tela-de-modelos`).

Função pura, sem banco e sem ler o arquivo do gateway: devolve o mesmo corpo em toda chamada. O papel,
o modelo do gateway e a vigência moram aqui; `tests/test_modelos.py` os confere contra `decide`,
`RATES`, `cost_usd`, as rotas de `switch.jornada` e `litellm/config.yaml`, que não mudam.
"""

from decimal import Decimal

from switch import pricing
from switch.jornada import build as build_jornada
from switch.router import CHEAP_MODEL, LOCAL_MODEL, STRONG_MODEL
from switch.usage import MACHINE_NOTICE, format_usd, rate_info, with_brl

ONLY_ADMIN = "Só o administrador vê os modelos."
UNIDADE = "por 1 milhão de tokens"
SEM_CUSTO = "Sem custo por uso"
NOTA = (
    "Preço de tabela, o mesmo que o switch usa no custo de cada turno. "
    "Fica fixo desde a instalação: o switch não consulta o fornecedor. "
    "Esta tela é só de leitura."
)
# Porta 8 da R3a: os dois controles que a tela mostra desligados, na ordem em que aparecem.
CONTROLES = (
    {"rotulo": "Trocar modelo", "marca": "Em breve"},
    {"rotulo": "Modelo por pessoa", "marca": "Em breve"},
)
RESPONDE = {
    "maquina": "Responde na máquina, e o texto não sai da empresa.",
    "fora": "Responde de fora da empresa.",
}

# Rota, apelido, papel, modelo do gateway (o `model` de `litellm/config.yaml` sem o prefixo do
# provedor) e a data desde quando o preço vale; só o forte tem a data anotada (`switch/pricing.py`).
MODELOS = (
    ("numero", LOCAL_MODEL, "Modelo local", "qwen2.5:7b", None),
    ("simples", CHEAP_MODEL, "Modelo barato", "gemini-3.1-flash-lite", None),
    ("forte", STRONG_MODEL, "Modelo forte", "gemini-4-carbon", "01/12/2026"),
)


def _preco(model_id: str) -> dict | None:
    entrada, saida = pricing.RATES[model_id]
    if entrada == 0 and saida == 0:
        return None
    return {
        "entrada_usd": f"{Decimal(entrada):.6f}",
        "entrada_label": format_usd(entrada),
        "saida_usd": f"{Decimal(saida):.6f}",
        "saida_label": format_usd(saida),
    }


def build(rate: Decimal | None) -> dict:
    rotas = {rota["id"]: rota for rota in build_jornada()["rotas"]}
    modelos = []
    for rota_id, model_id, papel, modelo, vigencia in MODELOS:
        rota = rotas[rota_id]
        preco = _preco(model_id)
        modelos.append(
            {
                "id": model_id,
                "papel": papel,
                "modelo": modelo,
                "rota": rota_id,
                "rota_nome": rota["nome"],
                "onde": rota["onde"],
                "responde": RESPONDE[rota["onde"]],
                "gasta_limite": rota["gasta_limite"],
                "limite": rota["limite"],
                "preco": preco,
                "sem_custo": SEM_CUSTO if preco is None else None,
                "vigencia": vigencia,
            }
        )
    corpo = {
        "modelos": modelos,
        "unidade": UNIDADE,
        "nota": NOTA,
        "aviso_maquina": MACHINE_NOTICE,
        "controles": [dict(controle) for controle in CONTROLES],
    }
    shown = with_brl(corpo, rate)
    shown["cotacao"] = rate_info(rate)
    return shown
