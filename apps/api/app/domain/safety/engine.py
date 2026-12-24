"""Evaluate red-flag rules. Runs before any AI call. Pure, no I/O."""

from collections.abc import Mapping, Sequence

from app.domain.safety.models import Answer, Rule, RuleHit, SafetyResult
from app.domain.safety.rules import RULES
from app.domain.safety.text import check_length, normalize, phrase_present

FIRING_ANSWERS = frozenset({Answer.YES, Answer.NOT_SURE})


def _rule_fires(rule: Rule, text: str) -> bool:
    return any(
        all(
            any(phrase_present(text, p, negatable=rule.negatable) for p in group)
            for group in alternative
        )
        for alternative in rule.alternatives
    )


def evaluate(
    text: str,
    answers: Mapping[str, Answer] | None = None,
    rules: Sequence[Rule] = RULES,
) -> SafetyResult:
    """Check free text and follow-up answers against every red-flag rule.

    `answers` maps a rule id to the user's tap answer for that rule's
    warning-sign question. "Not sure" counts as yes.
    """
    check_length(text)
    answers = answers or {}
    known = {rule.id for rule in rules}
    unknown = set(answers) - known
    if unknown:
        raise ValueError(f"Answers for unknown rules: {sorted(unknown)}")

    normalized = normalize(text)
    hits: list[RuleHit] = []
    for rule in rules:
        if _rule_fires(rule, normalized):
            hits.append(RuleHit(rule.id, rule.actions, "text"))
        elif answers.get(rule.id) in FIRING_ANSWERS:
            hits.append(RuleHit(rule.id, rule.actions, "answer"))
    return SafetyResult(tuple(hits))
