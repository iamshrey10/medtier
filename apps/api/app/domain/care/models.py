"""Care-level inputs and outputs. Pure, no I/O."""

from dataclasses import dataclass
from datetime import time
from enum import IntEnum, StrEnum


class Symptom(StrEnum):
    """The tap-to-start symptoms on the Care screen."""

    FEVER = "fever"
    SORE_THROAT = "sore_throat"
    COUGH = "cough"
    HEADACHE = "headache"
    STOMACH_PAIN = "stomach_pain"


class Need(IntEnum):
    """How much care the symptoms call for. Ordered: a higher value is more care."""

    SELF_CARE = 1
    OTC = 2
    VISIT_CAN_WAIT = 3
    VISIT_TODAY = 4


class Level(StrEnum):
    """A step on the ladder below the emergency steps, which the safety rules own."""

    HOME = "home"
    PHARMACIST = "pharmacist"
    ASU_AFTER_HOURS = "asu_after_hours"
    ASU_CLINIC = "asu_clinic"
    URGENT_CARE = "urgent_care"


class Insurance(StrEnum):
    ASU_SHIP = "asu_ship"
    OTHER = "other"
    NONE = "none"


WEEKDAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")


@dataclass(frozen=True, slots=True)
class ClinicHours:
    days: frozenset[int]  # 0 = Monday
    opens: time
    closes: time
    timezone: str
    last_appointment_minutes_before_close: int

    @classmethod
    def from_fact_value(cls, value: dict[str, object]) -> ClinicHours:
        days = value["days"]
        if not isinstance(days, list):
            raise ValueError("days must be a list")
        return cls(
            days=frozenset(WEEKDAYS.index(str(d)) for d in days),
            opens=time.fromisoformat(str(value["opens"])),
            closes=time.fromisoformat(str(value["closes"])),
            timezone=str(value["timezone"]),
            last_appointment_minutes_before_close=int(
                str(value["last_appointment_minutes_before_close"])
            ),
        )


@dataclass(frozen=True, slots=True)
class CareInput:
    symptoms: frozenset[Symptom]
    days: int | None = None  # how long it has been going on; None = not given
    worse: bool = False
    insurance: Insurance = Insurance.ASU_SHIP


@dataclass(frozen=True, slots=True)
class CareDecision:
    level: Level
    need: Need
    reason_codes: tuple[str, ...]
    go_higher_if: tuple[str, ...]
    fact_keys: tuple[str, ...]
