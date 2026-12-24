"""Care-level rules v0. Run only when no red flag fired. Pure, no I/O.

DRAFT: the cut-offs below follow "when in doubt, go higher" and still need
clinician sign-off before any real use (docs/SAFETY.md). More symptoms, a longer
duration or "getting worse" can only keep or raise the need, never lower it.
"""

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from app.domain.care.models import (
    CareDecision,
    CareInput,
    ClinicHours,
    Insurance,
    Level,
    Need,
    Symptom,
)

# Starting need for each symptom on its own, for a short, mild case.
BASE_NEED: dict[Symptom, Need] = {
    Symptom.COUGH: Need.SELF_CARE,
    Symptom.HEADACHE: Need.SELF_CARE,
    Symptom.FEVER: Need.OTC,
    Symptom.SORE_THROAT: Need.OTC,
    Symptom.STOMACH_PAIN: Need.OTC,
}
FEVER_VISIT_DAYS = 3
STOMACH_VISIT_DAYS = 2
ANY_VISIT_DAYS = 7


def assess_need(care: CareInput) -> tuple[Need, tuple[str, ...]]:
    """Return the need and the reason codes behind it."""
    reasons: list[str] = []
    need = Need.SELF_CARE

    def raise_to(level: Need, reason: str) -> None:
        nonlocal need
        need = max(need, level)
        reasons.append(reason)

    if not care.symptoms:
        # Free text with no tapped symptom: without AI we can't read it, so talk to someone.
        raise_to(Need.VISIT_CAN_WAIT, "no_symptoms_picked")
    for symptom in sorted(care.symptoms):
        raise_to(BASE_NEED[symptom], f"mild_{symptom.value}")

    days = care.days if care.days is not None else 0
    if {Symptom.FEVER, Symptom.SORE_THROAT} <= care.symptoms:
        raise_to(Need.VISIT_CAN_WAIT, "sore_throat_with_fever")
    if Symptom.FEVER in care.symptoms and days >= FEVER_VISIT_DAYS:
        raise_to(Need.VISIT_CAN_WAIT, "fever_3_days_or_more")
    if Symptom.STOMACH_PAIN in care.symptoms and days >= STOMACH_VISIT_DAYS:
        raise_to(Need.VISIT_CAN_WAIT, "stomach_pain_2_days_or_more")
    if days >= ANY_VISIT_DAYS:
        raise_to(Need.VISIT_CAN_WAIT, "lasting_7_days_or_more")
    if care.worse:
        raise_to(Need.VISIT_TODAY, "getting_worse")
    return need, tuple(reasons)


def clinic_accepting(hours: ClinicHours, now: datetime) -> bool:
    """True while ASU Health Services still takes appointments today."""
    local = now.astimezone(ZoneInfo(hours.timezone))
    if local.weekday() not in hours.days:
        return False
    last = datetime.combine(local.date(), hours.closes, local.tzinfo) - timedelta(
        minutes=hours.last_appointment_minutes_before_close
    )
    return hours.opens <= local.time() and local < last


# Level for each need: (clinic taking appointments, clinic closed).
# ASU plan rule: during clinic hours, ASU Health Services is the first stop.
LEVEL_FOR_NEED: dict[Need, tuple[Level, Level]] = {
    Need.SELF_CARE: (Level.HOME, Level.HOME),
    Need.OTC: (Level.PHARMACIST, Level.PHARMACIST),
    Need.VISIT_CAN_WAIT: (Level.ASU_CLINIC, Level.ASU_AFTER_HOURS),
    Need.VISIT_TODAY: (Level.ASU_CLINIC, Level.URGENT_CARE),
}
FACTS_FOR_LEVEL: dict[Level, tuple[str, ...]] = {
    Level.HOME: (),
    Level.PHARMACIST: (),
    Level.ASU_AFTER_HOURS: ("asu_after_hours_advice_phone", "asu_health_services_hours"),
    Level.ASU_CLINIC: ("asu_health_services_phone", "asu_health_services_hours"),
    Level.URGENT_CARE: (),
}
SHIP_COPAY_FOR_LEVEL: dict[Level, str] = {
    Level.ASU_CLINIC: "ship_copay_asu_health_services",
    Level.URGENT_CARE: "ship_copay_urgent_care",
}


def _fact_keys(level: Level, insurance: Insurance) -> tuple[str, ...]:
    keys = FACTS_FOR_LEVEL[level]
    if insurance is Insurance.ASU_SHIP and level in SHIP_COPAY_FOR_LEVEL:
        keys = (*keys, SHIP_COPAY_FOR_LEVEL[level])
    return keys


def _go_higher_if(care: CareInput, need: Need) -> tuple[str, ...]:
    signs = ["new_warning_sign", "getting_worse"]
    if Symptom.FEVER in care.symptoms and need < Need.VISIT_CAN_WAIT:
        signs.append("fever_3_days_or_more")
    if need < Need.VISIT_CAN_WAIT:
        signs.append("not_better_in_7_days")
    return tuple(signs)


def decide(care: CareInput, hours: ClinicHours, now: datetime) -> CareDecision:
    need, reasons = assess_need(care)
    open_now = clinic_accepting(hours, now)
    if need >= Need.VISIT_CAN_WAIT:
        reasons = (*reasons, "clinic_open" if open_now else "clinic_closed")
    level = LEVEL_FOR_NEED[need][0 if open_now else 1]
    return CareDecision(
        level=level,
        need=need,
        reason_codes=reasons,
        go_higher_if=_go_higher_if(care, need),
        fact_keys=_fact_keys(level, care.insurance),
    )
