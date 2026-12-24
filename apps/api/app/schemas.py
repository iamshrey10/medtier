"""Request and response shapes for the HTTP layer."""

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.domain.safety.models import Action, Answer
from app.domain.safety.rules import RULES
from app.domain.safety.text import MAX_TEXT_LENGTH

RULE_IDS = frozenset(rule.id for rule in RULES)


class RouteRequest(BaseModel):
    """What the app sends. Text over the limit is rejected, never cut."""

    model_config = ConfigDict(extra="forbid")

    text: str = Field(default="", max_length=MAX_TEXT_LENGTH)
    answers: dict[str, Answer] = Field(default_factory=dict)

    @field_validator("answers")
    @classmethod
    def _known_rules_only(cls, answers: dict[str, Answer]) -> dict[str, Answer]:
        unknown = sorted(set(answers) - RULE_IDS)
        if unknown:
            raise ValueError(f"unknown rule ids: {', '.join(unknown)}")
        return answers


class RouteResponse(BaseModel):
    emergency: bool
    primary: Action | None
    actions: list[Action]
    rule_ids: list[str]
