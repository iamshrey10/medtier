from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine
from sqlalchemy.pool import NullPool

from app.adapters.db import make_engine, ping
from app.dependencies import get_engine
from app.main import app
from app.settings import Settings

client = TestClient(app)


@pytest.fixture(autouse=True)
def _clean() -> Iterator[None]:
    yield
    app.dependency_overrides.clear()


@pytest.fixture
def down_engine() -> Iterator[Engine]:
    engine = create_engine("sqlite:////no/such/dir/x.db", poolclass=NullPool)
    yield engine
    engine.dispose()


def test_healthz_is_ok_without_a_database() -> None:
    assert client.get("/healthz").json() == {"status": "ok"}


def test_readyz_ok_when_the_database_answers() -> None:
    engine = create_engine("sqlite://", poolclass=NullPool)
    app.dependency_overrides[get_engine] = lambda: engine
    response = client.get("/readyz")
    engine.dispose()
    assert (response.status_code, response.json()) == (200, {"status": "ready"})


def test_readyz_503_when_there_is_no_database_configured() -> None:
    app.dependency_overrides[get_engine] = lambda: None
    assert client.get("/readyz").status_code == 503


def test_readyz_503_when_the_database_is_down(down_engine: Engine) -> None:
    app.dependency_overrides[get_engine] = lambda: down_engine
    assert client.get("/readyz").status_code == 503


def test_route_works_with_the_database_down(down_engine: Engine) -> None:
    app.dependency_overrides[get_engine] = lambda: down_engine
    body = client.post("/v1/route", json={"text": "crushing chest pain"}).json()
    assert body["emergency"] is True


def test_ping_and_engine() -> None:
    sqlite = create_engine("sqlite://", poolclass=NullPool)
    assert ping(sqlite) is True
    sqlite.dispose()
    # create_engine does not connect, so this needs no database.
    engine = make_engine("postgresql+psycopg://u:p@localhost/db")
    assert engine.pool.size() == 2  # type: ignore[attr-defined]


def test_get_engine_follows_the_database_url(monkeypatch: pytest.MonkeyPatch) -> None:
    import app.dependencies as deps

    monkeypatch.setattr(deps, "get_settings", lambda: Settings(database_url=""))
    assert deps.get_engine.__wrapped__() is None
    monkeypatch.setattr(
        deps, "get_settings", lambda: Settings(database_url="postgresql://u:p@localhost/db")
    )
    engine = deps.get_engine.__wrapped__()
    assert engine is not None
    assert engine.url.drivername == "postgresql+psycopg"


def test_get_settings_is_cached() -> None:
    from app.settings import get_settings

    assert get_settings() is get_settings()


def test_tables_match_the_data_model() -> None:
    from app.adapters.tables import Base

    tables = Base.metadata.tables
    assert set(tables) == {"places", "place_hours", "care_facts"}
    assert "places_location_gist" in {i.name for i in tables["places"].indexes}
    for name in ("places", "place_hours", "care_facts"):
        assert "last_verified_at" in tables[name].c


@pytest.mark.parametrize(
    ("given", "expected"),
    [
        (" postgresql://u:p@h/db?sslmode=require", "postgresql+psycopg://u:p@h/db?sslmode=require"),
        ("postgres://u:p@h/db", "postgresql+psycopg://u:p@h/db"),
        ("postgresql+psycopg://u:p@h/db", "postgresql+psycopg://u:p@h/db"),
        ("", ""),
    ],
)
def test_database_url_uses_the_psycopg_driver(given: str, expected: str) -> None:
    assert Settings(database_url=given).database_url == expected
