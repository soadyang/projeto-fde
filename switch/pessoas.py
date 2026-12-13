"""Cadastro de pessoas: a entrada de "Nova pessoa", a lista e o resumo do administrador (porta 3)."""

from switch.avatar import avatar
from switch.imagem import url
from switch.mudanca import _do, _no

ONLY_ADMIN = "Só o administrador cadastra pessoas."
DUPLICATE = "Já existe uma pessoa com este e-mail."
NOT_FOUND = "Esta pessoa não existe."
SELF = "Você não pode desativar a própria conta."
DEACTIVATED = "Esta pessoa está desativada."
PERFIS = ("admin", "gestor", "colaborador")
NAME_MAX = 80
EMAIL_MAX = 254
CARGO_MAX = 60

RECUSA = {
    "nome_vazio": ("Informe o nome.", "nome"),
    "nome_longo": (f"O nome tem até {NAME_MAX} caracteres.", "nome"),
    "email": ("Informe um e-mail válido.", "email"),
    "perfil": ("Escolha um perfil.", "perfil"),
    "sem_setor": ("Escolha o setor.", "setor"),
    "setor_inexistente": ("Este setor não existe.", "setor"),
    "admin_com_setor": ("O administrador não tem setor.", "setor"),
    "cargo_longo": (f"O cargo tem no máximo {CARGO_MAX} caracteres.", "cargo"),
    "cargo_texto": ("Informe o cargo como texto.", "cargo"),
    "corpo": ("Envie os campos da pessoa.", None),
    "email_fixo": ("O e-mail não muda.", "email"),
}


class PessoaInputError(ValueError):
    def __init__(self, motivo: str):
        detail, campo = RECUSA[motivo]
        super().__init__(detail)
        self.campo = campo


def parse_nova(body, setores: set[str]) -> dict:
    """Confere e normaliza o corpo de `POST /api/pessoas`; recusa com a frase e o campo (critério 4)."""
    if not isinstance(body, dict):
        raise PessoaInputError("nome_vazio")
    nome = body.get("nome")
    nome = nome.strip() if isinstance(nome, str) else ""
    if not nome:
        raise PessoaInputError("nome_vazio")
    if len(nome) > NAME_MAX:
        raise PessoaInputError("nome_longo")
    email = body.get("email")
    email = email.strip().lower() if isinstance(email, str) else ""
    if not _email_ok(email):
        raise PessoaInputError("email")
    perfil = body.get("perfil")
    if perfil not in PERFIS:
        raise PessoaInputError("perfil")
    setor = body.get("setor")
    if perfil == "admin":
        if setor is not None and setor != "":
            raise PessoaInputError("admin_com_setor")
        setor = None
    else:
        if setor is None or setor == "":
            raise PessoaInputError("sem_setor")
        if not isinstance(setor, str) or setor not in setores:
            raise PessoaInputError("setor_inexistente")
    return {"nome": nome, "email": email, "perfil": perfil, "setor": setor, "cargo": parse_cargo(body.get("cargo"))}


def parse_cargo(value) -> str | None:
    """O cargo (critério 9): texto livre e opcional, aparado, até 60 caracteres; vazio ou ausente é sem cargo."""
    if value is None:
        return None
    if not isinstance(value, str):
        raise PessoaInputError("cargo_texto")
    cargo = value.strip()
    if len(cargo) > CARGO_MAX:
        raise PessoaInputError("cargo_longo")
    return cargo or None


def parse_edicao(body) -> dict:
    """O corpo parcial de `PUT /api/pessoas/{email}` (porta 6): só os campos enviados mudam."""
    if not isinstance(body, dict):
        raise PessoaInputError("corpo")
    if "email" in body:
        raise PessoaInputError("email_fixo")
    changes = {}
    if "nome" in body:
        nome = body["nome"].strip() if isinstance(body["nome"], str) else ""
        if not nome:
            raise PessoaInputError("nome_vazio")
        if len(nome) > NAME_MAX:
            raise PessoaInputError("nome_longo")
        changes["nome"] = nome
    if "cargo" in body:
        changes["cargo"] = parse_cargo(body["cargo"])
    return changes


SEM_MUDANCA = "Escolha o setor ou o perfil."


def parse_mudanca(body) -> dict:
    """`perfil` e `setor` do corpo de `PUT /api/pessoas/{email}` (R3c, porta 8); `mudanca.decidir` os confere."""
    if not isinstance(body, dict):
        return {}
    return {key: body[key] for key in ("perfil", "setor") if key in body}


def _email_ok(email: str) -> bool:
    if not email or len(email) > EMAIL_MAX or any(ch.isspace() for ch in email):
        return False
    local, at, domain = email.rpartition("@")
    if not at or not local or "@" in local:
        return False
    return "." in domain and not domain.startswith(".") and not domain.endswith(".")


def present_pessoa(row: dict, viewer_email: str) -> dict:
    """Uma linha de `users` no formato `<pessoa>` da porta 3."""
    return {
        "email": row["email"],
        "nome": row["name"],
        "perfil": row["role"],
        "setor": row.get("sector_name"),
        "setor_slug": row.get("sector_slug"),
        # A preposição com o nome, pela regra da prévia ("de Operações", "do Jurídico"): o front só a põe na frase.
        "setor_do": _do(row["sector_name"]) if row.get("sector_name") else None,
        "setor_no": _no(row["sector_name"]) if row.get("sector_name") else None,
        "limite": row.get("monthly_limit_tokens"),
        "desativada": row.get("deactivated_at") is not None,
        "desativada_em": row.get("deactivated_at"),
        "voce": row["email"].casefold() == viewer_email.casefold(),
        "cargo": row.get("job_title"),
        "primeiro_acesso_pendente": bool(row.get("pending")),
        "avatar": avatar(row["email"], row.get("avatar_color"), url(row.get("id"), row.get("avatar_image"), row.get("avatar_image_at"))),
    }


def build(rows: list[dict], sectors: list[dict], viewer_email: str) -> dict:
    """`GET /api/pessoas`: quem pode entrar primeiro, depois as desativadas; cada grupo por nome e e-mail."""
    pessoas = [present_pessoa(row, viewer_email) for row in rows]
    pessoas.sort(key=lambda p: (p["desativada"], p["nome"].casefold(), p["email"]))
    podem = [p for p in pessoas if not p["desativada"]]
    com_gestor = {p["setor_slug"] for p in podem if p["perfil"] == "gestor"}
    return {
        "pessoas": pessoas,
        "setores": [
            {"slug": s["slug"], "nome": s["name"]}
            for s in sorted(sectors, key=lambda s: (s["name"].casefold(), s["slug"]))
        ],
        "resumo": {
            "podem_entrar": len(podem),
            "desativadas": len(pessoas) - len(podem),
            "sem_limite": sum(1 for p in podem if p["perfil"] != "admin" and p["limite"] is None),
        },
        # R3c, critério 25: o setor sem gestor ativo, para o aviso de "Usuários".
        "setores_sem_gestor": [
            {"slug": s["slug"], "nome": s["name"]}
            for s in sorted(sectors, key=lambda s: (s["name"].casefold(), s["slug"]))
            if s["slug"] not in com_gestor
        ],
    }
