"""O banco de exemplo (portas 2 a 4 do plano `versao-banca-r3b`, AD-069).

Gera, de semente fixa, 40 pessoas fictícias em 5 setores e 24 meses de uso até o dia da geração,
com as situações da resposta 13 do autor. Nada daqui toca o banco medido: o gerador só escreve num
arquivo ausente ou vazio, e a subida para antes de abrir um banco que não é do modo em que roda.

Cada conversa do exemplo tem um tema só (`switch/temas/`), da abertura ao último turno, e a saída do
modelo forte fica perto de 800 tokens por turno. Com esse volume, "Registros" pede uma página de 20
linhas por vez ao `switch`, em vez da lista do mês inteiro (plano `pontos-abertos-20261214`).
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
from switch.temas.setores import TEMAS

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

# O que as pessoas perguntam mora em `switch/temas/`: 8 temas por setor com uso, e cada conversa é de
# um tema só (S2 do plano `pontos-abertos-20261214`). Cada pergunta tem a sua resposta, só dela. A rota e
# o motivo saem de `decide`, como no chat. O CPF ou o CNPJ fictício só aparece no fecho de um tema.
CNPJ_FICTICIO = "00.000.000/0000-00"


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
ADOCAO_FINAL = 0.66
CURVA = 1.5
FIM_DE_SEMANA = 0.02
SETOR_FECHAMENTO = "financeiro"
DIAS_FECHAMENTO = 5
TURNOS_POR_CONVERSA = (5, 15)
# A chance de cada um dos dois PDFs do tema entrar numa conversa.
ANEXO_NA_CONVERSA = 0.3
NUMERO_NO_FIM = 0.3
NUMERO_NO_ANEXO = 1 / 3
DUAS_CONVERSAS = 0.65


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
        # A saída do forte perto de 800 tokens (critério 23 do plano `pontos-abertos-20261214`).
        return rnd.randint(3400, 3990), rnd.randint(700, 900)
    if rota == "simples":
        return rnd.randint(150, 900), rnd.randint(80, 400)
    return rnd.randint(300, 1500), rnd.randint(100, 500)


def _perguntas(rnd: random.Random, slug: str, so_forte: bool = False) -> list[tuple[str, tuple[str, str] | None, str]]:
    """Os turnos de uma conversa do setor: pergunta, anexo (nome e texto) ou nada, e a resposta da pergunta.

    Um tema por conversa (critério 19 do plano `pontos-abertos-20261214`): uma abertura, as continuações
    na ordem em que o tema as escreve, sem repetir, os PDFs do tema em qualquer ponto depois da abertura
    e, às vezes, um fecho com o CPF ou o CNPJ fictício, só no último turno: depois dele a conversa toda
    iria para a máquina. `so_forte` dá uma conversa curta só da rota forte, para as situações do limite.
    """
    tema = rnd.choice(TEMAS[slug])
    if so_forte:
        forte = lambda par: decide(par[0], None, []).route == "forte"  # noqa: E731
        pergunta, resposta = rnd.choice([par for par in tema.aberturas if forte(par)])
        fortes = [par for par in tema.continuacoes if forte(par)]
        escolhidas = sorted(rnd.sample(range(len(fortes)), TURNOS_POR_CONVERSA[0] - 1))
        return [(pergunta, None, resposta), *((fortes[i][0], None, fortes[i][1]) for i in escolhidas)]
    n = rnd.randint(*TURNOS_POR_CONVERSA)
    fecho = rnd.random() < NUMERO_NO_FIM
    meio = n - 1 - fecho
    anexos = [anexo for anexo in tema.anexos if rnd.random() < ANEXO_NA_CONVERSA][:meio]
    escolhidas = sorted(rnd.sample(range(len(tema.continuacoes)), meio - len(anexos)))
    seguem: list = [(tema.continuacoes[i][0], None, tema.continuacoes[i][1]) for i in escolhidas]
    for nome, texto, pergunta, resposta in anexos:
        seguem.insert(rnd.randint(0, len(seguem)), (pergunta, (nome, texto), resposta))
    pergunta, resposta = rnd.choice(tema.aberturas)
    saida = [(pergunta, None, resposta), *seguem]
    if fecho:
        if rnd.random() < NUMERO_NO_ANEXO:
            nome, texto, pergunta, resposta = tema.anexo_cpf
            saida.append((pergunta, (nome, texto), resposta))
        else:
            pergunta, resposta = rnd.choice(tema.fechos)
            saida.append((pergunta, None, resposta))
    return saida


class _Gerador:
    """Junta as linhas em memória, com os ids já dados, e grava tudo de uma vez no fim."""

    def __init__(self, con: sqlite3.Connection, rnd: random.Random):
        self.con = con
        self.rnd = rnd
        self.eventos: list[tuple] = []
        self.turnos: list[tuple] = []
        self.conversas: list[tuple] = []
        self.anexos: list[tuple] = []

    def evento(self, user_id, sector_id, tipo, momento, *, rota=None, motivo=None):
        self.eventos.append(
            (len(self.eventos) + 1, momento.isoformat(timespec="seconds"), momento.strftime("%Y-%m"), user_id, sector_id, tipo, rota, motivo, None, 0, 0, 0, 0.0)
        )

    def conversa(self, user_id, sector_id, momentos: list[datetime], turnos: list[tuple]) -> list[tuple[str, int]]:
        """Uma conversa com um turno por pergunta; devolve a rota e os tokens totais de cada turno.

        A rota sai de `decide` com o anexo e a conversa anterior que o chat lê (`switch.conversa.history`).
        O anexo fica também em `attachments`, na mesma conversa (critério 20).
        """
        conversa_id = len(self.conversas) + 1
        self.conversas.append(
            (conversa_id, user_id, sector_id, turnos[0][0][:60], momentos[0].isoformat(timespec="seconds"), momentos[-1].isoformat(timespec="seconds"))
        )
        anteriores: list[dict] = []
        feitos = []
        for momento, (pergunta, anexo, resposta) in zip(momentos, turnos):
            nome, texto = anexo if anexo else (None, None)
            decisao = decide(pergunta, texto, history(anteriores))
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
            self.turnos.append((len(self.turnos) + 1, conversa_id, carimbo, pergunta, nome, texto, resposta, evento_id))
            if anexo:
                self.anexos.append((len(self.anexos) + 1, conversa_id, nome, texto, carimbo))
            anteriores.append({"question": pergunta, "attachment_text": texto, "answer": resposta})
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
        self.con.executemany(
            "INSERT INTO attachments (id, conversation_id, name, text, created_at) VALUES (?, ?, ?, ?, ?)",
            self.anexos,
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
        slug_de = {i: slug for slug, i in setor.items()}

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
        meio_do_mes = max(1, hoje.day // 2)

        def setor_do_turno(local: str, dia: date) -> int:
            # A pessoa que mudou de setor esteve no anterior até a metade do mês corrente.
            if local == MUDOU_DE_SETOR and (dia.strftime("%Y-%m") != mes_atual or dia.day <= meio_do_mes):
                return setor[SETOR_ANTERIOR]
            return setor[onde[local]]

        def conversa_no_dia(local: str, dia: date, setor_id: int | None = None, so_forte: bool = False) -> None:
            setor_id = setor_do_turno(local, dia) if setor_id is None else setor_id
            turnos = _perguntas(rnd, slug_de[setor_id], so_forte)
            g.conversa(ids[local], setor_id, _momentos(dia, len(turnos), rnd), turnos)

        for indice, (ano, mes) in enumerate(meses):
            if indice == 0:
                continue  # o primeiro mês da janela fica sem uso na empresa
            adocao = ADOCAO_INICIAL + (ADOCAO_FINAL - ADOCAO_INICIAL) * ((indice - 1) / (len(meses) - 2)) ** CURVA
            fechamento = set(_uteis_do_mes(ano, mes)[-DIAS_FECHAMENTO:])
            for dia in _dias(ano, mes, hoje):
                util = dia.weekday() < 5
                antes = len(g.conversas)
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
                # Nenhum dia útil de um mês com uso fica sem turno (critério antigo 5), pela regra e não pela sorte.
                if util and len(g.conversas) == antes:
                    conversa_no_dia(rnd.choice(usam), dia)

        # As situações do mês corrente valem em qualquer dia da geração, também no dia 1 e num fim de semana
        # (passe de correção da revisão): o primeiro e o último dia do mês até hoje, úteis ou não.
        primeiro, ultimo = dias_atuais[0], dias_atuais[-1]
        # A troca de setor tem turno nos dois setores: no anterior no primeiro dia, no novo no último.
        conversa_no_dia(MUDOU_DE_SETOR, primeiro, setor[SETOR_ANTERIOR])
        conversa_no_dia(MUDOU_DE_SETOR, ultimo, setor[onde[MUDOU_DE_SETOR]])
        # A desativada tem turno no mês corrente.
        conversa_no_dia(DESATIVADA, primeiro)
        # A bloqueada e a que passou de 80% têm uso na rota forte, para o limite ficar abaixo do gasto.
        for local in (BLOQUEADA, ACIMA_80):
            conversa_no_dia(local, ultimo, so_forte=True)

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
        # A lista de conversas soma os turnos de cada conversa: sem o índice, ela varre `turns` inteira uma vez
        # por conversa e leva segundos no volume do exemplo. Só o banco de exemplo o tem (decisão do autor, S2).
        con.execute("CREATE INDEX turns_conversation ON turns(conversation_id)")

        # A pessoa que mudou de setor está hoje no setor novo; os turnos antigos ficam no setor em que foram gravados.
        con.execute("CREATE TABLE example_marker (seed INTEGER NOT NULL, generated_on TEXT NOT NULL)")
        con.execute("INSERT INTO example_marker (seed, generated_on) VALUES (?, ?)", (SEMENTE, hoje.isoformat()))
    con = sqlite3.connect(path)
    try:
        con.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    finally:
        con.close()
