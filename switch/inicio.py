"""A tela inicial: em que tela cada perfil abre e o que "Início" mostra (plano `tela-inicial`)."""

from switch.usage import ROUTES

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
            if person["email"].casefold() == email.casefold():
                found = dict(person["turns"])
    turnos = {route: int(found.get(route, 0)) for route in ROUTES}
    turnos["total"] = sum(turnos.values())
    return turnos


def build(*, viewer: dict, conta: dict, payload: dict) -> dict:
    """Junta a conta (AD-035) e os turnos por rota da pessoa. O setor do gestor entra na S2."""
    turnos = _turnos(payload, viewer["email"])
    return {
        "perfil": viewer["role"],
        "mes": payload["month"],
        "conta": conta,
        "turnos": turnos,
        "vazio": turnos["total"] == 0,
        "setor": None,
    }
