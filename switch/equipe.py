"""A leitura das conversas da equipe pelo gestor (porta 1 do plano `leitura-gestor`)."""

from switch.avatar import avatar
from switch.imagem import url
from switch.conversa import present_conversation
from switch.usage import _mil

ONLY_MANAGER = "Só o gestor lê as conversas da equipe."
ADMIN_NO_READ = "O administrador não lê conversas."
NOT_TEAM = "Esta conversa não é da sua equipe."
NOTICE = "O gestor do setor pode ler as conversas que você escreve como colaborador."


def notice(role: str) -> str | None:
    """O aviso do chat (porta 2): o colaborador é lido pelo gestor do setor; o gestor, por ninguém."""
    return NOTICE if role == "colaborador" else None


def conversas_label(total: int) -> str:
    """O número de conversas da pessoa na lista da equipe (critério 58 do plano `versao-banca`)."""
    if total == 0:
        return "nenhuma conversa"
    return "1 conversa" if total == 1 else f"{_mil(total)} conversas"


def contem(pessoa: dict, busca: str | None) -> bool:
    """A busca da equipe (critério 59): o trecho no nome ou no e-mail, sem diferenciar maiúsculas; vazia, passa todos."""
    trecho = (busca or "").strip().casefold()
    return not trecho or trecho in pessoa["nome"].casefold() or trecho in pessoa["email"].casefold()


def situacao(person: dict, sector_id: int | None) -> str | None:
    """Por que alguém com conversa legível já não é colaborador do setor (R3c, critério 17); `None` se é."""
    if person.get("deactivated_at") is not None:
        return "desativada"
    if person.get("role") == "admin":
        return "agora é administrador"
    if person.get("role") == "gestor":
        return "agora é gestor"
    if person.get("sector_id") != sector_id:
        return "mudou de setor"
    return None


def present_team(people: list[dict], conversations: list[dict], busca: str | None = None, sector_id: int | None = None) -> dict:
    """Cada pessoa com as conversas que o gestor lê, na ordem que chegam, e se está desativada; o desativado sem
    conversa fica fora (P4 do `cadastro-pessoas`); `vazio` se ninguém tem conversa. `busca` recorta a lista
    de pessoas e não muda `vazio`, que é da equipe inteira. `situacao` diz por que quem está na lista só
    pelas conversas já não é colaborador do setor (R3c)."""
    by_person = {person["id"]: [] for person in people}
    for row in conversations:
        if row["user_id"] in by_person:
            by_person[row["user_id"]].append(present_conversation(row))
    pessoas = [
        {
            "email": person["email"],
            "nome": person["name"],
            "cargo": person.get("job_title"),
            "avatar": avatar(person["email"], person.get("avatar_color"), url(person.get("id"), person.get("avatar_image"), person.get("avatar_image_at"))),
            "desativada": person["deactivated_at"] is not None,
            "situacao": situacao(person, sector_id),
            "conversas": by_person[person["id"]],
            "conversas_label": conversas_label(len(by_person[person["id"]])),
        }
        for person in people
        if person["deactivated_at"] is None or by_person[person["id"]]
    ]
    return {"pessoas": [pessoa for pessoa in pessoas if contem(pessoa, busca)], "vazio": not any(pessoa["conversas"] for pessoa in pessoas)}
