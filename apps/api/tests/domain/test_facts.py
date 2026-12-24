from datetime import date

import pytest
from pydantic import ValidationError

from app.domain.facts import CareFact

GOOD = {
    "key": "asu_health_services_phone",
    "value": {"number": "480-965-3349"},
    "source_label": "ASU Health Services",
    "source_url": "https://eoss.asu.edu/health/contact",
    "last_verified_at": "2026-12-17",
}


def test_valid_fact_parses() -> None:
    fact = CareFact.model_validate(GOOD)
    assert fact.last_verified_at == date(2026, 12, 17)


@pytest.mark.parametrize("missing", ["source_label", "source_url", "last_verified_at"])
def test_source_and_date_are_required(missing: str) -> None:
    bad = {k: v for k, v in GOOD.items() if k != missing}
    with pytest.raises(ValidationError):
        CareFact.model_validate(bad)


def test_source_must_be_https() -> None:
    with pytest.raises(ValidationError):
        CareFact.model_validate({**GOOD, "source_url": "http://eoss.asu.edu/health"})


def test_empty_source_label_is_rejected() -> None:
    with pytest.raises(ValidationError):
        CareFact.model_validate({**GOOD, "source_label": ""})


@pytest.mark.parametrize("key", ["Phone", "1phone", "asu-phone", ""])
def test_key_must_be_snake_case(key: str) -> None:
    with pytest.raises(ValidationError):
        CareFact.model_validate({**GOOD, "key": key})


def test_unknown_field_is_rejected() -> None:
    with pytest.raises(ValidationError):
        CareFact.model_validate({**GOOD, "price": 1})
