"""Alembic environment. The database URL comes from DATABASE_URL, never from a file."""

from alembic import context
from sqlalchemy import create_engine

from app.adapters.tables import Base
from app.settings import get_settings

config = context.config
target_metadata = Base.metadata


def include_object(
    obj: object, name: str | None, type_: str, reflected: bool, compare_to: object
) -> bool:
    # Tables found in the database but not in our models belong to extensions
    # (PostGIS spatial_ref_sys, topology, tiger). Never try to drop them.
    return not (type_ == "table" and reflected and compare_to is None)


def run() -> None:
    url = get_settings().database_url
    if not url:
        raise SystemExit("DATABASE_URL is not set")
    engine = create_engine(url)
    with engine.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata, include_object=include_object
        )
        with context.begin_transaction():
            context.run_migrations()


run()
