import json
from datetime import date
from pathlib import Path

import pytest

from app.adapters.seed import load_care_facts

SEED = Path(__file__).resolve().parents[4] / "data" / "seed" / "care_facts.json"

# Keys the care-level rules and the screens rely on.
REQUIRED_KEYS = {
    "asu_health_services_hours",
    "asu_health_services_phone",
    "asu_after_hours_advice_phone",
    "asu_crisis_line_phone",
    "crisis_lifeline_988",
    "poison_help_phone",
    "ship_copay_asu_health_services",
    "ship_copay_urgent_care",
    "ship_copay_er",
    "az_pharmacist_test_and_treat",
}


def test_seed_file_has_every_required_fact() -> None:
    assert set(load_care_facts(SEED)) >= REQUIRED_KEYS


def test_every_seed_fact_has_a_source_and_a_past_date() -> None:
    for fact in load_care_facts(SEED).values():
        assert fact.source_url.startswith("https://")
        assert fact.last_verified_at <= date.today()


def test_duplicate_keys_are_rejected(tmp_path: Path) -> None:
    fact = {
        "key": "a",
        "value": {},
        "source_label": "x",
        "source_url": "https://example.org",
        "last_verified_at": "2026-12-17",
    }
    path = tmp_path / "facts.json"
    path.write_text(json.dumps([fact, fact]), encoding="utf-8")
    with pytest.raises(ValueError, match="duplicate care fact key: a"):
        load_care_facts(path)


def test_seed_hours_parse_into_clinic_hours() -> None:
    from app.dependencies import get_clinic_hours

    hours = get_clinic_hours()
    assert hours.timezone == "America/Phoenix"
    assert hours.days == frozenset(range(5))


def test_now_is_timezone_aware() -> None:
    from app.dependencies import get_now

    assert get_now().tzinfo is not None
