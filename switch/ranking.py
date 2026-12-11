"""O ranking por rota e motivo (porta 8 do plano `versao-banca-r3b`, critérios 38 a 41).

Conta só os turnos do mês que já chegam no alcance de quem pede (`usage.scope_snapshot`). O motivo é a
frase gravada em `route_reason`; o texto da conversa não é lido aqui.
"""

from switch.avatar import avatar
from switch.imagem import url
from switch.usage import ROUTE_LABEL, ROUTES


def build(events, *, colaborador: bool) -> dict:
    """As linhas do ranking: uma por pessoa com turno, por total, depois nome e e-mail.

    `posicao` vai de 1 em diante, sem repetir no empate; o colaborador recebe só a própria linha e
    `posicao` nula, porque não vê os outros para se comparar.
    """
    por_pessoa: dict = {}
    for e in events:
        if e.get("event_type") != "turn" or e.get("route") not in ROUTES:
            continue
        linha = por_pessoa.setdefault(
            e.get("user_id"),
            {"nome": e.get("user_name") or "", "email": e.get("user_email") or "", "cor": e.get("user_avatar_color"), "imagem": url(e.get("user_id"), e.get("user_avatar_image"), e.get("user_avatar_image_at")), "setor": None, "ultimo": "", "rotas": {r: 0 for r in ROUTES}, "motivos": {}},
        )
        linha["rotas"][e["route"]] += 1
        chave = (e.get("route_reason") or "", e["route"])
        linha["motivos"][chave] = linha["motivos"].get(chave, 0) + 1
        quando = e.get("created_at") or ""
        if quando >= linha["ultimo"]:
            # O setor é o do turno mais recente: quem trocou de setor no mês aparece onde está agora.
            linha["ultimo"] = quando
            linha["setor"] = e.get("sector_name")
    linhas = []
    for linha in por_pessoa.values():
        motivos = sorted(linha["motivos"].items(), key=lambda item: (-item[1], ROUTES.index(item[0][1]), item[0][0].casefold()))
        linhas.append(
            {
                "posicao": None,
                "pessoa": {"nome": linha["nome"], "email": linha["email"], "avatar": avatar(linha["email"], linha["cor"], linha["imagem"])},
                "setor": linha["setor"],
                "total": sum(linha["rotas"].values()),
                "rotas": linha["rotas"],
                "motivos": [{"motivo": motivo, "rota": rota, "rota_nome": ROUTE_LABEL[rota], "total": total} for (motivo, rota), total in motivos],
            }
        )
    linhas.sort(key=lambda l: (-l["total"], l["pessoa"]["nome"].casefold(), l["pessoa"]["email"].casefold()))
    if not colaborador:
        for posicao, linha in enumerate(linhas, start=1):
            linha["posicao"] = posicao
    return {"vazio": not linhas, "linhas": linhas}
