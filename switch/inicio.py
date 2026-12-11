"""A tela inicial: em que tela cada perfil abre e o que "Início" mostra (plano `tela-inicial`)."""

from switch.usage import ROUTES, _mil

HOME = {"admin": "indicadores", "gestor": "inicio", "colaborador": "inicio"}
ADMIN_HOME = "O administrador abre no painel de indicadores."


def home(role: str) -> str:
    """A tela de abertura sai do perfil da pessoa, não de quem pergunta (critério 1)."""
    return HOME[role]


def _turnos(payload: dict, email: str) -> dict:
    """Os turnos da pessoa no mês, lidos da mesma linha que "Uso" mostra (critério 7)."""
    found = {route: 0 for route in ROUTES}
    for sector in payload["sectors"]:
        for person in sector["people"]:
            # Quem mudou de setor no mês tem uma linha em cada setor: os turnos somam (revisão da R3c, P1).
            if person["email"].casefold() == email.casefold():
                found = {route: found[route] + int(person["turns"].get(route, 0)) for route in ROUTES}
    turnos = {route: int(found.get(route, 0)) for route in ROUTES}
    turnos["total"] = sum(turnos.values())
    return turnos


NO_LIMIT_TEXT = "sem limite definido"


def _pessoa(row: dict, viewer_email: str) -> dict:
    """A linha de uma pessoa do setor, com o limite com o bônus e o gasto na rota forte (critério 19)."""
    limite = row["effective_limit_tokens"]
    gasto = row["spent_strong_tokens"]
    percentual = row["percent"]
    return {
        "nome": row["name"],
        "email": row["email"],
        "voce": row["email"].casefold() == viewer_email.casefold(),
        "gasto": gasto,
        "limite": limite,
        "percentual": percentual,
        "faixa": row["faixa"],
        "texto": NO_LIMIT_TEXT if limite is None else f"{_mil(gasto)} / {_mil(limite)} tokens ({percentual}%)",
    }


def _by_percent(pessoa: dict) -> tuple:
    return (-pessoa["percentual"], pessoa["nome"].casefold())


def _setor(sector: dict, viewer_email: str) -> dict:
    """A reserva e os grupos do setor do gestor, lidos da linha que "Uso" mostra (critérios 17 a 20).

    Cada pessoa cai num grupo só: sem limite, bloqueada a partir de 100%, acima de 80% de 80 a 99,
    e as demais contadas em `em_dia`. O percentual é o de `report`, pela rota forte contra o
    limite com o bônus; nada é recalculado aqui.
    """
    acima_80, bloqueados, sem_limite = [], [], []
    em_dia = 0
    for row in sector["people"]:
        # A desativada fica fora dos grupos e da contagem, com turno ou sem (critério 26); quem mudou
        # de setor também: está na lista só pelo turno gravado aqui, sem limite neste setor (R3c, porta 6).
        if row.get("desativada") or row.get("mudou_de_setor"):
            continue
        pessoa = _pessoa(row, viewer_email)
        if pessoa["limite"] is None:
            sem_limite.append(pessoa)
        elif pessoa["percentual"] >= 100:
            bloqueados.append(pessoa)
        elif pessoa["percentual"] >= 80:
            acima_80.append(pessoa)
        else:
            em_dia += 1
    acima_80.sort(key=_by_percent)
    bloqueados.sort(key=_by_percent)
    sem_limite.sort(key=lambda p: p["nome"].casefold())
    return {
        "nome": sector["name"],
        "slug": sector["slug"],
        "teto": sector["effective_cap_tokens"],
        "distribuido": sector["distributed_tokens"],
        "reserva": sector["reserve_tokens"],
        "aviso_teto": sector["cap_notice"],
        "acima_80": acima_80,
        "bloqueados": bloqueados,
        "sem_limite": sem_limite,
        "em_dia": em_dia,
    }


def build(*, viewer: dict, conta: dict, payload: dict) -> dict:
    """Junta a conta (AD-035), os turnos por rota da pessoa e, para o gestor, o setor (AD-049)."""
    turnos = _turnos(payload, viewer["email"])
    setor = None
    if viewer["role"] == "gestor" and payload["sectors"]:
        setor = _setor(payload["sectors"][0], viewer["email"])
    return {
        "perfil": viewer["role"],
        "mes": payload["month"],
        "conta": conta,
        "turnos": turnos,
        "vazio": turnos["total"] == 0,
        "setor": setor,
    }
