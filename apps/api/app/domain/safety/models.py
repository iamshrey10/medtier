"""Types for the red-flag safety rules. Pure data, no I/O."""

from dataclasses import dataclass
from enum import StrEnum


class Action(StrEnum):
    """What the user is told to do when a red flag fires."""

    CALL_911 = "911"
    CALL_911_OR_ER = "911_ER"
    ER = "ER"
    CRISIS_988 = "988"
    POISON_HELP = "POISON"


# Most urgent first. The first action present becomes the screen's main action.
PRIMARY_ORDER: tuple[Action, ...] = (
    Action.CALL_911,
    Action.CALL_911_OR_ER,
    Action.ER,
    Action.CRISIS_988,
    Action.POISON_HELP,
)


class Answer(StrEnum):
    """A tap answer to a warning-sign follow-up question."""

    YES = "yes"
    NO = "no"
    NOT_SURE = "not_sure"


# A phrase group matches when any one of its regex phrases matches.
type PhraseGroup = tuple[str, ...]
# An alternative fires when every one of its groups matches.
type Alternative = tuple[PhraseGroup, ...]


@dataclass(frozen=True, slots=True)
class Rule:
    """One red-flag rule. It fires when any of its alternatives fires."""

    id: str
    actions: frozenset[Action]
    alternatives: tuple[Alternative, ...]
    sources: tuple[str, ...]
    # Self-harm rules ignore negation: showing 988 to someone who wrote
    # "I'm not suicidal" is harmless, missing it is not.
    negatable: bool = True


@dataclass(frozen=True, slots=True)
class RuleHit:
    rule_id: str
    actions: frozenset[Action]
    via: str  # "text" or "answer"


@dataclass(frozen=True, slots=True)
class SafetyResult:
    hits: tuple[RuleHit, ...]

    @property
    def is_emergency(self) -> bool:
        return bool(self.hits)

    @property
    def actions(self) -> frozenset[Action]:
        return frozenset(a for hit in self.hits for a in hit.actions)

    @property
    def primary(self) -> Action | None:
        present = self.actions
        return next((a for a in PRIMARY_ORDER if a in present), None)

    @property
    def rule_ids(self) -> tuple[str, ...]:
        return tuple(hit.rule_id for hit in self.hits)
