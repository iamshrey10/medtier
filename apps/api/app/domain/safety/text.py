"""Text normalisation and negation detection for the safety rules. Pure, no I/O."""

import re
from functools import cache

MAX_TEXT_LENGTH = 1000

# Words that negate a symptom when they come shortly before it in the same clause.
NEGATION_CUES = frozenset(
    {"no", "not", "never", "without", "denies", "deny", "denied", "none", "nor", "neither"}
)
# Words that make a negation uncertain ("not sure if chest pain"). Uncertain counts as present.
UNCERTAIN_CUES = frozenset(
    {
        "sure",
        "maybe",
        "might",
        "may",
        "possibly",
        "perhaps",
        "think",
        "unsure",
        "know",
        "if",
        "whether",
        "could",
    }
)
# Words that end the reach of a negation ("no fever and chest pain" keeps chest pain).
SCOPE_BREAKERS = frozenset(
    {"and", "with", "plus", "also", "but", "however", "though", "although", "except", "now"}
)
# Hindi negation that follows the symptom ("seene mein dard nahi hai").
POST_NEGATION_CUES = frozenset({"nahi", "nahin", "nai"})
CLAUSE_PUNCTUATION = ".,;!?"
NEGATION_WINDOW = 6


class TextTooLongError(ValueError):
    """Raised instead of cutting the text, because cutting could drop a red flag."""


def check_length(text: str) -> None:
    if len(text) > MAX_TEXT_LENGTH:
        raise TextTooLongError(
            f"Please keep it under {MAX_TEXT_LENGTH} characters ({len(text)} given)."
        )


_APOSTROPHE_NOT = re.compile(r"\b(do|does|did|is|are|was|were|have|has|had|could|would|should)nt\b")


def normalize(text: str) -> str:
    """Lower-case, expand negative contractions, and keep only characters the rules use."""
    t = text.lower().replace("\u2019", "'").replace("\u2018", "'")
    t = re.sub(r"\bcan'?t\b|\bcannot\b", "can not", t)
    t = re.sub(r"\bwon'?t\b", "will not", t)
    t = re.sub(r"n't\b", " not", t)
    t = _APOSTROPHE_NOT.sub(r"\1 not", t)
    t = re.sub(r"[^a-z0-9.,;!?'°/\s-]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


@cache
def compile_phrase(phrase: str) -> re.Pattern[str]:
    """Match a phrase as whole words."""
    return re.compile(rf"(?<![a-z0-9])(?:{phrase})(?![a-z0-9])")


def is_negated(text: str, start: int, end: int) -> bool:
    """True when the match at text[start:end] is clearly negated.

    Unclear negation returns False, so the rule still fires.
    """
    prefix = text[:start]
    clause_start = max(prefix.rfind(c) for c in CLAUSE_PUNCTUATION) + 1
    words = prefix[clause_start:].split()[-NEGATION_WINDOW:]
    negated = False
    for word in reversed(words):
        if word in SCOPE_BREAKERS:
            break
        if word in UNCERTAIN_CUES:
            return False
        if word in NEGATION_CUES:
            negated = True
    if negated:
        return True
    rest = text[end:]
    clause_end = min(
        (i for c in CLAUSE_PUNCTUATION if (i := rest.find(c)) != -1), default=len(rest)
    )
    return any(w in POST_NEGATION_CUES for w in rest[:clause_end].split()[:2])


def phrase_present(text: str, phrase: str, *, negatable: bool) -> bool:
    """True when the phrase occurs at least once without being negated."""
    for match in compile_phrase(phrase).finditer(text):
        if not negatable or not is_negated(text, match.start(), match.end()):
            return True
    return False
