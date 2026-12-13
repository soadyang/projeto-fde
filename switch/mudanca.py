"""A mudança de setor e de perfil de uma pessoa (R3c, portas 2, 3, 4 e 8): se pode, e o que acontece.

A prévia (`GET /api/pessoas/{email}/mudanca`) e a gravação (`PUT /api/pessoas/{email}`) chamam a mesma
`decidir`, com o estado lido do banco; a tela só mostra as frases que saem daqui.
"""

from dataclasses import dataclass, field

from switch.usage import _mil

DESATIVADA = "Pessoa desativada não muda de setor nem de perfil."
ULTIMO_ADMIN = "É o último administrador ativo."
SEM_SETOR = "Escolha o setor."
SETOR_INEXISTENTE = "Este setor não existe."
PERFIS = ("admin", "gestor", "colaborador")
PERFIL_INEXISTENTE = "Escolha um perfil."


def ja_tem_gestor(setor: str, gestor: str) -> str:
    """A recusa da porta 4, igual ao criar, promover e mover."""
    return f"O setor {setor} já tem gestor: {gestor}."


class MudancaRecusada(Exception):
    def __init__(self, detail: str, campo: str):
        super().__init__(detail)
        self.recusa = {"detail": detail, "campo": campo}


@dataclass
class Decisao:
    permitida: bool
    recusa: dict | None = None
    consequencias: list[str] = field(default_factory=list)
    perfil: str | None = None
    sector_id: int | None = None
    # Houve mudança de setor ou de perfil: só então o retorno traz `limite_devolvido`.
    mudou: bool = False
    # A porta 3: limite a nulo e o bônus do mês apagado.
    zera_limite: bool = False
    devolve: int = 0
    # O bônus dos meses seguintes que volta com a mudança de setor, o mesmo número da prévia.
    devolve_futuro: int = 0

    def previa(self) -> dict:
        return {"permitida": self.permitida, "recusa": self.recusa, "consequencias": list(self.consequencias)}


def _sem_artigo(nome: str) -> bool:
    # "Operações" lê-se sem artigo ("reserva de Operações"); os outros setores levam "o".
    return nome.endswith("ões")


def _do(nome: str) -> str:
    return f"de {nome}" if _sem_artigo(nome) else f"do {nome}"


def _no(nome: str) -> str:
    return f"em {nome}" if _sem_artigo(nome) else f"no {nome}"


def _ao(nome: str) -> str:
    return f"a {nome}" if _sem_artigo(nome) else f"ao {nome}"


def _o(nome: str) -> str:
    return nome if _sem_artigo(nome) else f"O {nome}"


def _recusa(detail: str, campo: str) -> Decisao:
    return Decisao(permitida=False, recusa={"detail": detail, "campo": campo})


def decidir(
    pessoa: dict,
    pedido: dict,
    *,
    setores: dict[str, dict],
    gestor_de: dict[int, dict],
    bonus_mes: int,
    admins_ativos: int,
    bonus_futuro: int = 0,
) -> Decisao:
    """Decide a mudança pedida para `pessoa`.

    `pessoa`: a linha de `users` com `id`, `name`, `role`, `sector_id`, `sector_name`,
    `monthly_limit_tokens` e `deactivated_at`. `pedido`: `perfil` e `setor` (o slug), os dois opcionais.
    `setores`: slug para `{id, name}`. `gestor_de`: id do setor para o gestor ativo dele (`{id, name}`).
    `bonus_mes`: o bônus da pessoa no mês corrente. `admins_ativos`: quantos administradores ativos há.
    `bonus_futuro`: a soma do bônus dela nos meses seguintes, que a mudança de setor também apaga (AD-079).
    """
    atual = pessoa["role"]
    perfil = pedido.get("perfil", atual)
    if perfil not in PERFIS:
        return _recusa(PERFIL_INEXISTENTE, "perfil")
    por_id = {s["id"]: s for s in setores.values()}
    if perfil == "admin":
        # Porta 8: `perfil: "admin"` ignora `setor`.
        sector_id = None
    else:
        slug = pedido.get("setor")
        if slug is None or slug == "":
            if pessoa["sector_id"] is None:
                return _recusa(SEM_SETOR, "setor")
            sector_id = pessoa["sector_id"]
        elif not isinstance(slug, str) or slug not in setores:
            return _recusa(SETOR_INEXISTENTE, "setor")
        else:
            sector_id = setores[slug]["id"]

    muda_setor = sector_id != pessoa["sector_id"]
    muda_perfil = perfil != atual
    if not muda_setor and not muda_perfil:
        return Decisao(permitida=True, perfil=atual, sector_id=pessoa["sector_id"])
    if pessoa.get("deactivated_at") is not None:
        return _recusa(DESATIVADA, "perfil" if muda_perfil else "setor")
    if atual == "admin" and muda_perfil and admins_ativos <= 1:
        return _recusa(ULTIMO_ADMIN, "perfil")
    if perfil == "gestor":
        gestor = gestor_de.get(sector_id)
        if gestor is not None and gestor["id"] != pessoa["id"]:
            return _recusa(ja_tem_gestor(por_id[sector_id]["name"], gestor["name"]), "perfil")

    limite = pessoa.get("monthly_limit_tokens")
    devolve = 0
    if muda_setor and limite is not None:
        devolve = int(limite) + int(bonus_mes)
    decisao = Decisao(
        permitida=True,
        perfil=perfil,
        sector_id=sector_id,
        mudou=True,
        zera_limite=muda_setor,
        devolve=devolve,
        devolve_futuro=int(bonus_futuro) if muda_setor and pessoa.get("sector_name") is not None else 0,
    )
    # O destino fica sem gestor quando não tem um ativo ou quando é a própria pessoa que deixa de ser (revisão, P4).
    gestor_destino = gestor_de.get(sector_id) if sector_id is not None else None
    sem_gestor = gestor_destino is None or (gestor_destino["id"] == pessoa["id"] and perfil != "gestor")
    decisao.consequencias = _frases(
        pessoa, perfil, sector_id, por_id, limite, int(bonus_mes), muda_setor, muda_perfil, sem_gestor, int(bonus_futuro)
    )
    return decisao


PERFIL_NOME = {"admin": "administrador", "gestor": "gestor", "colaborador": "colaborador"}


def _frases(
    pessoa, perfil, sector_id, por_id, limite, bonus, muda_setor, muda_perfil, sem_gestor=False, bonus_futuro=0
) -> list[str]:
    """Uma frase por consequência (critérios 9 e 31): reserva, limite, turnos, telas, gestor e conversas."""
    nome = pessoa["name"]
    atual = pessoa["role"]
    origem = pessoa.get("sector_name")
    destino = por_id[sector_id]["name"] if sector_id is not None else None
    frases: list[str] = []

    if muda_perfil:
        if perfil == "admin":
            frases.append(f"{nome} passa a abrir Indicadores e Usuários e perde o chat, Equipe e Limites.")
        elif atual == "admin":
            frases.append(f"{nome} perde Indicadores e Usuários e passa a usar o chat como {PERFIL_NOME[perfil]}.")
        elif perfil == "gestor":
            frases.append(f"{nome} ganha Equipe e Limites {_no(destino)}.")
        else:
            frases.append(f"{nome} perde Equipe e Limites e continua com o chat.")

    if origem is not None and muda_setor:
        if limite is None:
            # Com bônus futuro, "nada volta" contradiria a frase do bônus logo abaixo (O1 da `pendencias-pre-tag`).
            volta = "o limite não volta" if bonus_futuro > 0 else "nada volta"
            frases.append(f"{nome} não tinha limite definido {_no(origem)}: {volta} para a reserva.")
        elif bonus > 0:
            frases.append(
                f"O limite de {_mil(limite)} tokens e o bônus de {_mil(bonus)} tokens deste mês "
                f"voltam para a reserva {_do(origem)}."
            )
        else:
            frases.append(f"O limite de {_mil(limite)} tokens volta para a reserva {_do(origem)}.")
        if bonus_futuro > 0:
            frases.append(
                f"O bônus de {_mil(bonus_futuro)} tokens de meses seguintes também volta para a reserva {_do(origem)}."
            )
    if destino is not None and muda_setor:
        frases.append(f"{nome} chega {_ao(destino)} sem limite definido, até o gestor de lá definir um.")
    if origem is not None and (muda_setor or perfil == "admin"):
        frases.append(f"Os turnos deste mês ficam no uso e no custo {_do(origem)}.")

    if atual == "gestor" and origem is not None and (muda_setor or muda_perfil):
        frases.append(f"{_o(origem)} fica sem gestor até outro ser nomeado.")

    if origem is not None:
        if atual == "gestor":
            frases.append(f"As conversas que {nome} criou como gestor continuam só de {nome}, para leitura.")
        elif atual == "colaborador" and perfil == "gestor" and not muda_setor:
            # Ela passa a ser a gestora do setor: a conversa dela não é lida por ela como gestora (porta 1).
            frases.append(f"As conversas que {nome} criou como colaborador ficam só para leitura, e ninguém mais as lê.")
        elif atual == "colaborador" and perfil == "admin":
            frases.append(f"As conversas que {nome} criou {_no(origem)} continuam com o gestor {_do(origem)}.")
        elif atual == "colaborador":
            frases.append(
                f"As conversas que {nome} criou {_no(origem)} continuam com o gestor {_do(origem)} "
                f"e ficam só para leitura para {nome}."
            )
    if perfil == "colaborador" and destino is not None:
        quem = "o próximo gestor" if sem_gestor else "o gestor"
        frases.append(f"As conversas novas vão para {quem} {_do(destino)}.")
    elif perfil == "gestor" and destino is not None:
        frases.append(f"As conversas que {nome} criar como gestor ficam só com {nome}.")
    return frases
