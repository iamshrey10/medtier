"""Read the hand-checked seed files from disk."""

import json
from pathlib import Path

from app.domain.facts import CareFact


def load_care_facts(path: Path) -> dict[str, CareFact]:
    """Load care_facts.json keyed by fact key. A repeated key is an error."""
    facts: dict[str, CareFact] = {}
    for item in json.loads(path.read_text(encoding="utf-8")):
        fact = CareFact.model_validate(item)
        if fact.key in facts:
            raise ValueError(f"duplicate care fact key: {fact.key}")
        facts[fact.key] = fact
    return facts
