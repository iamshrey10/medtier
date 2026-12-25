"""Shared inputs for routers, overridable in tests."""

import os
from datetime import UTC, datetime
from functools import cache
from pathlib import Path

from sqlalchemy import Engine

from app.adapters.db import make_engine
from app.adapters.seed import load_care_facts
from app.domain.care.models import ClinicHours
from app.domain.facts import CareFact
from app.settings import get_settings

# shortcut: reads the repo's data/seed folder; the Lambda package sets MEDTIER_SEED_DIR (issue #8).
DEFAULT_SEED_DIR = Path(__file__).resolve().parents[3] / "data" / "seed"


@cache
def get_facts() -> dict[str, CareFact]:
    seed_dir = Path(os.environ.get("MEDTIER_SEED_DIR", DEFAULT_SEED_DIR))
    return load_care_facts(seed_dir / "care_facts.json")


def get_clinic_hours() -> ClinicHours:
    return ClinicHours.from_fact_value(dict(get_facts()["asu_health_services_hours"].value))


def get_now() -> datetime:
    return datetime.now(UTC)


@cache
def get_engine() -> Engine | None:
    """None when DATABASE_URL is not set; /readyz then reports not ready."""
    url = get_settings().database_url
    return make_engine(url) if url else None
