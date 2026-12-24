"""Request and response shapes for the HTTP layer."""

from datetime import date

from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

from app.domain.care.models import Insurance, Level, Need, Symptom
from app.domain.safety.models import Action, Answer
from app.domain.safety.rules import RULES
from app.domain.safety.text import MAX_TEXT_LENGTH

RULE_IDS = frozenset(rule.id for rule in RULES)


class RouteRequest(BaseModel):
    """What the app sends. Text over the limit is rejected, never cut."""

    model_config = ConfigDict(extra="forbid")

    text: str = Field(default="", max_length=MAX_TEXT_LENGTH)
    answers: dict[str, Answer] = Field(default_factory=dict)
    symptoms: set[Symptom] = Field(default_factory=set)
    days: int | None = Field(default=None, ge=0, le=365)
    worse: bool = False
    insurance: Insurance = Insurance.ASU_SHIP

    @field_validator("answers")
    @classmethod
    def _known_rules_only(cls, answers: dict[str, Answer]) -> dict[str, Answer]:
        unknown = sorted(set(answers) - RULE_IDS)
        if unknown:
            raise ValueError(f"unknown rule ids: {', '.join(unknown)}")
        return answers


class FactOut(BaseModel):
    key: str
    value: dict[str, JsonValue]
    source_label: str
    source_url: str
    last_verified_at: date


class CareOut(BaseModel):
    level: Level
    need: Need
    reason_codes: list[str]
    go_higher_if: list[str]
    facts: list[FactOut]


class RouteResponse(BaseModel):
    """`care` is set only when no red flag fired; an emergency never gets a lower step."""

    emergency: bool
    primary: Action | None
    actions: list[Action]
    rule_ids: list[str]
    care: CareOut | None
