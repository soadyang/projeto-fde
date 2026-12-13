import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path

from switch.limits import (
    NO_CAP,
    LimitRejected,
    assert_cap_fits,
    assert_limit_fits,
    base_distributed,
    effective,
    month_distributed,
)
from switch.mudanca import Decisao, MudancaRecusada, decidir, ja_tem_gestor
from switch.session import HOURS, hash_password, new_token, token_hash

SECTORS = (
    ("financeiro", "Financeiro"),
    ("juridico", "Jurídico"),
    ("rh", "RH"),
)

# Oito pessoas: admin, um gestor por setor, dois colaboradores em Financeiro e em Jurídico.
USERS = (
    ("admin@empresa.ficticia", "Administrador", "admin", None),
    ("gestor.financeiro@empresa.ficticia", "Helena Prado", "gestor", "financeiro"),
    ("ana@empresa.ficticia", "Ana Lima", "colaborador", "financeiro"),
    ("bruno@empresa.ficticia", "Bruno Dias", "colaborador", "financeiro"),
    ("gestor.juridico@empresa.ficticia", "Igor Bastos", "gestor", "juridico"),
    ("carla@empresa.ficticia", "Carla Nunes", "colaborador", "juridico"),
    ("diego@empresa.ficticia", "Diego Paz", "colaborador", "juridico"),
    ("gestor.rh@empresa.ficticia", "Lúcia Mendes", "gestor", "rh"),
)


class Store:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        # A regra de "primeiro acesso pendente"; o exemplo troca por uma que não lê sessão (AD-069).
        self.pending_sql = _PENDING

    def connect(self) -> sqlite3.Connection:
        con = sqlite3.connect(self.path)
        con.row_factory = sqlite3.Row
        con.execute("PRAGMA foreign_keys = ON")
        con.execute("PRAGMA journal_mode = WAL")
        return con

    @contextmanager
    def _session(self):
        con = self.connect()
        try:
            yield con
            con.commit()
        finally:
            con.close()

    def init(self, *, seed_cast: bool = True) -> None:
        # `seed_cast=False`: o banco de exemplo nasce sem o elenco medido (R3b, porta 3).
        self._widen_events()
        with self._session() as con:
            con.executescript(_SCHEMA)
            _ensure_column(
                con,
                "sectors",
                "monthly_cap_tokens",
                "monthly_cap_tokens INTEGER CHECK (monthly_cap_tokens IS NULL OR monthly_cap_tokens >= 0)",
            )
            _ensure_column(
                con,
                "users",
                "monthly_limit_tokens",
                "monthly_limit_tokens INTEGER CHECK (monthly_limit_tokens IS NULL OR monthly_limit_tokens >= 0)",
            )
            _ensure_column(con, "users", "password_hash", "password_hash TEXT")
            _ensure_column(con, "users", "deactivated_at", "deactivated_at TEXT")
            # Porta 1 da R3a: nascem nulas e nenhuma linha antiga é preenchida.
            _ensure_column(con, "users", "job_title", "job_title TEXT")
            _ensure_column(con, "users", "avatar_color", "avatar_color TEXT")
            # Porta 7 da R3c: a extensão da imagem enviada e a hora da gravação; nulas para quem não enviou.
            _ensure_column(con, "users", "avatar_image", "avatar_image TEXT")
            _ensure_column(con, "users", "avatar_image_at", "avatar_image_at TEXT")
            _ensure_column(con, "users", "first_login_at", "first_login_at TEXT")
            # Porta 2 da R3a: NULL quando a sessão nasceu da senha; o id de quem entrou quando nasceu do atalho.
            _ensure_column(con, "sessions", "origin_user_id", "origin_user_id INTEGER REFERENCES users(id)")
            # Porta 1 da R3c: o perfil de quem criou a conversa. Na subida, a conversa sem o campo recebe o
            # perfil atual da dona, uma vez ('colaborador' para quem hoje é administrador). É a única escrita
            # em linha antiga; nenhum outro campo de `conversations` muda, nem `turns` ou `usage_events`.
            _ensure_column(con, "conversations", "author_role", "author_role TEXT")
            con.execute(
                """
                UPDATE conversations
                SET author_role = CASE
                    WHEN (SELECT role FROM users WHERE users.id = conversations.user_id) = 'gestor' THEN 'gestor'
                    ELSE 'colaborador'
                END
                WHERE author_role IS NULL
                """
            )
            for slug, name in SECTORS:
                con.execute(
                    "INSERT OR IGNORE INTO sectors (slug, name) VALUES (?, ?)",
                    (slug, name),
                )
            for email, name, role, sector_slug in USERS if seed_cast else ():
                sector_id = None
                if sector_slug:
                    sector_id = con.execute(
                        "SELECT id FROM sectors WHERE slug = ?", (sector_slug,)
                    ).fetchone()["id"]
                con.execute(
                    "INSERT OR IGNORE INTO users (email, name, role, sector_id) VALUES (?, ?, ?, ?)",
                    (email, name, role, sector_id),
                )

    def _widen_events(self) -> None:
        if not self.path.exists():
            return
        con = sqlite3.connect(self.path, isolation_level=None)
        try:
            row = con.execute(
                "SELECT sql FROM sqlite_master WHERE type = 'table' AND name = 'usage_events'"
            ).fetchone()
            if row is None or "blocked_by_limit" in row[0]:
                return
            # SQLite não altera CHECK: recria a tabela e copia as linhas.
            con.execute("PRAGMA foreign_keys = OFF")
            con.executescript(_EVENTS_REBUILD)
        finally:
            con.close()

    @contextmanager
    def immediate(self):
        con = sqlite3.connect(self.path, isolation_level=None)
        con.row_factory = sqlite3.Row
        con.execute("PRAGMA foreign_keys = ON")
        try:
            con.execute("BEGIN IMMEDIATE")
            yield con
            con.execute("COMMIT")
        except Exception:
            try:
                con.execute("ROLLBACK")
            except sqlite3.Error:
                pass
            raise
        finally:
            con.close()

    def user_by_email(self, email: str) -> dict | None:
        with self._session() as con:
            row = con.execute(
                """
                SELECT u.id, u.email, u.name, u.role, u.sector_id,
                       u.monthly_limit_tokens, u.deactivated_at, s.slug AS sector_slug
                FROM users u
                LEFT JOIN sectors s ON s.id = u.sector_id
                WHERE lower(u.email) = lower(?)
                """,
                (email.strip(),),
            ).fetchone()
            found = dict(row) if row else None
        return found

    def seed_passwords(self, password: str) -> None:
        if not password:
            return
        with self._session() as con:
            empty = [row["id"] for row in con.execute("SELECT id FROM users WHERE password_hash IS NULL")]
            for user_id in empty:
                con.execute(
                    "UPDATE users SET password_hash = ? WHERE id = ? AND password_hash IS NULL",
                    (hash_password(password), user_id),
                )

    def login_row(self, email: str) -> tuple[dict | None, str | None]:
        with self._session() as con:
            row = con.execute(
                "SELECT id, password_hash FROM users WHERE lower(email) = lower(?)",
                (email.strip(),),
            ).fetchone()
        if row is None:
            return None, None
        return self._person(row["id"]), row["password_hash"]

    def open_session(self, user_id: int, origin_user_id: int | None = None) -> str:
        """`origin_user_id` é quem entrou, quando a sessão nasce do atalho (porta 2); `None` na entrada com senha."""
        token = new_token()
        now = datetime.now().astimezone()
        with self._session() as con:
            con.execute(
                """
                INSERT INTO sessions (token_hash, user_id, created_at, expires_at, origin_user_id)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    token_hash(token),
                    user_id,
                    now.isoformat(timespec="seconds"),
                    (now + timedelta(hours=HOURS)).isoformat(timespec="seconds"),
                    origin_user_id,
                ),
            )
        return token

    def record_first_login(self, user_id: int) -> None:
        """A primeira entrada com senha (critério 13): grava uma vez; as seguintes não mudam o valor."""
        with self._session() as con:
            con.execute(
                "UPDATE users SET first_login_at = ? WHERE id = ? AND first_login_at IS NULL",
                (_stamp(), user_id),
            )

    def session_user(self, token: str) -> dict | None:
        if not token:
            return None
        with self._session() as con:
            row = con.execute(
                "SELECT user_id, expires_at, origin_user_id FROM sessions WHERE token_hash = ?",
                (token_hash(token),),
            ).fetchone()
        if row is None:
            return None
        if datetime.fromisoformat(row["expires_at"]) <= datetime.now().astimezone():
            return None
        person = self._person(row["user_id"])
        # A desativada não passa nem com uma sessão que sobrou (critério 19).
        if person is None or person["deactivated_at"] is not None:
            return None
        person["origin_user_id"] = row["origin_user_id"]
        person["origin"] = None
        if row["origin_user_id"] is not None:
            # Quem entrou pelo atalho precisa continuar ativo: desativado, a sessão que ele abriu não vale (critério 39).
            origin = self._person(row["origin_user_id"])
            if origin is None or origin["deactivated_at"] is not None:
                return None
            # Quem entrou deixou de ser administrador: a sessão volta a ser dele, com o perfil novo (AD-078).
            if origin["role"] != "admin":
                origin["origin_user_id"] = None
                origin["origin"] = None
                return origin
            person["origin"] = origin
        return person

    def record_swap(self, actor_user_id: int, target_user_id: int) -> None:
        """Uma troca pelo atalho (porta 3): quem entrou, quem passou a ser visto e quando; nada em `usage_events`."""
        moment = datetime.now().astimezone()
        with self._session() as con:
            con.execute(
                """
                INSERT INTO person_swaps (created_at, month_key, actor_user_id, target_user_id)
                VALUES (?, ?, ?, ?)
                """,
                (moment.isoformat(timespec="seconds"), moment.strftime("%Y-%m"), actor_user_id, target_user_id),
            )

    def person_swaps(self, month_key: str) -> list[dict]:
        """As trocas do mês, com o nome, o e-mail e a cor de quem entrou e de quem foi visto."""
        with self._session() as con:
            return [
                dict(row)
                for row in con.execute(
                    """
                    SELECT p.id, p.created_at,
                           a.name AS actor_name, a.email AS actor_email, a.avatar_color AS actor_avatar_color,
                           a.id AS actor_id, a.avatar_image AS actor_avatar_image, a.avatar_image_at AS actor_avatar_image_at,
                           t.name AS target_name, t.email AS target_email, t.avatar_color AS target_avatar_color,
                           t.id AS target_id, t.avatar_image AS target_avatar_image, t.avatar_image_at AS target_avatar_image_at
                    FROM person_swaps p
                    JOIN users a ON a.id = p.actor_user_id
                    JOIN users t ON t.id = p.target_user_id
                    WHERE p.month_key = ?
                    ORDER BY p.created_at DESC, p.id DESC
                    """,
                    (month_key,),
                )
            ]

    def close_session(self, token: str) -> None:
        if not token:
            return
        with self._session() as con:
            con.execute("DELETE FROM sessions WHERE token_hash = ?", (token_hash(token),))

    def cast(self) -> list[dict]:
        with self._session() as con:
            ids = [row["id"] for row in con.execute("SELECT id FROM users WHERE deactivated_at IS NULL ORDER BY id")]
        return [self._person(user_id) for user_id in ids]

    def people(self) -> tuple[list[dict], list[dict]]:
        """Todas as linhas de `users` com o setor, e os setores, para o cadastro (porta 3)."""
        with self._session() as con:
            rows = [
                dict(row)
                for row in con.execute(
                    f"""
                    SELECT u.id, u.email, u.name, u.role, u.monthly_limit_tokens, u.deactivated_at,
                           u.job_title, u.avatar_color, u.avatar_image, u.avatar_image_at, s.slug AS sector_slug, s.name AS sector_name,
                           {self.pending_sql}
                    FROM users u
                    LEFT JOIN sectors s ON s.id = u.sector_id
                    """
                )
            ]
            sectors = [dict(row) for row in con.execute("SELECT id, slug, name FROM sectors")]
        return rows, sectors

    def create_person(
        self,
        *,
        name: str,
        email: str,
        role: str,
        sector_slug: str | None,
        password_hash: str | None,
        job_title: str | None = None,
    ) -> dict | None:
        """Grava a pessoa com limite `NULL` (AD-009); `None` se o e-mail já é de alguém, sem diferenciar maiúsculas.

        Um gestor ativo por setor (porta 4 da R3c): a checagem e a escrita na mesma transação travada;
        o setor que já tem gestor ativo levanta `MudancaRecusada` com a frase da porta 4.
        """
        with self.immediate() as con:
            taken = con.execute("SELECT 1 FROM users WHERE lower(email) = lower(?)", (email,)).fetchone()
            if taken is not None:
                return None
            sector_id = None
            if sector_slug is not None:
                sector = con.execute("SELECT id, name FROM sectors WHERE slug = ?", (sector_slug,)).fetchone()
                sector_id = sector["id"]
                if role == "gestor":
                    gestor = con.execute(
                        """
                        SELECT name FROM users
                        WHERE role = 'gestor' AND deactivated_at IS NULL AND sector_id = ?
                        ORDER BY id LIMIT 1
                        """,
                        (sector_id,),
                    ).fetchone()
                    if gestor is not None:
                        raise MudancaRecusada(ja_tem_gestor(sector["name"], gestor["name"]), "perfil")
            user_id = con.execute(
                "INSERT INTO users (email, name, role, sector_id, password_hash, job_title) VALUES (?, ?, ?, ?, ?, ?)",
                (email, name, role, sector_id, password_hash, job_title),
            ).lastrowid
        return self._person(user_id)

    def set_avatar_image(self, user_id: int, extensao: str | None) -> dict:
        """A imagem do avatar (porta 7): a extensão conferida e a hora, ou nulas para voltar ao desenho."""
        gravada_em = None if extensao is None else datetime.now().astimezone().isoformat(timespec="microseconds")
        with self._session() as con:
            con.execute("UPDATE users SET avatar_image = ?, avatar_image_at = ? WHERE id = ?", (extensao, gravada_em, user_id))
        return self._person(user_id)

    def set_avatar_color(self, user_id: int, cor: str) -> dict:
        """A cor do avatar que a pessoa escolheu (critério 22); devolve a pessoa com a cor nova."""
        with self._session() as con:
            con.execute("UPDATE users SET avatar_color = ? WHERE id = ?", (cor, user_id))
        return self._person(user_id)

    # Colunas que a edição da pessoa troca (porta 6); perfil e setor passam por `decidir` (R3c, porta 8).
    _EDITAVEIS = {"nome": "name", "cargo": "job_title"}

    def update_person(
        self, email: str, changes: dict, mudanca: dict | None = None, *, month_key: str | None = None
    ) -> tuple[dict | None, Decisao | None]:
        """Troca `nome` e `cargo` e aplica a mudança de setor e de perfil numa transação só (portas 3, 4 e 8).

        `(None, None)` se o e-mail não existe. A desativada edita nome e cargo. Uma mudança recusada
        levanta `MudancaRecusada` antes de qualquer escrita: nada do pedido é gravado (critério 29).
        """
        month = month_key or _month_now()
        with self.immediate() as con:
            row = con.execute("SELECT id FROM users WHERE lower(email) = lower(?)", (email.strip(),)).fetchone()
            if row is None:
                return None, None
            decisao = None
            if mudanca:
                # A checagem e a escrita na mesma transação, com o banco travado para escrita (porta 4).
                decisao = _decidir(con, row["id"], mudanca, month)
                if not decisao.permitida:
                    raise MudancaRecusada(decisao.recusa["detail"], decisao.recusa["campo"])
            for campo, valor in changes.items():
                con.execute(f"UPDATE users SET {self._EDITAVEIS[campo]} = ? WHERE id = ?", (valor, row["id"]))
            if decisao is not None and decisao.mudou:
                con.execute(
                    "UPDATE users SET role = ?, sector_id = ? WHERE id = ?",
                    (decisao.perfil, decisao.sector_id, row["id"]),
                )
                if decisao.zera_limite:
                    # Porta 3: limite a nulo e o bônus do mês e dos meses seguintes apagado (AD-079); o de mês
                    # passado fica. Eventos, turnos e conversas não mudam.
                    con.execute("UPDATE users SET monthly_limit_tokens = NULL WHERE id = ?", (row["id"],))
                    con.execute(
                        "DELETE FROM user_month_bonuses WHERE user_id = ? AND month_key >= ?",
                        (row["id"], month),
                    )
        return self._person(row["id"]), decisao

    def preview_change(self, email: str, mudanca: dict, *, month_key: str | None = None) -> Decisao | None:
        """A prévia da porta 2: a mesma decisão de `update_person`, sem gravar nada. `None` se o e-mail não existe."""
        month = month_key or _month_now()
        with self._session() as con:
            row = con.execute("SELECT id FROM users WHERE lower(email) = lower(?)", (email.strip(),)).fetchone()
            if row is None:
                return None
            return _decidir(con, row["id"], mudanca, month)

    def deactivate_person(self, email: str, *, month_key: str | None = None) -> tuple[dict | None, int]:
        """Desativa numa transação só (porta 2): `deactivated_at`, limite `NULL` e as sessões apagadas.

        Devolve a pessoa e os tokens que voltaram para a reserva do mês: o limite base mais o bônus
        do mês, ou 0 se não havia limite ou se ela já estava desativada. `(None, 0)` se o e-mail não existe.
        """
        month = month_key or _month_now()
        with self.immediate() as con:
            row = con.execute(
                "SELECT id, monthly_limit_tokens, deactivated_at FROM users WHERE lower(email) = lower(?)",
                (email.strip(),),
            ).fetchone()
            if row is None:
                return None, 0
            returned = 0
            if row["deactivated_at"] is None:
                if row["monthly_limit_tokens"] is not None:
                    bonus = con.execute(
                        """
                        SELECT COALESCE(SUM(tokens), 0) AS tokens
                        FROM user_month_bonuses
                        WHERE user_id = ? AND month_key = ?
                        """,
                        (row["id"], month),
                    ).fetchone()["tokens"]
                    returned = int(row["monthly_limit_tokens"]) + int(bonus)
                con.execute(
                    """
                    UPDATE users SET deactivated_at = ?, monthly_limit_tokens = NULL
                    WHERE id = ? AND deactivated_at IS NULL
                    """,
                    (datetime.now().astimezone().isoformat(timespec="seconds"), row["id"]),
                )
                con.execute("DELETE FROM sessions WHERE user_id = ? OR origin_user_id = ?", (row["id"], row["id"]))
        return self._person(row["id"]), returned

    def _person(self, user_id: int) -> dict | None:
        with self._session() as con:
            row = con.execute(
                f"""
                SELECT u.id, u.email, u.name, u.role, u.sector_id,
                       u.monthly_limit_tokens, u.deactivated_at, u.job_title, u.avatar_color, u.avatar_image, u.avatar_image_at,
                       s.slug AS sector_slug, s.name AS sector_name, {self.pending_sql}
                FROM users u
                LEFT JOIN sectors s ON s.id = u.sector_id
                WHERE u.id = ?
                """,
                (user_id,),
            ).fetchone()
        return dict(row) if row else None

    def sector_by_slug(self, slug: str) -> dict | None:
        with self._session() as con:
            row = con.execute(
                "SELECT id, slug, name, monthly_cap_tokens FROM sectors WHERE slug = ?",
                (slug,),
            ).fetchone()
            found = dict(row) if row else None
        return found

    def add_event(
        self,
        *,
        user_id: int,
        sector_id: int | None,
        event_type: str,
        route: str | None = None,
        route_reason: str | None = None,
        model_id: str | None = None,
        prompt_tokens: int = 0,
        completion_tokens: int = 0,
        cost_usd: float = 0.0,
        at: datetime | None = None,
    ) -> None:
        moment = datetime.now().astimezone() if at is None else at.astimezone()
        total = prompt_tokens + completion_tokens
        with self._session() as con:
            con.execute(
                """
                INSERT INTO usage_events (
                    created_at, month_key, user_id, sector_id, event_type, route,
                    route_reason, model_id, prompt_tokens, completion_tokens,
                    total_tokens, cost_usd
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    moment.isoformat(timespec="seconds"),
                    moment.strftime("%Y-%m"),
                    user_id,
                    sector_id,
                    event_type,
                    route,
                    route_reason,
                    model_id,
                    prompt_tokens,
                    completion_tokens,
                    total,
                    cost_usd,
                ),
            )

    def set_cap(self, sector_id: int, tokens: int, *, month_key: str | None = None) -> dict:
        month = month_key or _month_now()
        with self.immediate() as con:
            people, user_bonus, sector_bonus = _distribution(con, sector_id)
            months = _months_touched(month, user_bonus, sector_bonus)
            assert_cap_fits(
                tokens,
                base_distributed(row["monthly_limit_tokens"] for row in people),
                [
                    (
                        month_distributed(_pairs(people, user_bonus, item)),
                        sector_bonus.get(item, 0),
                    )
                    for item in months
                ],
            )
            con.execute(
                "UPDATE sectors SET monthly_cap_tokens = ? WHERE id = ?",
                (tokens, sector_id),
            )
            return _sector_summary(con, sector_id, month)

    def set_limit(self, user_id: int, tokens: int | None, *, month_key: str | None = None) -> dict:
        month = month_key or _month_now()
        with self.immediate() as con:
            target = con.execute(
                """
                SELECT id, email, role, sector_id, monthly_limit_tokens
                FROM users WHERE id = ?
                """,
                (user_id,),
            ).fetchone()
            if target is None:
                raise LookupError(user_id)
            if target["role"] == "admin" or target["sector_id"] is None:
                raise LimitRejected("O administrador não tem limite neste setor.")
            sector_id = target["sector_id"]
            cap = con.execute(
                "SELECT monthly_cap_tokens FROM sectors WHERE id = ?",
                (sector_id,),
            ).fetchone()["monthly_cap_tokens"]
            people, user_bonus, sector_bonus = _distribution(con, sector_id)
            others = [row for row in people if row["id"] != user_id]
            months = _months_touched(month, user_bonus, sector_bonus)
            own_bonus = {
                key[1]: amount
                for key, amount in user_bonus.items()
                if key[0] == user_id
            }
            assert_limit_fits(
                tokens,
                cap,
                base_distributed(row["monthly_limit_tokens"] for row in others),
                [
                    (
                        month_distributed(_pairs(others, user_bonus, item)),
                        own_bonus.get(item, 0),
                        sector_bonus.get(item, 0),
                    )
                    for item in months
                ],
            )
            con.execute(
                "UPDATE users SET monthly_limit_tokens = ? WHERE id = ?",
                (tokens, user_id),
            )
            summary = _sector_summary(con, sector_id, month)
            return {
                "email": target["email"],
                "monthly_limit_tokens": tokens,
                "effective_limit_tokens": effective(tokens, own_bonus.get(month, 0)),
                "sector": summary,
            }

    def add_user_bonus(self, user_id: int, tokens: int, month_key: str) -> dict:
        if tokens <= 0:
            raise LimitRejected("Informe um bônus maior que zero.")
        with self.immediate() as con:
            target = con.execute(
                """
                SELECT id, email, role, sector_id, monthly_limit_tokens
                FROM users WHERE id = ?
                """,
                (user_id,),
            ).fetchone()
            if target is None:
                raise LookupError(user_id)
            if target["role"] == "admin" or target["sector_id"] is None:
                raise LimitRejected("O administrador não tem limite neste setor.")
            sector_id = target["sector_id"]
            cap = con.execute(
                "SELECT monthly_cap_tokens FROM sectors WHERE id = ?",
                (sector_id,),
            ).fetchone()["monthly_cap_tokens"]
            if cap is None:
                raise LimitRejected(NO_CAP)
            if target["monthly_limit_tokens"] is None:
                raise LimitRejected("Esta pessoa ainda não tem limite definido.")
            people, user_bonus, sector_bonus = _distribution(con, sector_id)
            room = effective(cap, sector_bonus.get(month_key, 0))
            reserve = room - month_distributed(_pairs(people, user_bonus, month_key))
            if tokens > reserve:
                raise LimitRejected(f"A reserva do setor é {reserve}.")
            con.execute(
                """
                INSERT INTO user_month_bonuses (user_id, sector_id, month_key, tokens, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    user_id,
                    sector_id,
                    month_key,
                    tokens,
                    datetime.now().astimezone().isoformat(timespec="seconds"),
                ),
            )
            own = con.execute(
                """
                SELECT COALESCE(SUM(tokens), 0) AS tokens
                FROM user_month_bonuses
                WHERE user_id = ? AND month_key = ? AND sector_id = ?
                """,
                (user_id, month_key, sector_id),
            ).fetchone()["tokens"]
            return {
                "email": target["email"],
                "tokens": tokens,
                "month": month_key,
                "effective_limit_tokens": effective(target["monthly_limit_tokens"], own),
                "sector": _sector_summary(con, sector_id, month_key),
            }

    def add_sector_bonus(self, sector_id: int, tokens: int, month_key: str) -> dict:
        if tokens <= 0:
            raise LimitRejected("Informe um bônus maior que zero.")
        with self.immediate() as con:
            cap = con.execute(
                "SELECT monthly_cap_tokens FROM sectors WHERE id = ?",
                (sector_id,),
            ).fetchone()
            if cap is None:
                raise LookupError(sector_id)
            if cap["monthly_cap_tokens"] is None:
                raise LimitRejected(NO_CAP)
            con.execute(
                """
                INSERT INTO sector_month_bonuses (sector_id, month_key, tokens, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (
                    sector_id,
                    month_key,
                    tokens,
                    datetime.now().astimezone().isoformat(timespec="seconds"),
                ),
            )
            summary = _sector_summary(con, sector_id, month_key)
            summary["month"] = month_key
            summary["tokens"] = tokens
            return summary

    def account(self, user_id: int, month_key: str | None = None) -> dict:
        month = month_key or _month_now()
        with self._session() as con:
            row = con.execute(
                """
                SELECT u.role, u.monthly_limit_tokens AS base_limit, u.sector_id,
                       s.monthly_cap_tokens AS base_cap
                FROM users u
                LEFT JOIN sectors s ON s.id = u.sector_id
                WHERE u.id = ?
                """,
                (user_id,),
            ).fetchone()
            # Só o bônus dado pelo setor em que a pessoa está (AD-079).
            user_bonus = con.execute(
                """
                SELECT COALESCE(SUM(tokens), 0) AS tokens
                FROM user_month_bonuses
                WHERE user_id = ? AND month_key = ? AND sector_id IS ?
                """,
                (user_id, month, row["sector_id"]),
            ).fetchone()["tokens"]
            sector_bonus = 0
            if row["sector_id"] is not None:
                sector_bonus = con.execute(
                    """
                    SELECT COALESCE(SUM(tokens), 0) AS tokens
                    FROM sector_month_bonuses
                    WHERE sector_id = ? AND month_key = ?
                    """,
                    (row["sector_id"], month),
                ).fetchone()["tokens"]
            spent = con.execute(
                """
                SELECT COALESCE(SUM(total_tokens), 0) AS spent
                FROM usage_events
                WHERE user_id = ? AND month_key = ? AND event_type = 'turn' AND route = 'forte'
                """,
                (user_id, month),
            ).fetchone()["spent"]
        return {
            "cap": effective(row["base_cap"], sector_bonus),
            "limit": effective(row["base_limit"], user_bonus),
            "spent": int(spent),
            "role": row["role"],
        }

    def month_turns(self, user_id: int, month_key: str | None = None) -> list[dict]:
        """Os eventos `turn` da pessoa no mês, sem texto: a base do total do mês no chat."""
        month = month_key or _month_now()
        with self._session() as con:
            return [
                dict(row)
                for row in con.execute(
                    """
                    SELECT event_type, route, prompt_tokens, completion_tokens, total_tokens, cost_usd
                    FROM usage_events
                    WHERE user_id = ? AND month_key = ? AND event_type = 'turn'
                    """,
                    (user_id, month),
                )
            ]

    def number_route_models(self) -> dict[str, int]:
        """Turnos da rota de número no registro inteiro, por modelo que respondeu (indicador de proteção)."""
        with self._session() as con:
            return {
                row["model_id"] or "": int(row["turns"])
                for row in con.execute(
                    """
                    SELECT model_id, COUNT(*) AS turns
                    FROM usage_events
                    WHERE event_type = 'turn' AND route = 'numero'
                    GROUP BY model_id
                    """
                )
            }

    def snapshot(self, month_key: str) -> dict:
        with self._session() as con:
            sectors = [
                dict(row)
                for row in con.execute(
                    "SELECT id, slug, name, monthly_cap_tokens FROM sectors"
                )
            ]
            users = [
                dict(row)
                for row in con.execute(
                    """
                    SELECT id, email, name, role, sector_id, monthly_limit_tokens, deactivated_at,
                           job_title, avatar_color, avatar_image, avatar_image_at
                    FROM users
                    """
                )
            ]
            events = [
                dict(row)
                for row in con.execute(
                    """
                    SELECT e.id, e.created_at, e.user_id, e.sector_id, e.event_type,
                           e.route, e.route_reason, e.model_id, e.prompt_tokens,
                           e.completion_tokens, e.total_tokens, e.cost_usd,
                           u.name AS user_name, u.email AS user_email,
                           u.avatar_color AS user_avatar_color, u.avatar_image AS user_avatar_image,
                           u.avatar_image_at AS user_avatar_image_at, s.name AS sector_name
                    FROM usage_events e
                    JOIN users u ON u.id = e.user_id
                    LEFT JOIN sectors s ON s.id = e.sector_id
                    WHERE e.month_key = ?
                    """,
                    (month_key,),
                )
            ]
            # Só o bônus dado pelo setor em que a pessoa está, como `_distribution` conta (AD-079).
            user_bonus = {
                row["user_id"]: int(row["tokens"])
                for row in con.execute(
                    """
                    SELECT b.user_id, SUM(b.tokens) AS tokens
                    FROM user_month_bonuses b
                    JOIN users u ON u.id = b.user_id AND u.sector_id = b.sector_id
                    WHERE b.month_key = ?
                    GROUP BY b.user_id
                    """,
                    (month_key,),
                )
            }
            sector_bonus = {
                row["sector_id"]: int(row["tokens"])
                for row in con.execute(
                    """
                    SELECT sector_id, SUM(tokens) AS tokens
                    FROM sector_month_bonuses
                    WHERE month_key = ?
                    GROUP BY sector_id
                    """,
                    (month_key,),
                )
            }
        for user in users:
            user["bonus_tokens"] = user_bonus.get(user["id"], 0)
        for sector in sectors:
            sector["bonus_tokens"] = sector_bonus.get(sector["id"], 0)
        return {"sectors": sectors, "users": users, "events": events}

    # ------------------------------------------------------------ conversas (door 1)

    def create_conversation(self, user_id: int, sector_id: int | None, author_role: str | None = None) -> int:
        """A conversa nasce com o setor e o perfil da pessoa naquele momento (porta 1 da R3c).

        Sem `author_role`, vale o perfil atual da dona, pela mesma regra do preenchimento da subida.
        """
        now = _stamp()
        with self._session() as con:
            cur = con.execute(
                """
                INSERT INTO conversations (user_id, sector_id, author_role, title, created_at, updated_at)
                VALUES (?, ?, COALESCE(?, CASE (SELECT role FROM users WHERE id = ?) WHEN 'gestor' THEN 'gestor'
                                                ELSE 'colaborador' END), ?, ?, ?)
                """,
                (user_id, sector_id, author_role, user_id, NEW_TITLE, now, now),
            )
            return int(cur.lastrowid)

    def conversations(self, user_id: int) -> list[dict]:
        with self._session() as con:
            return [
                dict(row)
                for row in con.execute(
                    """
                    SELECT conversations.id, title, updated_at, conversations.sector_id, author_role,
                           s.name AS sector_name,
                           (SELECT COALESCE(SUM(e.total_tokens), 0)
                              FROM turns t JOIN usage_events e ON e.id = t.usage_event_id
                             WHERE t.conversation_id = conversations.id) AS tokens_total,
                           (SELECT t.question FROM turns t
                             WHERE t.conversation_id = conversations.id
                             ORDER BY t.id LIMIT 1) AS first_question
                    FROM conversations
                    LEFT JOIN sectors s ON s.id = conversations.sector_id
                    WHERE user_id = ?
                      AND EXISTS (SELECT 1 FROM turns WHERE turns.conversation_id = conversations.id)
                    ORDER BY updated_at DESC, conversations.id DESC
                    """,
                    (user_id,),
                )
            ]

    def search_turns(self, user_id: int) -> list[dict]:
        """Os turnos das conversas da pessoa, com o título e o `updated_at` da conversa; só leitura (pesquisa).

        O texto de dentro do PDF não sai daqui: a pesquisa não o procura (critério 1).
        """
        with self._session() as con:
            return [
                dict(row)
                for row in con.execute(
                    """
                    SELECT c.id AS conversation_id, c.title, c.updated_at,
                           t.id AS turn_id, t.question, t.attachment_name, t.answer
                    FROM conversations c
                    JOIN turns t ON t.conversation_id = c.id
                    WHERE c.user_id = ?
                    ORDER BY c.id, t.id
                    """,
                    (user_id,),
                )
            ]

    def team(self, sector_id: int | None, viewer_id: int) -> tuple[list[dict], list[dict]]:
        """As conversas que o gestor lê (porta 1 da R3c) e as pessoas da lista.

        Conversas: nascidas no setor, escritas por quem era colaborador, que não são do gestor e têm turno.
        Pessoas: os colaboradores do setor hoje e quem tem conversa legível nele, por nome e e-mail, com o
        perfil e o setor atuais para a `situacao`.
        """
        with self._session() as con:
            conversations = [
                dict(row)
                for row in con.execute(
                    f"""
                    SELECT c.id, c.user_id, c.title, c.updated_at
                    FROM conversations c
                    WHERE {_READABLE}
                      AND EXISTS (SELECT 1 FROM turns WHERE turns.conversation_id = c.id)
                    ORDER BY c.updated_at DESC, c.id DESC
                    """,
                    (sector_id, viewer_id),
                )
            ]
            authors = sorted({row["user_id"] for row in conversations})
            marks = ",".join("?" for _ in authors) or "NULL"
            people = [
                dict(row)
                for row in con.execute(
                    f"""
                    SELECT id, email, name, role, sector_id, deactivated_at, job_title, avatar_color,
                           avatar_image, avatar_image_at FROM users
                    WHERE (role = 'colaborador' AND sector_id = ?) OR id IN ({marks})
                    ORDER BY name, email
                    """,
                    (sector_id, *authors),
                )
            ]
        return people, conversations

    def team_author(self, conversation_id: int, sector_id: int | None, viewer_id: int) -> dict | None:
        """Quem escreveu a conversa, se o gestor a lê pela porta 1 da R3c; senão `None`."""
        with self._session() as con:
            row = con.execute(
                f"""
                SELECT u.email, u.name
                FROM conversations c
                JOIN users u ON u.id = c.user_id
                WHERE c.id = ? AND {_READABLE}
                """,
                (conversation_id, sector_id, viewer_id),
            ).fetchone()
        return dict(row) if row else None

    def conversation(self, conversation_id: int) -> dict | None:
        with self._session() as con:
            row = con.execute(
                """
                SELECT c.id, c.user_id, c.sector_id, c.author_role, c.title, c.updated_at, s.name AS sector_name
                FROM conversations c LEFT JOIN sectors s ON s.id = c.sector_id
                WHERE c.id = ?
                """,
                (conversation_id,),
            ).fetchone()
        return dict(row) if row else None

    def turns(self, conversation_id: int) -> list[dict]:
        with self._session() as con:
            return [
                dict(row)
                for row in con.execute(
                    """
                    SELECT t.id, t.created_at, t.question, t.attachment_name,
                           t.attachment_text, t.answer, e.route, e.route_reason,
                           e.model_id, e.prompt_tokens, e.completion_tokens,
                           e.total_tokens, e.cost_usd
                    FROM turns t
                    JOIN usage_events e ON e.id = t.usage_event_id
                    WHERE t.conversation_id = ?
                    ORDER BY t.id
                    """,
                    (conversation_id,),
                )
            ]

    def add_attachment(self, conversation_id: int, name: str, text: str) -> int:
        # Um anexo por pergunta: o que esperava e não foi usado sai.
        with self._session() as con:
            con.execute("DELETE FROM attachments WHERE conversation_id = ?", (conversation_id,))
            cur = con.execute(
                "INSERT INTO attachments (conversation_id, name, text, created_at) VALUES (?, ?, ?, ?)",
                (conversation_id, name, text, _stamp()),
            )
            return int(cur.lastrowid)

    def attachment(self, conversation_id: int, attachment_id: int) -> dict | None:
        with self._session() as con:
            row = con.execute(
                "SELECT id, name, text FROM attachments WHERE id = ? AND conversation_id = ?",
                (attachment_id, conversation_id),
            ).fetchone()
        return dict(row) if row else None

    def add_turn(
        self,
        *,
        conversation_id: int,
        user_id: int,
        sector_id: int | None,
        question: str,
        attachment: dict | None,
        answer: str,
        route: str,
        route_reason: str,
        model_id: str,
        prompt_tokens: int,
        completion_tokens: int,
        cost_usd: float,
    ) -> dict:
        """Grava o evento sem texto e o turno com o texto na mesma transação: os dois ou nenhum."""
        moment = datetime.now().astimezone()
        stamp = moment.isoformat(timespec="seconds")
        with self.immediate() as con:
            event = con.execute(
                """
                INSERT INTO usage_events (
                    created_at, month_key, user_id, sector_id, event_type, route,
                    route_reason, model_id, prompt_tokens, completion_tokens,
                    total_tokens, cost_usd
                ) VALUES (?, ?, ?, ?, 'turn', ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    stamp,
                    moment.strftime("%Y-%m"),
                    user_id,
                    sector_id,
                    route,
                    route_reason,
                    model_id,
                    prompt_tokens,
                    completion_tokens,
                    prompt_tokens + completion_tokens,
                    cost_usd,
                ),
            ).lastrowid
            first = con.execute(
                "SELECT COUNT(*) AS n FROM turns WHERE conversation_id = ?", (conversation_id,)
            ).fetchone()["n"] == 0
            turn = con.execute(
                """
                INSERT INTO turns (
                    conversation_id, created_at, question, attachment_name,
                    attachment_text, answer, usage_event_id
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    conversation_id,
                    stamp,
                    question,
                    attachment["name"] if attachment else None,
                    attachment["text"] if attachment else None,
                    answer,
                    event,
                ),
            ).lastrowid
            if attachment:
                con.execute("DELETE FROM attachments WHERE id = ?", (attachment["id"],))
            if first:
                con.execute(
                    "UPDATE conversations SET title = ?, updated_at = ? WHERE id = ?",
                    (conversation_title(question, attachment), stamp, conversation_id),
                )
            else:
                con.execute(
                    "UPDATE conversations SET updated_at = ? WHERE id = ?",
                    (stamp, conversation_id),
                )
            row = con.execute(
                """
                SELECT t.id, t.created_at, t.question, t.attachment_name,
                       t.attachment_text, t.answer, e.route, e.route_reason,
                       e.model_id, e.prompt_tokens, e.completion_tokens,
                       e.total_tokens, e.cost_usd
                FROM turns t JOIN usage_events e ON e.id = t.usage_event_id
                WHERE t.id = ?
                """,
                (turn,),
            ).fetchone()
            return dict(row)

    # ------------------------------------------------------------ séries no tempo (R3b, porta 9)

    def snapshot_between(self, first_month: str | None, last_month: str) -> dict:
        """Setores, pessoas e os eventos de `first_month` a `last_month` (`None`: desde o primeiro), sem texto.

        O mesmo formato de `snapshot`, para o recorte de `usage.scope_snapshot` valer igual.
        """
        with self._session() as con:
            sectors = [dict(row) for row in con.execute("SELECT id, slug, name, monthly_cap_tokens FROM sectors")]
            users = [
                dict(row)
                for row in con.execute(
                    "SELECT id, email, name, role, sector_id, monthly_limit_tokens, deactivated_at FROM users"
                )
            ]
            events = [
                dict(row)
                for row in con.execute(
                    """
                    SELECT e.id, e.created_at, e.month_key, e.user_id, e.sector_id, e.event_type,
                           e.route, e.route_reason, e.model_id, e.prompt_tokens,
                           e.completion_tokens, e.total_tokens, e.cost_usd,
                           u.name AS user_name, u.email AS user_email,
                           s.name AS sector_name
                    FROM usage_events e
                    JOIN users u ON u.id = e.user_id
                    LEFT JOIN sectors s ON s.id = e.sector_id
                    WHERE (? IS NULL OR e.month_key >= ?) AND e.month_key <= ?
                    """,
                    (first_month, first_month, last_month),
                )
            ]
        return {"sectors": sectors, "users": users, "events": events}


# Critério 14: pendente é quem está ativo e não tem rastro nenhum: nunca entrou com senha, não tem evento
# no registro e não tem sessão aberta por senha. A sessão do atalho (`origin_user_id` não nulo) não conta.
_PENDING = """(u.deactivated_at IS NULL
    AND u.first_login_at IS NULL
    AND NOT EXISTS (SELECT 1 FROM usage_events e WHERE e.user_id = u.id)
    AND NOT EXISTS (SELECT 1 FROM sessions x WHERE x.user_id = u.id AND x.origin_user_id IS NULL)) AS pending"""

# No exemplo, entrar não muda o cadastro: a marca sai só dos dados gerados, sem olhar sessão (AD-069).
PENDING_SEM_SESSAO = """(u.deactivated_at IS NULL
    AND u.first_login_at IS NULL
    AND NOT EXISTS (SELECT 1 FROM usage_events e WHERE e.user_id = u.id)) AS pending"""

# Porta 1 da R3c: o gestor lê a conversa que nasceu no setor dele, escrita por quem era colaborador,
# e que não é dele. Parâmetros: o setor do gestor e o id dele.
_READABLE = "c.sector_id = ? AND c.author_role = 'colaborador' AND c.user_id != ?"

NEW_TITLE = "Nova conversa"
TITLE_LENGTH = 60


def conversation_title(question: str, attachment: dict | None) -> str:
    text = " ".join((question or "").split())
    if not text and attachment:
        text = attachment["name"]
    return text[:TITLE_LENGTH] or NEW_TITLE


def _decidir(con, user_id: int, mudanca: dict, month: str) -> Decisao:
    """Lê o estado que `mudanca.decidir` precisa, dentro da conexão de quem chama."""
    pessoa = dict(
        con.execute(
            """
            SELECT u.id, u.name, u.role, u.sector_id, u.monthly_limit_tokens, u.deactivated_at,
                   s.name AS sector_name
            FROM users u LEFT JOIN sectors s ON s.id = u.sector_id
            WHERE u.id = ?
            """,
            (user_id,),
        ).fetchone()
    )
    setores = {row["slug"]: {"id": row["id"], "name": row["name"]} for row in con.execute("SELECT id, slug, name FROM sectors")}
    gestor_de = {
        row["sector_id"]: {"id": row["id"], "name": row["name"]}
        for row in con.execute(
            """
            SELECT id, name, sector_id FROM users
            WHERE role = 'gestor' AND deactivated_at IS NULL AND sector_id IS NOT NULL
            ORDER BY id
            """
        )
    }
    # O bônus do mês e o dos meses seguintes, dados pelo setor em que a pessoa está (AD-079).
    bonus, futuro = con.execute(
        """
        SELECT COALESCE(SUM(CASE WHEN month_key = ? THEN tokens END), 0),
               COALESCE(SUM(CASE WHEN month_key > ? THEN tokens END), 0)
        FROM user_month_bonuses WHERE user_id = ? AND sector_id IS ?
        """,
        (month, month, user_id, pessoa["sector_id"]),
    ).fetchone()
    admins = con.execute("SELECT COUNT(*) AS n FROM users WHERE role = 'admin' AND deactivated_at IS NULL").fetchone()["n"]
    return decidir(
        pessoa,
        mudanca,
        setores=setores,
        gestor_de=gestor_de,
        bonus_mes=int(bonus),
        admins_ativos=int(admins),
        bonus_futuro=int(futuro),
    )


def _stamp() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _month_now() -> str:
    return datetime.now().astimezone().strftime("%Y-%m")


def _ensure_column(con, table: str, column: str, ddl: str) -> None:
    names = {row[1] for row in con.execute(f"PRAGMA table_info({table})")}
    if column not in names:
        con.execute(f"ALTER TABLE {table} ADD COLUMN {ddl}")


def _distribution(con, sector_id: int):
    people = con.execute(
        """
        SELECT id, monthly_limit_tokens
        FROM users
        WHERE sector_id = ? AND role != 'admin'
        """,
        (sector_id,),
    ).fetchall()
    user_bonus = {
        (row["user_id"], row["month_key"]): int(row["tokens"])
        for row in con.execute(
            """
            SELECT user_id, month_key, SUM(tokens) AS tokens
            FROM user_month_bonuses
            WHERE sector_id = ?
            GROUP BY user_id, month_key
            """,
            (sector_id,),
        )
    }
    sector_bonus = {
        row["month_key"]: int(row["tokens"])
        for row in con.execute(
            """
            SELECT month_key, SUM(tokens) AS tokens
            FROM sector_month_bonuses
            WHERE sector_id = ?
            GROUP BY month_key
            """,
            (sector_id,),
        )
    }
    return people, user_bonus, sector_bonus


def _pairs(people, user_bonus, month: str):
    return [
        (row["monthly_limit_tokens"], user_bonus.get((row["id"], month), 0))
        for row in people
    ]


def _months_touched(month: str, user_bonus, sector_bonus) -> set[str]:
    months = {month}
    months.update(key[1] for key in user_bonus)
    months.update(sector_bonus)
    return months


def _sector_summary(con, sector_id: int, month: str) -> dict:
    cap = con.execute(
        "SELECT monthly_cap_tokens FROM sectors WHERE id = ?",
        (sector_id,),
    ).fetchone()["monthly_cap_tokens"]
    people, user_bonus, sector_bonus = _distribution(con, sector_id)
    bonus = sector_bonus.get(month, 0)
    room = effective(cap, bonus)
    distributed = month_distributed(_pairs(people, user_bonus, month))
    return {
        "monthly_cap_tokens": cap,
        "effective_cap_tokens": room,
        "distributed_tokens": distributed,
        "reserve_tokens": None if room is None else room - distributed,
    }


_SCHEMA = """
CREATE TABLE IF NOT EXISTS sectors (
    id INTEGER PRIMARY KEY,
    slug TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    monthly_cap_tokens INTEGER CHECK (monthly_cap_tokens IS NULL OR monthly_cap_tokens >= 0)
);
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('admin', 'gestor', 'colaborador')),
    sector_id INTEGER REFERENCES sectors(id),
    monthly_limit_tokens INTEGER CHECK (monthly_limit_tokens IS NULL OR monthly_limit_tokens >= 0),
    deactivated_at TEXT
);
CREATE TABLE IF NOT EXISTS usage_events (
    id INTEGER PRIMARY KEY,
    created_at TEXT NOT NULL,
    month_key TEXT NOT NULL,
    user_id INTEGER NOT NULL REFERENCES users(id),
    sector_id INTEGER REFERENCES sectors(id),
    event_type TEXT NOT NULL CHECK (event_type IN ('turn', 'access_denied', 'attachment_rejected', 'blocked_by_limit')),
    route TEXT CHECK (route IS NULL OR route IN ('numero', 'simples', 'forte')),
    route_reason TEXT,
    model_id TEXT,
    prompt_tokens INTEGER,
    completion_tokens INTEGER,
    total_tokens INTEGER,
    cost_usd REAL
);
CREATE TABLE IF NOT EXISTS sector_month_bonuses (
    id INTEGER PRIMARY KEY,
    sector_id INTEGER NOT NULL REFERENCES sectors(id),
    month_key TEXT NOT NULL,
    tokens INTEGER NOT NULL CHECK (tokens > 0),
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS user_month_bonuses (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    sector_id INTEGER NOT NULL REFERENCES sectors(id),
    month_key TEXT NOT NULL,
    tokens INTEGER NOT NULL CHECK (tokens > 0),
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS sessions (
    token_hash TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    created_at TEXT NOT NULL,
    expires_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS person_swaps (
    id INTEGER PRIMARY KEY,
    created_at TEXT NOT NULL,
    month_key TEXT NOT NULL,
    actor_user_id INTEGER NOT NULL,
    target_user_id INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS conversations (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    sector_id INTEGER REFERENCES sectors(id),
    title TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS turns (
    id INTEGER PRIMARY KEY,
    conversation_id INTEGER NOT NULL REFERENCES conversations(id),
    created_at TEXT NOT NULL,
    question TEXT NOT NULL,
    attachment_name TEXT,
    attachment_text TEXT,
    answer TEXT NOT NULL,
    usage_event_id INTEGER NOT NULL UNIQUE REFERENCES usage_events(id)
);
CREATE TABLE IF NOT EXISTS attachments (
    id INTEGER PRIMARY KEY,
    conversation_id INTEGER NOT NULL REFERENCES conversations(id),
    name TEXT NOT NULL,
    text TEXT NOT NULL,
    created_at TEXT NOT NULL
);
"""

_EVENTS_REBUILD = """
CREATE TABLE usage_events_next (
    id INTEGER PRIMARY KEY,
    created_at TEXT NOT NULL,
    month_key TEXT NOT NULL,
    user_id INTEGER NOT NULL REFERENCES users(id),
    sector_id INTEGER REFERENCES sectors(id),
    event_type TEXT NOT NULL CHECK (event_type IN ('turn', 'access_denied', 'attachment_rejected', 'blocked_by_limit')),
    route TEXT CHECK (route IS NULL OR route IN ('numero', 'simples', 'forte')),
    route_reason TEXT,
    model_id TEXT,
    prompt_tokens INTEGER,
    completion_tokens INTEGER,
    total_tokens INTEGER,
    cost_usd REAL
);
INSERT INTO usage_events_next (
    id, created_at, month_key, user_id, sector_id, event_type, route,
    route_reason, model_id, prompt_tokens, completion_tokens, total_tokens, cost_usd
)
SELECT
    id, created_at, month_key, user_id, sector_id, event_type, route,
    route_reason, model_id, prompt_tokens, completion_tokens, total_tokens, cost_usd
FROM usage_events;
DROP TABLE usage_events;
ALTER TABLE usage_events_next RENAME TO usage_events;
"""
