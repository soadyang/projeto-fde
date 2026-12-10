"""O banco de exemplo (portas 2 a 4 do plano `versao-banca-r3b`, AD-069).

Gera, de semente fixa, 40 pessoas fictícias em 5 setores e 12 meses de uso até o dia da geração,
com as situações da resposta 13 do autor. Nada daqui toca o banco medido: o gerador só escreve num
arquivo ausente ou vazio, e a subida para antes de abrir um banco que não é do modo em que roda.
"""

import os
import random
import sqlite3
from datetime import date, datetime, timedelta
from pathlib import Path

from switch.pricing import cost_usd
from switch.router import decide
from switch.store import Store

SEMENTE = 2026
MARCA = "dados de exemplo"
NAO_E_EXEMPLO = "Este banco não é de exemplo."
E_EXEMPLO = "Este banco é de exemplo."
SO_LEITURA = "Dados de exemplo: só leitura."
NOTA_MEDICAO = "O que foi medido está no produto da demonstração."
CPF_FICTICIO = "000.000.000-00"
DOMINIO = "empresa.ficticia"

SETORES = (
    ("financeiro", "Financeiro"),
    ("juridico", "Jurídico"),
    ("rh", "RH"),
    ("comercial", "Comercial"),
    ("operacoes", "Operações"),
)
SETOR_SEM_USO = "rh"

# Nomes inventados. Nenhum repete nome nem sobrenome do elenco medido (`switch/store.py`, USERS).
ADMIN = ("Renata Campos", "renata.campos")
GESTORES = {
    "financeiro": ("Otávio Reis", "otavio.reis"),
    "juridico": ("Marta Siqueira", "marta.siqueira"),
    "rh": ("Paulo Teixeira", "paulo.teixeira"),
    "comercial": ("Silvia Moura", "silvia.moura"),
    "operacoes": ("Rafael Antunes", "rafael.antunes"),
}
COLABORADORES = {
    "financeiro": ["Beatriz Rocha", "Caio Fontes", "Denise Albuquerque", "Eduardo Prates", "Fernanda Lobo", "Gustavo Brandão", "Heloísa Vieira", "Joaquim Pires", "Larissa Duarte"],
    "juridico": ["Marcelo Viana", "Natália Coelho", "Orlando Sampaio", "Patrícia Leal", "Quênia Barros", "Rodrigo Farias", "Sabrina Matos", "Tiago Novaes"],
    "rh": ["Úrsula Pacheco", "Valter Guedes", "Wagner Torres", "Yara Peixoto", "Zélia Cardoso"],
    "comercial": ["André Godoy", "Bianca Esteves", "Cristiano Melo", "Daniela Arruda", "Elias Bragança", "Flávia Correia", "Gilberto Moraes"],
    "operacoes": ["Hugo Freitas", "Isabela Cunha", "Júlio Bezerra", "Karina Lopes", "Leonardo Assis"],
}

# Quem carrega cada situação do mês corrente (critério 16), pelo e-mail.
BLOQUEADA = "beatriz.rocha"
ACIMA_80 = "marcelo.viana"
SEM_LIMITE = "andre.godoy"
DESATIVADA = "caio.fontes"
PENDENTE = "leonardo.assis"
MUDOU_DE_SETOR = "hugo.freitas"  # estava no Comercial, agora em Operações
SETOR_ANTERIOR = "comercial"
BONUS_PESSOA = "bianca.esteves"
BONUS_SETOR = "comercial"
ANEXO_RECUSADO = "natalia.coelho"
ENTRADA_RECUSADA = "isabela.cunha"

# Perguntas curtas e fictícias. A rota e o motivo saem de `decide`, como no chat.
PERGUNTAS_NUMERO = (
    f"Confira o cadastro do CPF {CPF_FICTICIO}.",
    f"O CPF {CPF_FICTICIO} está na lista de reembolso?",
    f"Atualize o endereço ligado ao CPF {CPF_FICTICIO}.",
    f"Qual o status do pedido do CPF {CPF_FICTICIO}?",
)
PERGUNTAS_SIMPLES = (
    "Qual o prazo do reembolso?",
    "Resuma a reunião de hoje em uma linha.",
    "Como se escreve memorando?",
    "Traduza bom dia para o inglês.",
    "Qual o horário do plantão?",
    "Liste três sinônimos de rápido.",
)
PERGUNTAS_FORTE = (
    "Analise os riscos de trocar o fornecedor de papelaria no meio do trimestre e proponha um plano de transição em etapas.",
    "Compare duas formas de organizar a escala de atendimento da equipe e explique os prós e contras de cada uma com exemplos.",
    "Escreva um rascunho de comunicado interno sobre a nova política de viagens, com tom claro, um parágrafo sobre reembolso, outro sobre aprovação prévia e uma lista curta de perguntas frequentes no fim do texto.",
    "Revise o argumento do parecer fictício sobre prazo de contrato e aponte onde a conclusão não segue das premissas.",
)
RESPOSTA = "Resposta fictícia do exemplo."


def exemplo_on() -> bool:
    return os.environ.get("SWITCH_EXEMPLO", "").strip() == "1"


class BancoErrado(RuntimeError):
    pass


def _email(local: str) -> str:
    return f"{local}@{DOMINIO}"


def _local(nome: str) -> str:
    trocas = str.maketrans("áàâãéêíóôõúüçÁÉÍÓÚÂÊÔÃÕÇ", "aaaaeeiooouucAEIOUAEOAOC")
    return ".".join(nome.translate(trocas).lower().split())


def _estado(path: Path) -> str:
    """"ausente", "vazio", "exemplo" ou "medido", lido sem gravar nada no arquivo."""
    if not path.exists() or path.stat().st_size == 0:
        return "ausente"
    con = sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)
    try:
        tabelas = {row[0] for row in con.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
        if "example_marker" in tabelas:
            return "exemplo"
        if "users" in tabelas and con.execute("SELECT COUNT(*) FROM users").fetchone()[0] > 0:
            return "medido"
        return "vazio"
    finally:
        con.close()


def preparar(db_path: str | Path, exemplo: bool, hoje: date | None = None) -> None:
    """A conferência da subida (porta 3). Para antes de qualquer escrita quando o banco não é do modo.

    Com `exemplo`, gera o banco num arquivo ausente ou vazio e não toca num banco de exemplo que já existe.
    """
    path = Path(db_path)
    estado = _estado(path)
    if exemplo:
        if estado == "medido":
            raise BancoErrado(NAO_E_EXEMPLO)
        if estado in ("ausente", "vazio"):
            gerar(path, hoje or _hoje())
        return
    if estado == "exemplo":
        raise BancoErrado(E_EXEMPLO)


# ---------------------------------------------------------------- o gerador


def _hoje() -> date:
    """O dia da geração, no relógio que grava `created_at`."""
    return datetime.now().astimezone().date()


def _meses(hoje: date) -> list[tuple[int, int]]:
    ano, mes = hoje.year, hoje.month
    saida = []
    for _ in range(12):
        saida.append((ano, mes))
        mes -= 1
        if mes == 0:
            ano, mes = ano - 1, 12
    return list(reversed(saida))


def _dias(ano: int, mes: int, hoje: date) -> list[date]:
    d = date(ano, mes, 1)
    dias = []
    while d.month == mes and d <= hoje:
        dias.append(d)
        d += timedelta(days=1)
    return dias


def _momento(dia: date, rnd: random.Random) -> datetime:
    return datetime(dia.year, dia.month, dia.day, rnd.randint(8, 18), rnd.randint(0, 59), rnd.randint(0, 59)).astimezone()


def _tokens(rota: str, rnd: random.Random) -> tuple[int, int]:
    if rota == "forte":
        return rnd.randint(400, 1400), rnd.randint(300, 1200)
    if rota == "simples":
        return rnd.randint(40, 160), rnd.randint(30, 220)
    return rnd.randint(60, 200), rnd.randint(40, 180)


def _pergunta(rnd: random.Random, forte_peso: float = 0.3) -> str:
    sorteio = rnd.random()
    if sorteio < 0.2:
        return rnd.choice(PERGUNTAS_NUMERO)
    if sorteio < 1 - forte_peso:
        return rnd.choice(PERGUNTAS_SIMPLES)
    return rnd.choice(PERGUNTAS_FORTE)


class _Gerador:
    def __init__(self, con: sqlite3.Connection, rnd: random.Random):
        self.con = con
        self.rnd = rnd

    def evento(self, user_id, sector_id, tipo, momento, *, rota=None, motivo=None):
        self.con.execute(
            """
            INSERT INTO usage_events (created_at, month_key, user_id, sector_id, event_type, route,
                route_reason, model_id, prompt_tokens, completion_tokens, total_tokens, cost_usd)
            VALUES (?, ?, ?, ?, ?, ?, ?, NULL, 0, 0, 0, 0)
            """,
            (momento.isoformat(timespec="seconds"), momento.strftime("%Y-%m"), user_id, sector_id, tipo, rota, motivo),
        )

    def conversa(self, user_id, sector_id, momentos: list[datetime], perguntas: list[str]) -> list[tuple[str, int]]:
        """Uma conversa com um turno por pergunta; devolve a rota e os tokens totais de cada turno."""
        inicio = momentos[0].isoformat(timespec="seconds")
        conversa_id = self.con.execute(
            "INSERT INTO conversations (user_id, sector_id, title, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
            (user_id, sector_id, perguntas[0][:60], inicio, momentos[-1].isoformat(timespec="seconds")),
        ).lastrowid
        anteriores: list[str] = []
        feitos = []
        for momento, pergunta in zip(momentos, perguntas):
            decisao = decide(pergunta, None, list(anteriores))
            prompt, completion = _tokens(decisao.route, self.rnd)
            carimbo = momento.isoformat(timespec="seconds")
            evento = self.con.execute(
                """
                INSERT INTO usage_events (created_at, month_key, user_id, sector_id, event_type, route,
                    route_reason, model_id, prompt_tokens, completion_tokens, total_tokens, cost_usd)
                VALUES (?, ?, ?, ?, 'turn', ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    carimbo,
                    momento.strftime("%Y-%m"),
                    user_id,
                    sector_id,
                    decisao.route,
                    decisao.reason,
                    decisao.model_id,
                    prompt,
                    completion,
                    prompt + completion,
                    float(cost_usd(decisao.model_id, prompt, completion)),
                ),
            ).lastrowid
            self.con.execute(
                """
                INSERT INTO turns (conversation_id, created_at, question, attachment_name, attachment_text, answer, usage_event_id)
                VALUES (?, ?, ?, NULL, NULL, ?, ?)
                """,
                (conversa_id, carimbo, pergunta, RESPOSTA, evento),
            )
            anteriores.append(pergunta)
            feitos.append((decisao.route, prompt + completion))
        return feitos


def gerar(path: str | Path, hoje: date) -> None:
    """Gera o banco de exemplo em `path`, que tem de estar ausente ou vazio. Mesma data, mesmas linhas."""
    path = Path(path)
    store = Store(path)
    store.init(seed_cast=False)
    rnd = random.Random(SEMENTE)
    meses = _meses(hoje)
    mes_atual = hoje.strftime("%Y-%m")
    with store.immediate() as con:
        for slug, nome in SETORES:
            con.execute("INSERT OR IGNORE INTO sectors (slug, name) VALUES (?, ?)", (slug, nome))
        setor = {row["slug"]: row["id"] for row in con.execute("SELECT id, slug FROM sectors")}

        def pessoa(nome, local, perfil, slug):
            return con.execute(
                "INSERT INTO users (email, name, role, sector_id) VALUES (?, ?, ?, ?)",
                (_email(local), nome, perfil, setor[slug] if slug else None),
            ).lastrowid

        ids: dict[str, int] = {}
        onde: dict[str, str] = {}
        ids[ADMIN[1]] = pessoa(ADMIN[0], ADMIN[1], "admin", None)
        for slug, _ in SETORES:
            nome, local = GESTORES[slug]
            ids[local] = pessoa(nome, local, "gestor", slug)
            onde[local] = slug
            for nome in COLABORADORES[slug]:
                local = _local(nome)
                ids[local] = pessoa(nome, local, "colaborador", slug)
                onde[local] = slug

        g = _Gerador(con, rnd)
        forte_no_mes: dict[str, int] = {}
        com_chat = [local for local in ids if local != ADMIN[1]]
        for indice, (ano, mes) in enumerate(meses):
            if indice == 0:
                continue  # o primeiro mês da janela fica sem uso na empresa
            dias = _dias(ano, mes, hoje)
            corrente = f"{ano:04d}-{mes:02d}" == mes_atual
            for local in com_chat:
                slug = onde[local]
                if slug == SETOR_SEM_USO or local == PENDENTE:
                    continue
                if local in (BLOQUEADA, ACIMA_80) and corrente:
                    continue  # o mês corrente dessas duas é montado abaixo, para o percentual cair onde deve
                if rnd.random() < 0.25:
                    continue
                for _ in range(rnd.randint(1, 3)):
                    n = rnd.randint(1, 3)
                    momentos = sorted(_momento(rnd.choice(dias), rnd) for _ in range(n))
                    perguntas = [_pergunta(rnd) for _ in range(n)]
                    setor_do_turno = slug
                    if local == MUDOU_DE_SETOR and (not corrente or momentos[0].day <= max(1, hoje.day // 2)):
                        setor_do_turno = SETOR_ANTERIOR
                    for rota, total in g.conversa(ids[local], setor[setor_do_turno], momentos, perguntas):
                        if corrente and rota == "forte":
                            forte_no_mes[local] = forte_no_mes.get(local, 0) + total

        # O mês corrente da bloqueada e da que passou de 80%: só rota forte, para o limite ficar abaixo do gasto.
        dias_atuais = _dias(hoje.year, hoje.month, hoje)
        for local in (BLOQUEADA, ACIMA_80):
            momentos = sorted(_momento(rnd.choice(dias_atuais), rnd) for _ in range(3))
            for rota, total in g.conversa(ids[local], setor[onde[local]], momentos, [rnd.choice(PERGUNTAS_FORTE) for _ in range(3)]):
                forte_no_mes[local] = forte_no_mes.get(local, 0) + total
        # A troca de setor tem turno nos dois setores no mês corrente, um em cada metade dele.
        g.conversa(ids[MUDOU_DE_SETOR], setor[SETOR_ANTERIOR], [_momento(dias_atuais[0], rnd)], [rnd.choice(PERGUNTAS_SIMPLES)])
        g.conversa(ids[MUDOU_DE_SETOR], setor[onde[MUDOU_DE_SETOR]], [_momento(dias_atuais[-1], rnd)], [rnd.choice(PERGUNTAS_SIMPLES)])
        # A desativada tem turno no mês corrente.
        g.conversa(ids[DESATIVADA], setor[onde[DESATIVADA]], [_momento(dias_atuais[0], rnd)], [rnd.choice(PERGUNTAS_SIMPLES)])

        # Limites: a bloqueada com 100% ou mais, a outra entre 80% e 99%, uma sem limite; o resto com folga.
        limites: dict[str, int | None] = {}
        for local in com_chat:
            limites[local] = rnd.choice((20000, 25000, 30000, 40000))
        limites[BLOQUEADA] = max(1000, (forte_no_mes[BLOQUEADA] * 9 // 10) // 100 * 100)
        limites[ACIMA_80] = -(-forte_no_mes[ACIMA_80] * 100 // 90 // 100) * 100
        limites[SEM_LIMITE] = None
        limites[DESATIVADA] = None
        for local, limite in limites.items():
            con.execute("UPDATE users SET monthly_limit_tokens = ? WHERE id = ?", (limite, ids[local]))
        con.execute("UPDATE users SET deactivated_at = ? WHERE id = ?", (_momento(dias_atuais[-1], rnd).isoformat(timespec="seconds"), ids[DESATIVADA]))

        # Tetos: a soma dos limites do setor mais uma reserva.
        for slug, _ in SETORES:
            soma = sum(limites[l] or 0 for l in com_chat if onde[l] == slug)
            con.execute("UPDATE sectors SET monthly_cap_tokens = ? WHERE id = ?", (soma + 20000, setor[slug]))
        agora = _momento(dias_atuais[0], rnd).isoformat(timespec="seconds")
        con.execute(
            "INSERT INTO user_month_bonuses (user_id, sector_id, month_key, tokens, created_at) VALUES (?, ?, ?, ?, ?)",
            (ids[BONUS_PESSOA], setor[onde[BONUS_PESSOA]], mes_atual, 5000, agora),
        )
        con.execute(
            "INSERT INTO sector_month_bonuses (sector_id, month_key, tokens, created_at) VALUES (?, ?, ?, ?)",
            (setor[BONUS_SETOR], mes_atual, 10000, agora),
        )

        # Os eventos sem texto do mês corrente.
        g.evento(ids[BLOQUEADA], setor[onde[BLOQUEADA]], "blocked_by_limit", _momento(dias_atuais[-1], rnd), rota="forte", motivo="bloqueado por limite")
        g.evento(ids[ANEXO_RECUSADO], setor[onde[ANEXO_RECUSADO]], "attachment_rejected", _momento(dias_atuais[-1], rnd))
        g.evento(ids[ENTRADA_RECUSADA], setor[onde[ENTRADA_RECUSADA]], "access_denied", _momento(dias_atuais[-1], rnd))

        # A pessoa que mudou de setor está hoje no setor novo; os turnos antigos ficam no setor em que foram gravados.
        con.execute("CREATE TABLE example_marker (seed INTEGER NOT NULL, generated_on TEXT NOT NULL)")
        con.execute("INSERT INTO example_marker (seed, generated_on) VALUES (?, ?)", (SEMENTE, hoje.isoformat()))
    con = sqlite3.connect(path)
    try:
        con.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    finally:
        con.close()
