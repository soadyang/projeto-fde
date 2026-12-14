"""O banco de exemplo (portas 2 a 4 do plano `versao-banca-r3b`, AD-069).

Gera, de semente fixa, 40 pessoas fictícias em 5 setores e 24 meses de uso até o dia da geração,
com as situações da resposta 13 do autor. Nada daqui toca o banco medido: o gerador só escreve num
arquivo ausente ou vazio, e a subida para antes de abrir um banco que não é do modo em que roda.
"""

import os
import random
import sqlite3
from datetime import date, datetime, timedelta
from pathlib import Path

from switch.conversa import history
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


# O volume de uma empresa média (critérios 1 a 6 do plano `revisao-3-8-10`): a chance de uma pessoa
# usar o chat num dia útil cresce de ADOCAO_INICIAL, no primeiro mês com uso, a ADOCAO_FINAL, no
# corrente, numa curva que acelera (CURVA); quem usa abre uma conversa de 5 a 15 turnos, às vezes duas
# (DUAS_CONVERSAS). O volume é o menor que fica nas faixas do plano: a tela tem de abrir em até 2 s. No fim de semana quase ninguém
# usa. Nos últimos dias úteis do mês o Financeiro fecha o mês e todo mundo dele usa, mais vezes.
MESES = 24
ADOCAO_INICIAL = 0.13
ADOCAO_FINAL = 0.62
CURVA = 1.5
FIM_DE_SEMANA = 0.02
SETOR_FECHAMENTO = "financeiro"
DIAS_FECHAMENTO = 5
TURNOS_POR_CONVERSA = (5, 15)
FORTE_PESO = 0.59
NUMERO_NO_FIM = 0.3
DUAS_CONVERSAS = 0.2


def _meses(hoje: date) -> list[tuple[int, int]]:
    ano, mes = hoje.year, hoje.month
    saida = []
    for _ in range(MESES):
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


def _uteis_do_mes(ano: int, mes: int) -> list[date]:
    """Os dias úteis do mês inteiro, também os que ainda não chegaram: o fechamento é o fim do mês."""
    d = date(ano, mes, 1)
    dias = []
    while d.month == mes:
        if d.weekday() < 5:
            dias.append(d)
        d += timedelta(days=1)
    return dias


def _momento(dia: date, rnd: random.Random) -> datetime:
    return datetime(dia.year, dia.month, dia.day, rnd.randint(8, 18), rnd.randint(0, 59), rnd.randint(0, 59)).astimezone()


def _momentos(dia: date, n: int, rnd: random.Random) -> list[datetime]:
    """Os turnos de uma conversa, no mesmo dia, de um a seis minutos um do outro."""
    atual = datetime(dia.year, dia.month, dia.day, rnd.randint(8, 16), rnd.randint(0, 59), rnd.randint(0, 59))
    saida = []
    for _ in range(n):
        saida.append(atual.astimezone())
        atual += timedelta(minutes=rnd.randint(1, 6), seconds=rnd.randint(0, 59))
    return saida


def _tokens(rota: str, rnd: random.Random) -> tuple[int, int]:
    if rota == "forte":
        return rnd.randint(3400, 3990), rnd.randint(1000, 1190)
    if rota == "simples":
        return rnd.randint(150, 900), rnd.randint(80, 400)
    return rnd.randint(300, 1500), rnd.randint(100, 500)


def _perguntas(rnd: random.Random) -> list[str]:
    """As perguntas de uma conversa. A de CPF só no fim: depois dela a conversa toda iria para a máquina."""
    n = rnd.randint(*TURNOS_POR_CONVERSA)
    saida = [rnd.choice(PERGUNTAS_FORTE if rnd.random() < FORTE_PESO else PERGUNTAS_SIMPLES) for _ in range(n)]
    if rnd.random() < NUMERO_NO_FIM:
        saida[-1] = rnd.choice(PERGUNTAS_NUMERO)
    return saida


class _Gerador:
    """Junta as linhas em memória, com os ids já dados, e grava tudo de uma vez no fim."""

    def __init__(self, con: sqlite3.Connection, rnd: random.Random):
        self.con = con
        self.rnd = rnd
        self.eventos: list[tuple] = []
        self.turnos: list[tuple] = []
        self.conversas: list[tuple] = []

    def evento(self, user_id, sector_id, tipo, momento, *, rota=None, motivo=None):
        self.eventos.append(
            (len(self.eventos) + 1, momento.isoformat(timespec="seconds"), momento.strftime("%Y-%m"), user_id, sector_id, tipo, rota, motivo, None, 0, 0, 0, 0.0)
        )

    def conversa(self, user_id, sector_id, momentos: list[datetime], perguntas: list[str]) -> list[tuple[str, int]]:
        """Uma conversa com um turno por pergunta; devolve a rota e os tokens totais de cada turno.

        A rota sai de `decide` com a conversa anterior que o chat lê (`switch.conversa.history`).
        """
        conversa_id = len(self.conversas) + 1
        self.conversas.append(
            (conversa_id, user_id, sector_id, perguntas[0][:60], momentos[0].isoformat(timespec="seconds"), momentos[-1].isoformat(timespec="seconds"))
        )
        anteriores: list[dict] = []
        feitos = []
        for momento, pergunta in zip(momentos, perguntas):
            decisao = decide(pergunta, None, history(anteriores))
            prompt, completion = _tokens(decisao.route, self.rnd)
            carimbo = momento.isoformat(timespec="seconds")
            evento_id = len(self.eventos) + 1
            self.eventos.append(
                (
                    evento_id,
                    carimbo,
                    momento.strftime("%Y-%m"),
                    user_id,
                    sector_id,
                    "turn",
                    decisao.route,
                    decisao.reason,
                    decisao.model_id,
                    prompt,
                    completion,
                    prompt + completion,
                    float(cost_usd(decisao.model_id, prompt, completion)),
                )
            )
            self.turnos.append((len(self.turnos) + 1, conversa_id, carimbo, pergunta, None, None, RESPOSTA, evento_id))
            anteriores.append({"question": pergunta, "attachment_text": None, "answer": RESPOSTA})
            feitos.append((decisao.route, prompt + completion))
        return feitos

    def gravar(self) -> None:
        self.con.executemany(
            """
            INSERT INTO usage_events (id, created_at, month_key, user_id, sector_id, event_type, route,
                route_reason, model_id, prompt_tokens, completion_tokens, total_tokens, cost_usd)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            self.eventos,
        )
        self.con.executemany(
            "INSERT INTO conversations (id, user_id, sector_id, title, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
            self.conversas,
        )
        self.con.executemany(
            """
            INSERT INTO turns (id, conversation_id, created_at, question, attachment_name, attachment_text, answer, usage_event_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            self.turnos,
        )


def _mil_acima(tokens: float) -> int:
    return int(-(-tokens // 1000)) * 1000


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
        com_chat = [local for local in ids if local != ADMIN[1]]
        usam = [local for local in com_chat if onde[local] != SETOR_SEM_USO and local != PENDENTE]
        fator = {local: rnd.uniform(0.85, 1.15) for local in usam}
        dias_atuais = _dias(hoje.year, hoje.month, hoje)
        uteis_atuais = [d for d in dias_atuais if d.weekday() < 5]
        meio_do_mes = max(1, hoje.day // 2)

        def setor_do_turno(local: str, dia: date) -> int:
            # A pessoa que mudou de setor esteve no anterior até a metade do mês corrente.
            if local == MUDOU_DE_SETOR and (dia.strftime("%Y-%m") != mes_atual or dia.day <= meio_do_mes):
                return setor[SETOR_ANTERIOR]
            return setor[onde[local]]

        def conversa_no_dia(local: str, dia: date) -> None:
            perguntas = _perguntas(rnd)
            g.conversa(ids[local], setor_do_turno(local, dia), _momentos(dia, len(perguntas), rnd), perguntas)

        for indice, (ano, mes) in enumerate(meses):
            if indice == 0:
                continue  # o primeiro mês da janela fica sem uso na empresa
            adocao = ADOCAO_INICIAL + (ADOCAO_FINAL - ADOCAO_INICIAL) * ((indice - 1) / (len(meses) - 2)) ** CURVA
            fechamento = set(_uteis_do_mes(ano, mes)[-DIAS_FECHAMENTO:])
            for dia in _dias(ano, mes, hoje):
                util = dia.weekday() < 5
                for local in usam:
                    if not util:
                        if rnd.random() < FIM_DE_SEMANA:
                            conversa_no_dia(local, dia)
                        continue
                    if onde[local] == SETOR_FECHAMENTO and dia in fechamento:
                        for _ in range(2):
                            conversa_no_dia(local, dia)
                        continue
                    if rnd.random() < min(1.0, adocao * fator[local]):
                        for _ in range(2 if rnd.random() < DUAS_CONVERSAS else 1):
                            conversa_no_dia(local, dia)

        # A troca de setor tem turno nos dois setores no mês corrente, um em cada metade dele.
        conversa_no_dia(MUDOU_DE_SETOR, uteis_atuais[0])
        conversa_no_dia(MUDOU_DE_SETOR, uteis_atuais[-1])
        # A desativada tem turno no mês corrente.
        conversa_no_dia(DESATIVADA, uteis_atuais[0])

        # Limites proporcionais ao uso forte do mês corrente (critério 9): cada pessoa fica abaixo de
        # 80%; a bloqueada passa de 100% e a outra fica entre 80% e 99%; uma sem limite.
        forte_no_mes: dict[int, int] = {}
        for e in g.eventos:
            if e[5] == "turn" and e[6] == "forte" and e[2] == mes_atual:
                forte_no_mes[e[3]] = forte_no_mes.get(e[3], 0) + e[11]
        limites: dict[str, int | None] = {}
        for local in com_chat:
            gasto = forte_no_mes.get(ids[local], 0)
            if gasto:
                limites[local] = int(-(-gasto / rnd.uniform(0.40, 0.75) // 10000)) * 10000
            else:
                limites[local] = rnd.choice((100000, 150000, 200000))
        limites[BLOQUEADA] = forte_no_mes[ids[BLOQUEADA]] * 9 // 10 // 1000 * 1000
        limites[ACIMA_80] = _mil_acima(forte_no_mes[ids[ACIMA_80]] / 0.88)
        limites[SEM_LIMITE] = None
        limites[DESATIVADA] = None
        for local, limite in limites.items():
            con.execute("UPDATE users SET monthly_limit_tokens = ? WHERE id = ?", (limite, ids[local]))
        desativada_em = datetime(hoje.year, hoje.month, hoje.day, 19, 0, 0).astimezone()
        con.execute("UPDATE users SET deactivated_at = ? WHERE id = ?", (desativada_em.isoformat(timespec="seconds"), ids[DESATIVADA]))

        # Tetos: a soma dos limites do setor mais 10%, arredondada para cima ao milhar.
        for slug, _ in SETORES:
            soma = sum(limites[l] or 0 for l in com_chat if onde[l] == slug)
            con.execute("UPDATE sectors SET monthly_cap_tokens = ? WHERE id = ?", (-(-soma * 11 // 10_000) * 1000, setor[slug]))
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
        g.gravar()

        # A pessoa que mudou de setor está hoje no setor novo; os turnos antigos ficam no setor em que foram gravados.
        con.execute("CREATE TABLE example_marker (seed INTEGER NOT NULL, generated_on TEXT NOT NULL)")
        con.execute("INSERT INTO example_marker (seed, generated_on) VALUES (?, ?)", (SEMENTE, hoje.isoformat()))
    con = sqlite3.connect(path)
    try:
        con.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    finally:
        con.close()
