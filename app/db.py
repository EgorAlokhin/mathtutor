"""Database engine, session, and schema initialisation.

SQLite by default (zero-config); the SQLAlchemy layer keeps a later Postgres swap cheap.
A SQLite FTS5 virtual table backs the forum search, kept in sync with the ``forum_posts``
table by triggers created in ``init_db``.
"""
from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import settings

BASE_DIR = Path(__file__).resolve().parent.parent

_url = settings.database_url
if _url.startswith("sqlite:///") and not _url.startswith("sqlite:////"):
    # Resolve the relative path against the project root.
    rel = _url.removeprefix("sqlite:///")
    _url = f"sqlite:///{(BASE_DIR / rel)}"
    (BASE_DIR / rel).parent.mkdir(parents=True, exist_ok=True)

engine = create_engine(
    _url,
    echo=False,
    connect_args={"check_same_thread": False} if _url.startswith("sqlite") else {},
)

if _url.startswith("sqlite"):

    @event.listens_for(engine, "connect")
    def _sqlite_pragmas(dbapi_conn, _record):  # noqa: ANN001
        cur = dbapi_conn.cursor()
        cur.execute("PRAGMA journal_mode=WAL")
        cur.execute("PRAGMA foreign_keys=ON")
        cur.close()


SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def get_session() -> Iterator[Session]:
    """FastAPI dependency: a request-scoped DB session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# FTS5 table + triggers mirroring forum_posts(title, body). rowid == forum_posts.id.
_FTS_SETUP = [
    """
    CREATE VIRTUAL TABLE IF NOT EXISTS forum_fts
    USING fts5(title, body, content='forum_posts', content_rowid='id');
    """,
    """
    CREATE TRIGGER IF NOT EXISTS forum_ai AFTER INSERT ON forum_posts BEGIN
      INSERT INTO forum_fts(rowid, title, body) VALUES (new.id, new.title, new.body);
    END;
    """,
    """
    CREATE TRIGGER IF NOT EXISTS forum_ad AFTER DELETE ON forum_posts BEGIN
      INSERT INTO forum_fts(forum_fts, rowid, title, body) VALUES('delete', old.id, old.title, old.body);
    END;
    """,
    """
    CREATE TRIGGER IF NOT EXISTS forum_au AFTER UPDATE ON forum_posts BEGIN
      INSERT INTO forum_fts(forum_fts, rowid, title, body) VALUES('delete', old.id, old.title, old.body);
      INSERT INTO forum_fts(rowid, title, body) VALUES (new.id, new.title, new.body);
    END;
    """,
]


def init_db() -> None:
    """Create tables and (on SQLite) the FTS index. Idempotent."""
    import app.models  # noqa: F401  (register mappers)

    Base.metadata.create_all(engine)
    if _url.startswith("sqlite"):
        with engine.begin() as conn:
            for stmt in _FTS_SETUP:
                conn.execute(text(stmt))


def is_sqlite() -> bool:
    return _url.startswith("sqlite")
