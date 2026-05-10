import logging
import os
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.pool import NullPool

from .core.config import SQLITE_URL, settings

# Ensure data directory exists for local SQLite early
if settings.database_url.startswith("sqlite"):
    _db_path = settings.database_url.replace("sqlite:///", "")
    _db_dir = os.path.dirname(_db_path)
    if _db_dir and not os.path.exists(_db_dir):
        os.makedirs(_db_dir, exist_ok=True)

def _pg_host(url: str) -> str | None:
    parsed = urlparse(url)
    return parsed.hostname or None


def _is_supabase_transaction_pooler(url: str) -> bool:
    host = (_pg_host(url) or "").lower()
    # e.g. aws-0-eu-central-1.pooler.supabase.com:6543 (transaction mode)
    return "pooler.supabase.com" in host


def _is_supabase_postgres(url: str) -> bool:
    host = (_pg_host(url) or "").lower()
    return "supabase.com" in host or "supabase.co" in host


def _ensure_sslmode_require(url: str) -> str:
    """Append sslmode=require for Supabase hosts if not set (fixes many Render/production TLS setups)."""
    if not (_is_supabase_postgres(url) or _is_supabase_transaction_pooler(url)):
        return url
    parsed = urlparse(url.replace("postgres://", "postgresql://", 1))
    if parsed.scheme.startswith("postgresql"):
        q = [(k, v) for k, v in parse_qsl(parsed.query, keep_blank_values=True)]
        keys = {k for k, _ in q}
        if "sslmode" not in keys:
            q.append(("sslmode", "require"))
        new_query = urlencode(q)
        return urlunparse(parsed._replace(query=new_query))
    return url


def _make_engine(url: str):
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql://", 1)

    if url.startswith("sqlite"):
        return create_engine(url, connect_args={"check_same_thread": False})

    # Remove prisma-style flag if accidentally included (not used by psycopg2 URI)
    if "?pgbouncer=true" in url:
        url = url.replace("?pgbouncer=true", "")

    url = _ensure_sslmode_require(url)

    # Transaction pooler: avoid long-lived pooled connections against PgBouncer.
    if _is_supabase_transaction_pooler(url):
        return create_engine(url, pool_pre_ping=True, poolclass=NullPool)

    return create_engine(
        url,
        pool_pre_ping=True,
        pool_recycle=300,
        pool_size=5,
        max_overflow=10,
    )

# استخدم SQLite إذا USE_SQLITE=1، وإلا الـ URL من الإعدادات
SQLALCHEMY_DATABASE_URL = settings.effective_database_url
engine = _make_engine(SQLALCHEMY_DATABASE_URL)
logger = logging.getLogger("uvicorn.error")

# Log the resolved database URL (mask password for security)
_masked_url = SQLALCHEMY_DATABASE_URL
if "@" in _masked_url:
    _prefix, _suffix = _masked_url.split("@", 1)
    _masked_url = _prefix.rsplit(":", 1)[0] + ":***@" + _suffix
logger.info(f"Database URL resolved to: {_masked_url}")

# NOTE: We removed the top-level engine.connect() test as it causes issues in CI/CD 
# when the database isn't ready or during module import.

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
