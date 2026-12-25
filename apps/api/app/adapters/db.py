"""Database connection. The only place that opens one."""

from sqlalchemy import Engine, create_engine, text


def make_engine(url: str) -> Engine:
    # Neon's pooler closes idle connections, so test each one before use.
    return create_engine(url, pool_pre_ping=True, pool_size=2, max_overflow=0)


def ping(engine: Engine) -> bool:
    """True if the database answers a trivial query."""
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception:  # any failure means "not ready"
        return False
    return True
