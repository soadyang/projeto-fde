"""O relatório de impacto confere com a própria conta (plano `versao-banca`, S1, critérios 1 a 10).

`conferir` lê as premissas escritas em `docs/05-relatorio-de-impacto.md`, o custo por turno do
arquivo da medição de 30/11/2026, refaz a cascata, o ROI e o payback, e devolve cada número escrito
que não bate. Um número digitado à mão, ou uma premissa trocada sem refazer a tabela, aparece ali.
"""

import csv
import math

import pytest
import json
import re
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

from switch.indicators import load_medicao
from switch.pricing import cost_usd

ROOT = Path(__file__).resolve().parents[1]
RELATORIO = ROOT / "docs" / "05-relatorio-de-impacto.md"
MEDICAO = ROOT / "medicoes" / "20261130T081633329158.json"
PESQUISA = ROOT / "docs" / "pesquisa-custo-maquina.md"
AMOSTRA = ROOT / "data" / "amostra-sintetica.csv"
FORTE = "strong-gemini"

# O uso de preparação de 09/12/2026 (`.specs/STATE.md`, item 74): custo e turnos da empresa.
PREPARACAO_USD = Decimal("0.233138")
PREPARACAO_TURNOS = 17

BLOCOS = [
    "Resultado em uma frase",
    "Indicadores",
    "Do anunciado ao realizado",
    "Investimento e custo de operar",
    "ROI e payback em três cenários",
    "O que não está na conta",
    "Riscos e métrica de proteção",
    "Decisão pedida",
]

_MONEY = re.compile(r"R\$ ([\d.]+,\d{2}) \(US\$ ([\d.]+,\d{2})\)")


def _q(value: Decimal, exp: str = "0.01") -> Decimal:
    return value.quantize(Decimal(exp), rounding=ROUND_HALF_UP)


def _num(text: str) -> Decimal:
    return Decimal(text.replace(".", "").replace(",", "."))


def _pct(value: Decimal) -> str:
    return f"{_q(value * 100, '0.1')}".replace(".", ",").replace("-", "−") + "%"


def _secoes(texto: str) -> dict[str, str]:
    partes = re.split(r"^## \d+\. (.+)$", texto, flags=re.M)
    return {partes[i].strip(): partes[i + 1] for i in range(1, len(partes), 2)}


def _linhas(secao: str) -> list[list[str]]:
    rows = []
    for line in secao.splitlines():
        if line.startswith("|") and not line.startswith("| ---"):
            rows.append([cell.strip() for cell in line.strip().strip("|").split("|")])
    return rows


def _linha(secao: str, rotulo: str) -> list[str]:
    for row in _linhas(secao):
        if row[0].startswith(rotulo):
            return row
    raise AssertionError(f"sem a linha '{rotulo}'")


def _usd(cell: str) -> Decimal:
    found = re.search(r"US\$ ([\d.]+,\d+)", cell)
    assert found, cell
    return _num(found.group(1))


def _primeiro_inteiro(cell: str) -> int:
    return int(re.search(r"\d+", cell).group())


def _fracao(cell: str) -> Decimal:
    return Decimal(re.search(r"(\d+)%", cell).group(1)) / 100


def _conta(adotam: int, p: dict, custo_turno: Decimal) -> dict:
    anunciado = adotam * p["licenca"]
    realizado = anunciado * (1 - p["baseline"]) * p["captura"]
    operar = adotam * p["turnos"] * custo_turno + p["sustentacao"]
    meses = p["janela"]
    roi = (meses * realizado - p["implantacao"] - meses * operar) / (p["implantacao"] + meses * operar)
    payback, acumulado = None, Decimal(0)
    if realizado > operar:
        mes = 0
        while acumulado < p["implantacao"]:
            mes += 1
            acumulado += realizado - operar
        payback = mes
    liquido = meses * realizado - p["implantacao"] - meses * operar
    return {"anunciado": anunciado, "realizado": realizado, "operar": operar, "roi": roi, "payback": payback, "liquido": liquido}


def _confere_dinheiro(cell: str, usd: Decimal, cotacao: Decimal, onde: str, erros: list[str]) -> None:
    found = _MONEY.search(cell)
    if not found:
        erros.append(f"{onde}: sem 'R$ ... (US$ ...)' em '{cell}'")
        return
    brl, escrito = _num(found.group(1)), _num(found.group(2))
    if escrito != _q(usd):
        erros.append(f"{onde}: US$ {escrito} escrito, a conta dá {_q(usd)}")
    if brl != _q(usd * cotacao):
        erros.append(f"{onde}: R$ {brl} escrito, a conta dá {_q(usd * cotacao)}")


def _servidores_24x7(gpu: str = "", regioes: tuple[str, ...] = (), reserva: bool | None = None) -> set[Decimal]:
    """O custo 24x7 em US$ de cada servidor da tabela-resumo da pesquisa (as linhas que não são compra),
    filtrado pela GPU, pela região e por ser reserva, quando pedidos."""
    texto = PESQUISA.read_text(encoding="utf-8")
    tabela = texto[texto.index("## Tabela-resumo"):texto.index("## Afirmações")]
    return {
        _num(r[1])
        for r in _linhas(tabela)[1:]
        if "compra" not in r[0]
        and not r[1].startswith(":")
        and gpu in r[0]
        and (not regioes or any(regiao in r[0] for regiao in regioes))
        and (reserva is None or ("reserva" in r[0]) == reserva)
    }


def _economia_por_pessoa(turnos: int) -> Decimal:
    """O que os turnos de número de uma pessoa no mês custariam no modelo forte (AD-038): fração e custo
    por turno da amostra sintética."""
    linhas = list(csv.DictReader(AMOSTRA.open(encoding="utf-8")))
    numero = [r for r in linhas if r["rota"] == "numero"]
    economia = sum(cost_usd(FORTE, int(r["tokens_entrada"]), int(r["tokens_saida"])) for r in numero) / len(numero)
    return turnos * Decimal(len(numero)) / len(linhas) * economia


def _escala(maquina_usd: Decimal, turnos: int) -> int:
    """A partir de quantas pessoas a economia da rota de número paga a máquina: a primeira pessoa inteira
    cuja economia somada cobre o custo, arredondando para cima (837,85 dá 838)."""
    return math.ceil(maquina_usd / _economia_por_pessoa(turnos))


def _premissas(secoes: dict[str, str]) -> dict:
    investimento = secoes["Investimento e custo de operar"]
    premissas = secoes["ROI e payback em três cenários"]
    return {
        "implantacao": _usd(_linha(investimento, "Implantação")[2]),
        "sustentacao": _usd(_linha(investimento, "Sustentação")[2]),
        "pessoas": _primeiro_inteiro(_linha(premissas, "Pessoas na empresa")[1]),
        "licenca": _usd(_linha(premissas, "Licença por pessoa")[1]),
        "turnos": _primeiro_inteiro(_linha(premissas, "Turnos por pessoa")[1]),
        "adocao": [Decimal(a) / 100 for a in re.findall(r"(\d+)%", _linha(premissas, "Adoção")[1])],
        "baseline": _fracao(_linha(premissas, "Baseline")[1]),
        "captura": _fracao(_linha(premissas, "Captura")[1]),
        "janela": _primeiro_inteiro(_linha(premissas, "Janela")[1]),
    }


def _custo_turno(medicao_path: Path = MEDICAO) -> Decimal:
    medicao = load_medicao(medicao_path)
    return _q(medicao["switch_usd"] / medicao["switch_turnos"], "0.0001")


def _minimo(p: dict, custo_turno: Decimal) -> int:
    """A menor adoção, em pessoas, com ROI de 12 meses maior ou igual a zero."""
    return next(n for n in range(1, p["pessoas"] + 1) if _conta(n, p, custo_turno)["roi"] >= 0)


def _servidor(resultado: str) -> re.Match | None:
    return re.search(r"a R\$ [\d.]+,\d{2} \(US\$ ([\d.]+,\d{2})\) por mês, hipótese, o ROI cai para ([−\d,]+%) e o payback vai para o (\d+)º mês", resultado)


def conferir(texto: str, medicao_path: Path = MEDICAO) -> list[str]:
    erros: list[str] = []
    secoes = _secoes(texto)
    if list(secoes) != BLOCOS:
        return [f"blocos fora da ordem: {list(secoes)}"]

    cotacao = _num(re.search(r"R\$ ([\d,]+) por dólar", texto).group(1))
    custo_turno = _custo_turno(medicao_path)

    investimento = secoes["Investimento e custo de operar"]
    premissas = secoes["ROI e payback em três cenários"]
    p = _premissas(secoes)
    for rotulo, secao in [("Implantação", investimento), ("Sustentação", investimento)] + [
        (r[0], premissas) for r in _linhas(premissas) if r[0] != "Premissa" and "%" not in r[0] and not r[0].startswith("Cenário")
    ]:
        if "hipótese" not in " ".join(_linha(secao, rotulo)):
            erros.append(f"premissa sem a palavra 'hipótese': {rotulo}")
    if _usd(_linha(investimento, "Tokens")[2]) != custo_turno:
        erros.append(f"custo por turno escrito difere do medido, US$ {custo_turno}")

    contas = {}
    for adocao in p["adocao"]:
        adotam = int(p["pessoas"] * adocao)
        conta = contas[adocao] = _conta(adotam, p, custo_turno)
        rotulo = f"{int(adocao * 100)}%"
        row = next((r for r in _linhas(premissas) if r[0].endswith(rotulo)), None)
        if row is None:
            erros.append(f"sem o cenário de {rotulo}")
            continue
        if _primeiro_inteiro(row[1]) != adotam:
            erros.append(f"{rotulo}: pessoas {row[1]}, a conta dá {adotam}")
        _confere_dinheiro(row[2], conta["anunciado"], cotacao, f"{rotulo} anunciado", erros)
        _confere_dinheiro(row[3], conta["realizado"], cotacao, f"{rotulo} realizado", erros)
        _confere_dinheiro(row[4], conta["operar"], cotacao, f"{rotulo} operar", erros)
        if row[5] != _pct(conta["roi"]):
            erros.append(f"{rotulo}: ROI {row[5]}, a conta dá {_pct(conta['roi'])}")
        if _primeiro_inteiro(row[6]) != conta["payback"]:
            erros.append(f"{rotulo}: payback {row[6]}, a conta dá o {conta['payback']}º mês")
        if ("fora da janela" in row[6]) != (conta["payback"] > p["janela"]):
            erros.append(f"{rotulo}: 'fora da janela' não confere com o payback")

    base = contas.get(Decimal("0.6"))
    if base is None:
        return erros + ["sem o cenário base de 60%"]
    resultado = secoes["Resultado em uma frase"]
    _confere_dinheiro(resultado, base["liquido"], cotacao, "resultado, líquido", erros)
    if f"ROI de {_pct(base['roi'])}" not in resultado or f"{base['payback']}º mês" not in resultado:
        erros.append("o resultado não traz o ROI e o payback do cenário base")

    cascata = _linhas(secoes["Do anunciado ao realizado"])[1:]
    for row, usd in zip(cascata, [base["anunciado"], base["anunciado"] * (1 - p["baseline"]), base["realizado"]]):
        _confere_dinheiro(row[1], usd, cotacao, f"cascata '{row[0][:20]}'", erros)

    minimo = _minimo(p, custo_turno)
    if f"menos de {minimo} pessoas ({_pct(Decimal(minimo) / p['pessoas'])})" not in premissas:
        erros.append(f"a adoção mínima não confere: {minimo} pessoas")

    riscos = secoes["Riscos e métrica de proteção"]
    empate = json.loads(medicao_path.read_text(encoding="utf-8"))["breakeven"]["scenarios"]
    forte = next(s for s in empate if s["id"] == "forte")
    tokens = next(pt["tokens"] for pt in forte["points"] if Decimal(pt["license_usd"]) == p["licenca"])
    if f"{tokens:,}".replace(",", ".") + " tokens" not in riscos:
        erros.append(f"o ponto de empate não confere: {tokens} tokens")
    turno_preparacao = _q(PREPARACAO_USD / PREPARACAO_TURNOS, "0.0001")
    caro = _conta(int(p["pessoas"] * Decimal("0.6")), p, turno_preparacao)
    if f"US$ {turno_preparacao}".replace(".", ",") not in riscos or f"ROI de {_pct(caro['roi'])} e payback no {caro['payback']}º mês" not in riscos:
        erros.append(f"o risco do turno mais caro não confere: ROI {_pct(caro['roi'])}, {caro['payback']}º mês")

    # O custo da máquina (rodada `custo-maquina`). No resultado, o ROI do cenário de 60% com o servidor de
    # referência somado ao operar; no bloco 6, o teto, a faixa da pesquisa e a escala da rota de número.
    achado = _servidor(resultado)
    if not achado:
        erros.append("o resultado não traz o ROI com o servidor de referência")
        return erros
    servidor = _num(achado.group(1))
    _confere_dinheiro(achado.group(0)[2:], servidor, cotacao, "servidor de referência", erros)
    com_servidor = _conta(int(p["pessoas"] * Decimal("0.6")), dict(p, sustentacao=p["sustentacao"] + servidor), custo_turno)
    if achado.group(2) != _pct(com_servidor["roi"]) or int(achado.group(3)) != com_servidor["payback"]:
        erros.append(f"o ROI com o servidor não confere: {_pct(com_servidor['roi'])}, {com_servidor['payback']}º mês")

    # O que o número com o servidor supõe (rodada `correcao-revisao-20261213`, S3).
    if f"{achado.group(3)}º mês, se uma T4 bastar, o que não foi medido" not in resultado:
        erros.append("o resultado não diz que o ROI com o servidor supõe que uma T4 basta, sem medição")
    p_servidor = dict(p, sustentacao=p["sustentacao"] + servidor)
    minimo_servidor = _minimo(p_servidor, custo_turno)
    if f"Com o servidor do resultado, são {minimo_servidor} pessoas ({_pct(Decimal(minimo_servidor) / p['pessoas'])})" not in premissas:
        erros.append(f"a adoção mínima com o servidor não confere: {minimo_servidor} pessoas")
    caro_servidor = _conta(int(p["pessoas"] * Decimal("0.6")), p_servidor, turno_preparacao)
    if f"Com esse custo e o servidor do resultado, o ROI cai para {_pct(caro_servidor['roi'])} e o payback vai para o {caro_servidor['payback']}º mês" not in riscos:
        erros.append(f"o turno mais caro com o servidor não confere: ROI {_pct(caro_servidor['roi'])}, {caro_servidor['payback']}º mês")

    fora = secoes["O que não está na conta"]
    maquina = next((linha for linha in fora.splitlines() if "máquina da rota de número" in linha), "")
    _confere_dinheiro(maquina[maquina.find("até R$"):], base["liquido"] / p["janela"], cotacao, "teto da máquina", erros)
    faixa = re.search(r"de (R\$ [\d.]+,\d{2} \(US\$ ([\d.]+,\d{2})\)) a (R\$ [\d.]+,\d{2} \(US\$ ([\d.]+,\d{2})\)) por mês", maquina)
    if not faixa:
        erros.append("sem a faixa de mercado do servidor")
    else:
        servidores = _servidores_24x7()
        for cell, usd in ((faixa.group(1), faixa.group(2)), (faixa.group(3), faixa.group(4))):
            _confere_dinheiro(cell, _num(usd), cotacao, "faixa do servidor", erros)
        if (_num(faixa.group(2)), _num(faixa.group(4))) != (min(servidores), max(servidores)):
            erros.append(f"a faixa não é a da pesquisa: US$ {min(servidores)} a {max(servidores)}")
        if servidor not in servidores:
            erros.append("o servidor do resultado não está na tabela da pesquisa")
    if ("No de 30%, o ROI já é negativo" in maquina) != (contas[Decimal("0.3")]["roi"] < 0):
        erros.append("a frase do cenário de 30% não confere com o ROI dele")
    sob_demanda = re.search(r"Com a T4 do resultado sob demanda em São Paulo, a (R\$ [\d.]+,\d{2} \(US\$ ([\d.]+,\d{2})\)) por mês, o ROI já é negativo: ([−\d,]+%), com payback no (\d+)º mês", maquina)
    if not sob_demanda:
        erros.append("sem o ROI com a T4 sob demanda em São Paulo")
    else:
        valor = _num(sob_demanda.group(2))
        _confere_dinheiro(sob_demanda.group(1), valor, cotacao, "T4 sob demanda em São Paulo", erros)
        if valor not in _servidores_24x7("T4", ("São Paulo", "Brazil South"), reserva=False):
            erros.append("a T4 sob demanda em São Paulo não está na tabela da pesquisa")
        conta = _conta(int(p["pessoas"] * Decimal("0.6")), dict(p, sustentacao=p["sustentacao"] + valor), custo_turno)
        if (sob_demanda.group(3), int(sob_demanda.group(4))) != (_pct(conta["roi"]), conta["payback"]) or conta["roi"] >= 0:
            erros.append(f"o ROI com a T4 sob demanda em São Paulo não confere: {_pct(conta['roi'])}, {conta['payback']}º mês")
    # O texto em volta dos números (S5): hipótese, a descrição do servidor, 24x7, o cenário do teto e a data.
    if "hipótese" not in maquina:
        erros.append("o custo da máquina no bloco 6 sem a palavra 'hipótese'")
    descricao = re.search(r"uma (T4|L4|A10G) (reservada por 1 ano|sob demanda) (no Brasil|nos EUA) a R\$", resultado)
    regioes = {"no Brasil": ("Brazil South", "São Paulo"), "nos EUA": ("East US", "Virgínia", "Iowa")}
    if not descricao or servidor not in _servidores_24x7(
        descricao.group(1), regioes[descricao.group(3)], reserva=descricao.group(2) == "reservada por 1 ano"
    ):
        erros.append("a descrição do servidor no resultado não é a da linha da pesquisa com esse valor")
    if "ligado o mês inteiro" not in maquina:
        erros.append("o bloco 6 não diz que a faixa é do servidor ligado o mês inteiro, a coluna 24x7 da pesquisa")
    cenario_teto = re.search(r"No cenário de (\d+)%, a troca ainda se paga em 12 meses com a máquina até", maquina)
    if not cenario_teto or Decimal(cenario_teto.group(1)) / 100 != Decimal("0.6"):
        erros.append("o teto da máquina não nomeia o cenário de 60%, o da conta")
    consulta = re.search(r"Consulta feita em (\d+) de (\w+) de (\d{4})", PESQUISA.read_text(encoding="utf-8"))
    meses = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
    data = f"{int(consulta.group(1)):02d}/{meses.index(consulta.group(2)) + 1:02d}/{consulta.group(3)}"
    if f"pela pesquisa de {data}" not in maquina:
        erros.append(f"a data da pesquisa no bloco 6 não é a da consulta, {data}")
    if "O teto e a escala respondem a perguntas diferentes" not in maquina:
        erros.append("o bloco 6 não separa o teto da escala")
    if "o equivalente em máquina própria não foi levantado" not in maquina:
        erros.append("o bloco 6 não diz que o preço de nuvem é só referência e que a máquina própria não foi levantada")
    pessoas = _escala(servidor, p["turnos"])
    if f"a partir de {pessoas} pessoas" not in maquina:
        erros.append(f"a escala da rota de número não confere: {pessoas} pessoas")
    empresa = re.search(r"Com as (\d+) pessoas, a rota de número economiza (R\$ [\d.]+,\d{2} \(US\$ [\d.]+,\d{2}\)) por mês e custa (R\$ [\d.]+,\d{2} \(US\$ [\d.]+,\d{2}\)) a mais do que economiza", maquina)
    if not empresa or int(empresa.group(1)) != p["pessoas"]:
        erros.append(f"sem o que a rota de número economiza e custa a mais com as {p['pessoas']} pessoas")
    else:
        economia = p["pessoas"] * _economia_por_pessoa(p["turnos"])
        _confere_dinheiro(empresa.group(2), economia, cotacao, "economia da rota de número", erros)
        _confere_dinheiro(empresa.group(3), servidor - economia, cotacao, "o que a rota de número custa a mais", erros)
    return erros


def _texto() -> str:
    return RELATORIO.read_text(encoding="utf-8")


CASE = ROOT / "docs" / "06-case.md"


def test_the_case_says_what_the_server_number_supposes():
    """S3, critério 16: o case repete a adoção mínima com o servidor e a ressalva da T4."""
    secoes = _secoes(_texto())
    p = _premissas(secoes)
    servidor = _num(_servidor(secoes["Resultado em uma frase"]).group(1))
    minimo = _minimo(dict(p, sustentacao=p["sustentacao"] + servidor), _custo_turno())
    case = CASE.read_text(encoding="utf-8")
    adocao = case[case.index("## 6. Meta de adoção"):case.index("## 7. Meta de ROI")]
    roi = case[case.index("## 7. Meta de ROI"):]
    assert f"Com o servidor do resultado, são {minimo} pessoas ({_pct(Decimal(minimo) / p['pessoas'])})" in adocao
    assert "se uma T4 bastar, o que não foi medido" in roi.split("\n\n")[1]


def test_the_report_matches_its_own_arithmetic():
    assert conferir(_texto()) == []


def test_the_report_fits_one_page_in_eight_blocks():
    texto = _texto()
    assert len(texto.splitlines()) <= 70
    assert list(_secoes(texto)) == BLOCOS


def test_the_written_values_are_the_planned_ones():
    """Os números do critério 4, calculados à mão no plano, saem da conta do relatório."""
    linhas = {r[0]: r for r in _linhas(_secoes(_texto())["ROI e payback em três cenários"]) if r[0].startswith(("Conservador", "Base", "Otimista"))}
    assert (linhas["Conservador, 30%"][5], linhas["Conservador, 30%"][6]) == ("−15,6%", "18º mês, fora da janela")
    assert (linhas["Base, 60%"][5], linhas["Base, 60%"][6]) == ("50,5%", "6º mês")
    assert (linhas["Otimista, 80%"][5], linhas["Otimista, 80%"][6]) == ("87,2%", "4º mês")


def test_a_hand_typed_roi_fails():
    assert conferir(_texto().replace("| 50,5% |", "| 51% |"))


def test_a_changed_premise_without_redoing_the_table_fails():
    assert conferir(_texto().replace("| Captura | 80%, hipótese |", "| Captura | 100%, hipótese |"))


def test_a_changed_cost_per_turn_fails():
    assert conferir(_texto().replace("R$ 3.674,81 (US$ 648,16)", "R$ 3.674,81 (US$ 648,00)"))


def test_a_premise_without_the_word_hypothesis_fails():
    assert conferir(_texto().replace("| Baseline | 10%, hipótese |", "| Baseline | 10% |"))


def test_the_report_names_the_quote_source_and_date():
    texto = _texto()
    assert "R$ 5,6696 por dólar" in texto
    assert "09/12/2026" in texto and "Investing.com" in texto


@pytest.mark.parametrize(
    "antes, depois",
    [
        ("o ROI cai para 12,7%", "o ROI cai para 20,0%"),
        ("o payback vai para o 9º mês", "o payback vai para o 8º mês"),
        ("até R$ 3.287,46 (US$ 579,84)", "até R$ 3.401,76 (US$ 600,00)"),
        ("de R$ 1.279,91 (US$ 225,75) a", "de R$ 476,25 (US$ 84,00) a"),
        ("a partir de 838 pessoas", "a partir de 500 pessoas"),
        ("a partir de 838 pessoas", "a partir de 837 pessoas"),
        ("economiza R$ 521,28 (US$ 91,94)", "economiza R$ 521,28 (US$ 91,93)"),
        ("custa R$ 1.662,48 (US$ 293,23) a mais", "custa R$ 1.662,48 (US$ 293,32) a mais"),
        ("se uma T4 bastar, o que não foi medido", "com uma T4"),
        ("são 105 pessoas (52,5%)", "são 73 pessoas (36,5%)"),
        ("ROI já é negativo: −4,0%, com payback no 15º mês", "ROI já é negativo: −4,0%, com payback no 14º mês"),
        ("a R$ 3.700,09 (US$ 652,62) por mês, o ROI já é negativo", "a R$ 4.163,64 (US$ 734,38) por mês, o ROI já é negativo"),
        ("O teto e a escala respondem a perguntas diferentes", "O teto e a escala"),
        ("o equivalente em máquina própria não foi levantado", "a máquina própria custa o mesmo"),
        ("o ROI cai para 4,9% e o payback vai para o 11º mês", "o ROI cai para 37,0% e o payback vai para o 7º mês"),
        # As cinco mutações da revisão de 14/12/2026 que passavam (S5, critérios 24 a 28, 30).
        ("(`docs/pesquisa-custo-maquina.md`), hipótese.", "(`docs/pesquisa-custo-maquina.md`)."),
        ("uma T4 reservada por 1 ano no Brasil a R$", "uma L4 sob demanda nos EUA a R$"),
        ("ligado o mês inteiro", "em horário comercial"),
        ("No cenário de 60%, a troca ainda se paga", "No cenário de 80%, a troca ainda se paga"),
        ("pela pesquisa de 13/12/2026", "pela pesquisa de 12/12/2026"),
        ("No de 30%, o ROI já é negativo", "No de 80%, o ROI já é negativo"),
        ("a R$ 2.183,76 (US$ 385,17) por mês, hipótese", "a R$ 2.183,76 (US$ 385,17) por mês"),
    ],
)
def test_a_machine_number_typed_by_hand_fails(antes, depois):
    """O custo da máquina (rodada `custo-maquina`): ROI com o servidor, teto, faixa, escala e cenário de 30%."""
    texto = _texto()
    assert antes in texto
    assert conferir(texto.replace(antes, depois))


def conferir_case(case: str, relatorio: str) -> list[str]:
    """S5, critério 29: os números da máquina no case são os do relatório."""
    erros = []
    resultado = _secoes(relatorio)["Resultado em uma frase"]
    achado = _servidor(resultado)
    descricao = re.search(r"uma [^,.]+? a R\$ [\d.]+,\d{2} \(US\$ [\d.]+,\d{2}\) por mês", resultado).group(0)
    roi = case[case.index("## 7. Meta de ROI"):]
    if descricao not in roi:
        erros.append(f"o case não traz o servidor do relatório: {descricao}")
    if f"ROI de {achado.group(2)} e payback no {achado.group(3)}º mês" not in roi:
        erros.append(f"o case não traz o ROI com o servidor do relatório: {achado.group(2)}, {achado.group(3)}º mês")
    premissas = _secoes(relatorio)["ROI e payback em três cenários"]
    minimo = re.search(r"Com o servidor do resultado, são \d+ pessoas \([\d,]+%\)", premissas).group(0)
    if minimo not in case[case.index("## 6. Meta de adoção"):case.index("## 7. Meta de ROI")]:
        erros.append(f"o case não traz a adoção mínima com o servidor do relatório: {minimo}")
    return erros


def test_the_case_gives_the_machine_numbers_of_the_report():
    assert conferir_case(CASE.read_text(encoding="utf-8"), _texto()) == []


@pytest.mark.parametrize(
    "antes, depois",
    [
        ("a R$ 2.183,76 (US$ 385,17) por mês, hipótese, o cenário base", "a R$ 2.177,01 (US$ 383,98) por mês, hipótese, o cenário base"),
        ("ROI de 12,7% e payback no 9º mês", "ROI de 12,8% e payback no 9º mês"),
        ("ROI de 12,7% e payback no 9º mês", "ROI de 12,7% e payback no 10º mês"),
        ("são 105 pessoas (52,5%)", "são 104 pessoas (52,0%)"),
    ],
)
def test_a_machine_number_typed_by_hand_in_the_case_fails(antes, depois):
    case = CASE.read_text(encoding="utf-8")
    assert antes in case
    assert conferir_case(case.replace(antes, depois), _texto())


CONTRATO = ROOT / "docs" / "02-contrato-de-sucesso.md"


def _campos_do_contrato(texto: str) -> dict[str, str]:
    combinado = texto.split("## O que combinamos", 1)[1].split("\n## ", 1)[0]
    return {l.split("|")[1].strip(): l.split("|")[2].strip() for l in combinado.splitlines() if l.startswith("| ") and not l.startswith("| Campo") and not l.startswith("| ---")}


def conferir_contrato(contrato: str, relatorio: str) -> list[str]:
    """Plano `revisao-3-8-10`, critério 29: o contrato cita a faixa e o servidor com os números do relatório."""
    erros = []
    campos = _campos_do_contrato(contrato)
    secoes = _secoes(relatorio)
    resultado = secoes["Resultado em uma frase"]
    achado = _servidor(resultado)
    descricao = re.search(r"uma [^,.]+? a R\$ [\d.]+,\d{2} \(US\$ [\d.]+,\d{2}\) por mês", resultado).group(0)
    faixa = re.search(r"de R\$ [\d.]+,\d{2} \(US\$ [\d.]+,\d{2}\) a R\$ [\d.]+,\d{2} \(US\$ [\d.]+,\d{2}\) por mês", secoes["O que não está na conta"]).group(0)
    sem_maquina = re.search(r"ROI de ([\d,]+%), com a implantação paga no (\d+)º mês", resultado)
    for campo in ("Problema", "Linha de base", "Riscos conhecidos"):
        valor = campos[campo]
        if "não tem máquina da empresa" not in valor:
            erros.append(f"{campo}: não diz que a demonstração não tem máquina da empresa")
        if "relatório de impacto" not in valor or "docs/pesquisa-custo-maquina.md" not in valor:
            erros.append(f"{campo}: não aponta o relatório de impacto e a pesquisa")
    riscos = campos["Riscos conhecidos"]
    if faixa not in riscos:
        erros.append(f"Riscos conhecidos: não traz a faixa do relatório: {faixa}")
    if descricao not in riscos:
        erros.append(f"Riscos conhecidos: não traz o servidor do relatório: {descricao}")
    if f"de {sem_maquina.group(1)} para {achado.group(2)}" not in riscos or f"payback vai do {sem_maquina.group(2)}º para o {achado.group(3)}º mês" not in riscos:
        erros.append(f"Riscos conhecidos: não traz o ROI e o payback do relatório: {sem_maquina.group(1)} e {achado.group(2)}, {sem_maquina.group(2)}º e {achado.group(3)}º mês")
    # Nenhum outro valor em dinheiro da máquina, digitado à mão, fora dos do relatório.
    for usd in re.findall(r"\(US\$ ([\d.]+,\d{2})\)", riscos):
        if f"(US$ {usd})" not in relatorio:
            erros.append(f"Riscos conhecidos: US$ {usd} não está no relatório")
    return erros


def test_the_contract_cites_the_machine_numbers_of_the_report():
    assert conferir_contrato(CONTRATO.read_text(encoding="utf-8"), _texto()) == []


@pytest.mark.parametrize(
    "antes, depois",
    [
        ("R$ 2.183,76 (US$ 385,17)", "R$ 2.183,76 (US$ 385,71)"),
        ("de 50,5% para 12,7%", "de 50,5% para 12,8%"),
        ("payback vai do 6º para o 9º mês", "payback vai do 6º para o 10º mês"),
        ("R$ 1.279,91 (US$ 225,75)", "R$ 1.279,91 (US$ 252,75)"),
    ],
)
def test_a_machine_number_typed_by_hand_in_the_contract_fails(antes, depois):
    contrato = CONTRATO.read_text(encoding="utf-8")
    assert antes in contrato
    assert conferir_contrato(contrato.replace(antes, depois), _texto())
