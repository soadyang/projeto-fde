"""A leitura das conversas da equipe pelo gestor (porta 1 do plano `leitura-gestor`)."""

from switch.conversa import present_conversation

ONLY_MANAGER = "Só o gestor lê as conversas da equipe."
ADMIN_NO_READ = "O administrador não lê conversas."
NOT_TEAM = "Esta conversa não é da sua equipe."
NOTICE = "O gestor do seu setor pode ler estas conversas."


def notice(role: str) -> str | None:
    """O aviso do chat (porta 2): o colaborador é lido pelo gestor do setor; o gestor, por ninguém."""
    return NOTICE if role == "colaborador" else None


def present_team(people: list[dict], conversations: list[dict]) -> dict:
    """Cada colaborador com as conversas dele, na ordem que chegam, e se está desativado; o desativado sem
    conversa fica fora (P4 do `cadastro-pessoas`); `vazio` se ninguém tem conversa."""
    by_person = {person["id"]: [] for person in people}
    for row in conversations:
        if row["user_id"] in by_person:
            by_person[row["user_id"]].append(present_conversation(row))
    pessoas = [
        {
            "email": person["email"],
            "nome": person["name"],
            "desativada": person["deactivated_at"] is not None,
            "conversas": by_person[person["id"]],
        }
        for person in people
        if person["deactivated_at"] is None or by_person[person["id"]]
    ]
    return {"pessoas": pessoas, "vazio": not any(pessoa["conversas"] for pessoa in pessoas)}
