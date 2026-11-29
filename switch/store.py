import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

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

    def init(self) -> None:
        with self._session() as con:
            con.executescript(
                """
                CREATE TABLE IF NOT EXISTS sectors (
                    id INTEGER PRIMARY KEY,
                    slug TEXT NOT NULL UNIQUE,
                    name TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY,
                    email TEXT NOT NULL UNIQUE,
                    name TEXT NOT NULL,
                    role TEXT NOT NULL CHECK (role IN ('admin', 'gestor', 'colaborador')),
                    sector_id INTEGER REFERENCES sectors(id)
                );
                CREATE TABLE IF NOT EXISTS usage_events (
                    id INTEGER PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    month_key TEXT NOT NULL,
                    user_id INTEGER NOT NULL REFERENCES users(id),
                    sector_id INTEGER REFERENCES sectors(id),
                    event_type TEXT NOT NULL CHECK (event_type IN ('turn', 'access_denied', 'attachment_rejected')),
                    route TEXT CHECK (route IS NULL OR route IN ('numero', 'simples', 'forte')),
                    route_reason TEXT,
                    model_id TEXT,
                    prompt_tokens INTEGER,
                    completion_tokens INTEGER,
                    total_tokens INTEGER,
                    cost_usd REAL
                );
                """
            )
            for slug, name in SECTORS:
                con.execute(
                    "INSERT OR IGNORE INTO sectors (slug, name) VALUES (?, ?)",
                    (slug, name),
                )
            for email, name, role, sector_slug in USERS:
                sector_id = None
                if sector_slug:
                    sector_id = con.execute(
                        "SELECT id FROM sectors WHERE slug = ?", (sector_slug,)
                    ).fetchone()["id"]
                con.execute(
                    "INSERT OR IGNORE INTO users (email, name, role, sector_id) VALUES (?, ?, ?, ?)",
                    (email, name, role, sector_id),
                )

    def user_by_email(self, email: str) -> dict | None:
        with self._session() as con:
            row = con.execute(
                """
                SELECT u.id, u.email, u.name, u.role, u.sector_id, s.slug AS sector_slug
                FROM users u
                LEFT JOIN sectors s ON s.id = u.sector_id
                WHERE lower(u.email) = lower(?)
                """,
                (email.strip(),),
            ).fetchone()
            found = dict(row) if row else None
        return found

    def sector_by_slug(self, slug: str) -> dict | None:
        with self._session() as con:
            row = con.execute(
                "SELECT id, slug, name FROM sectors WHERE slug = ?", (slug,)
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

    def snapshot(self, month_key: str) -> dict:
        with self._session() as con:
            sectors = [
                dict(row)
                for row in con.execute("SELECT id, slug, name FROM sectors")
            ]
            users = [
                dict(row)
                for row in con.execute(
                    "SELECT id, email, name, role, sector_id FROM users"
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
                           s.name AS sector_name
                    FROM usage_events e
                    JOIN users u ON u.id = e.user_id
                    LEFT JOIN sectors s ON s.id = e.sector_id
                    WHERE e.month_key = ?
                    """,
                    (month_key,),
                )
            ]
        return {"sectors": sectors, "users": users, "events": events}
