import pytest

from app.domain.safety.text import is_negated, normalize, phrase_present


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("I CAN'T breathe", "i can not breathe"),
        ("I can\u2019t breathe", "i can not breathe"),
        ("I cannot breathe", "i can not breathe"),
        ("It won't stop", "it will not stop"),
        ("I don't have it", "i do not have it"),
        ("I dont have it", "i do not have it"),
        ("pain:  10/10 !!", "pain 10/10 !!"),
        ("fever 103°F", "fever 103°f"),
    ],
)
def test_normalize(raw: str, expected: str) -> None:
    assert normalize(raw) == expected


def _neg(text: str, phrase: str) -> bool:
    start = text.index(phrase)
    return is_negated(text, start, start + len(phrase))


@pytest.mark.parametrize(
    ("text", "negated"),
    [
        ("no chest pain", True),
        ("i do not have chest pain", True),
        ("no fever or chest pain", True),
        ("no fever and chest pain", False),  # "and" ends the negation: safer to fire
        ("no fever, chest pain", False),  # comma starts a new clause
        ("not sure if chest pain", False),  # uncertain counts as present
        ("chest pain", False),
        ("chest pain nahi hai", True),
        ("chest pain. nahi", False),
    ],
)
def test_is_negated(text: str, negated: bool) -> None:
    assert _neg(text, "chest pain") is negated


def test_negation_window_is_limited() -> None:
    text = "no one in my family ever had any chest pain"
    assert not _neg(text, "chest pain")


def test_phrase_present_checks_every_occurrence() -> None:
    assert phrase_present("no chest pain earlier but chest pain now", "chest pain", negatable=True)
    assert not phrase_present("no chest pain", "chest pain", negatable=True)
    assert phrase_present("no chest pain", "chest pain", negatable=False)
    assert not phrase_present("a chestpain", "chest pain", negatable=True)
