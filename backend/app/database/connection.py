from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings


def normalize_database_url(url: str) -> str:
    """Accept Neon/Heroku-style URLs and make them SQLAlchemy+psycopg2-safe."""
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://"):]
    if url.startswith("postgresql://"):
        url = "postgresql+psycopg2://" + url[len("postgresql://"):]
    if url.startswith("postgresql+psycopg2://"):
        parts = urlparse(url)
        # Some psycopg2/libpq builds reject Neon's channel_binding param;
        # sslmode=require still enforces TLS.
        query = [(k, v) for k, v in parse_qsl(parts.query) if k != "channel_binding"]
        url = urlunparse(parts._replace(query=urlencode(query)))
    return url


DATABASE_URL = normalize_database_url(settings.DATABASE_URL)

# Optional dedicated schema, e.g. DB_SCHEMA=cortexflow when sharing one
# Neon database with another app (avoids table-name collisions).
import re as _re
DB_SCHEMA = settings.DB_SCHEMA.strip() if DATABASE_URL.startswith("postgresql") else ""
if DB_SCHEMA and not _re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", DB_SCHEMA):
    raise ValueError(f"Invalid DB_SCHEMA: {DB_SCHEMA!r}")

if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    # Small pool: serverless functions are short-lived and Neon pools too.
    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,
        pool_recycle=300,
        pool_size=2,
        max_overflow=3,
        pool_timeout=10,
    )

if DB_SCHEMA:
    from sqlalchemy import event

    @event.listens_for(engine, "connect")
    def _set_search_path(dbapi_connection, _record):
        cursor = dbapi_connection.cursor()
        cursor.execute(f'SET search_path TO "{DB_SCHEMA}", public')
        cursor.close()


def ensure_schema():
    """Create the configured schema (idempotent, Postgres only)."""
    if DB_SCHEMA:
        from sqlalchemy import text
        with engine.begin() as conn:
            conn.execute(text(f'CREATE SCHEMA IF NOT EXISTS "{DB_SCHEMA}"'))


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
