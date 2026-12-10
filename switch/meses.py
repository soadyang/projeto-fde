"""Os meses que "Uso" e "Registros" oferecem e o título do mês na tela (critério 66 do plano `versao-banca`)."""

NOMES = ("janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro")
QUANTOS = 12


def mes_label(chave: str) -> str:
    """"2026-12" vira "Dezembro de 2026"."""
    ano, mes = int(chave[:4]), int(chave[5:7])
    nome = NOMES[mes - 1]
    return f"{nome[0].upper()}{nome[1:]} de {ano}"


def meses_recentes(atual: str, quantos: int = QUANTOS) -> list[dict]:
    """Do mês corrente para trás, `quantos` meses, cada um com o valor da API e o nome por extenso."""
    ano, mes = int(atual[:4]), int(atual[5:7])
    saida = []
    for _ in range(quantos):
        chave = f"{ano:04d}-{mes:02d}"
        saida.append({"valor": chave, "label": mes_label(chave)})
        mes -= 1
        if mes == 0:
            ano, mes = ano - 1, 12
    return saida


def mes_titulo(chave: str, atual: str) -> str:
    """O subtítulo da tela: o mês corrente diz que é o corrente; outro mês diz só o nome."""
    return f"{mes_label(chave)}, mês corrente" if chave == atual else mes_label(chave)
