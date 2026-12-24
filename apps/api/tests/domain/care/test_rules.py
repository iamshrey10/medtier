from datetime import UTC, datetime, time
from itertools import combinations
from zoneinfo import ZoneInfo

import pytest

from app.domain.care.models import CareInput, ClinicHours, Insurance, Level, Need, Symptom
from app.domain.care.rules import assess_need, clinic_accepting, decide

PHX = ZoneInfo("America/Phoenix")
HOURS = ClinicHours(
    days=frozenset(range(5)),
    opens=time(8),
    closes=time(17),
    timezone="America/Phoenix",
    last_appointment_minutes_before_close=30,
)
MON_10AM = datetime(2026, 12, 21, 10, 0, tzinfo=PHX)
SAT_10AM = datetime(2026, 12, 26, 10, 0, tzinfo=PHX)
F, ST, C, H, SP = (
    Symptom.FEVER,
    Symptom.SORE_THROAT,
    Symptom.COUGH,
    Symptom.HEADACHE,
    Symptom.STOMACH_PAIN,
)


def care(*symptoms: Symptom, days: int | None = None, worse: bool = False) -> CareInput:
    return CareInput(frozenset(symptoms), days=days, worse=worse)


@pytest.mark.parametrize(
    ("given", "now", "level"),
    [
        (care(C), MON_10AM, Level.HOME),
        (care(H, C, days=2), SAT_10AM, Level.HOME),
        (care(F), MON_10AM, Level.PHARMACIST),
        (care(SP, days=1), SAT_10AM, Level.PHARMACIST),
        (care(F, ST), MON_10AM, Level.ASU_CLINIC),
        (care(F, ST), SAT_10AM, Level.ASU_AFTER_HOURS),
        (care(F, days=3), SAT_10AM, Level.ASU_AFTER_HOURS),
        (care(SP, days=2), MON_10AM, Level.ASU_CLINIC),
        (care(C, days=7), MON_10AM, Level.ASU_CLINIC),
        (care(), MON_10AM, Level.ASU_CLINIC),
        (care(), SAT_10AM, Level.ASU_AFTER_HOURS),
        (care(C, worse=True), MON_10AM, Level.ASU_CLINIC),
        (care(C, worse=True), SAT_10AM, Level.URGENT_CARE),
    ],
)
def test_levels(given: CareInput, now: datetime, level: Level) -> None:
    assert decide(given, HOURS, now).level is level


def test_reasons_explain_the_step() -> None:
    decision = decide(care(F, ST), HOURS, SAT_10AM)
    assert decision.reason_codes == (
        "mild_fever",
        "mild_sore_throat",
        "sore_throat_with_fever",
        "clinic_closed",
    )


def test_self_care_reasons_do_not_mention_the_clinic() -> None:
    assert decide(care(C), HOURS, MON_10AM).reason_codes == ("mild_cough",)


@pytest.mark.parametrize(
    ("now", "open_"),
    [
        (datetime(2026, 12, 21, 7, 59, tzinfo=PHX), False),
        (datetime(2026, 12, 21, 8, 0, tzinfo=PHX), True),
        (datetime(2026, 12, 25, 16, 29, tzinfo=PHX), True),  # Friday, last slot
        (datetime(2026, 12, 25, 16, 30, tzinfo=PHX), False),  # 30 minutes before close
        (datetime(2026, 12, 26, 12, 0, tzinfo=PHX), False),  # Saturday
        (datetime(2026, 12, 27, 12, 0, tzinfo=PHX), False),  # Sunday
        (datetime(2026, 12, 21, 17, 0, tzinfo=UTC), True),  # 10:00 in Phoenix
        (datetime(2026, 12, 22, 0, 30, tzinfo=UTC), False),  # 17:30 Monday in Phoenix
    ],
)
def test_clinic_hours_edges(now: datetime, open_: bool) -> None:
    assert clinic_accepting(HOURS, now) is open_


@pytest.mark.parametrize(
    ("insurance", "level_now", "keys"),
    [
        (
            Insurance.ASU_SHIP,
            MON_10AM,
            (
                "asu_health_services_phone",
                "asu_health_services_hours",
                "ship_copay_asu_health_services",
            ),
        ),
        (Insurance.NONE, MON_10AM, ("asu_health_services_phone", "asu_health_services_hours")),
    ],
)
def test_copays_only_for_the_asu_plan_at_the_clinic(
    insurance: Insurance, level_now: datetime, keys: tuple[str, ...]
) -> None:
    given = CareInput(frozenset({F, ST}), insurance=insurance)
    assert decide(given, HOURS, level_now).fact_keys == keys


@pytest.mark.parametrize(
    ("insurance", "keys"),
    [(Insurance.ASU_SHIP, ("ship_copay_urgent_care",)), (Insurance.OTHER, ())],
)
def test_urgent_care_facts(insurance: Insurance, keys: tuple[str, ...]) -> None:
    given = CareInput(frozenset({C}), worse=True, insurance=insurance)
    assert decide(given, HOURS, SAT_10AM).fact_keys == keys


def test_after_hours_facts() -> None:
    assert decide(care(F, ST), HOURS, SAT_10AM).fact_keys == (
        "asu_after_hours_advice_phone",
        "asu_health_services_hours",
    )


def test_home_and_pharmacist_have_no_facts_yet() -> None:
    assert decide(care(C), HOURS, MON_10AM).fact_keys == ()
    assert decide(care(F), HOURS, MON_10AM).fact_keys == ()


def test_go_higher_if() -> None:
    assert decide(care(F), HOURS, MON_10AM).go_higher_if == (
        "new_warning_sign",
        "getting_worse",
        "fever_3_days_or_more",
        "not_better_in_7_days",
    )
    assert decide(care(C), HOURS, MON_10AM).go_higher_if == (
        "new_warning_sign",
        "getting_worse",
        "not_better_in_7_days",
    )
    assert decide(care(F, days=3), HOURS, MON_10AM).go_higher_if == (
        "new_warning_sign",
        "getting_worse",
    )


ALL_SETS = [frozenset(c) for n in range(6) for c in combinations(list(Symptom), n)]
DAYS = (None, 0, 1, 2, 3, 6, 7, 30)


@pytest.mark.parametrize("symptoms", ALL_SETS)
def test_more_never_means_less_care(symptoms: frozenset[Symptom]) -> None:
    """Adding a symptom, a longer duration or 'worse' never lowers the need."""
    for days in DAYS:
        for worse in (False, True):
            need, _ = assess_need(CareInput(symptoms, days=days, worse=worse))
            assert assess_need(CareInput(symptoms, days=days, worse=True))[0] >= need
            for extra in set(Symptom) - symptoms:
                if symptoms:  # from "nothing tapped" any tap is new information
                    bigger = CareInput(symptoms | {extra}, days=days, worse=worse)
                    assert assess_need(bigger)[0] >= need
            for longer in DAYS[DAYS.index(days) + 1 :]:
                assert assess_need(CareInput(symptoms, days=longer, worse=worse))[0] >= need


def test_worse_always_means_a_visit_today() -> None:
    for symptoms in ALL_SETS:
        assert assess_need(CareInput(symptoms, worse=True))[0] is Need.VISIT_TODAY


def test_clinic_hours_from_seed_value() -> None:
    value: dict[str, object] = {
        "days": ["mon", "tue", "wed", "thu", "fri"],
        "opens": "08:00",
        "closes": "17:00",
        "timezone": "America/Phoenix",
        "last_appointment_minutes_before_close": 30,
    }
    assert ClinicHours.from_fact_value(value) == HOURS


def test_clinic_hours_days_must_be_a_list() -> None:
    with pytest.raises(ValueError, match="days must be a list"):
        ClinicHours.from_fact_value({"days": "mon"})


def test_every_need_and_level_has_a_mapping() -> None:
    from app.domain.care.rules import FACTS_FOR_LEVEL, LEVEL_FOR_NEED

    assert set(LEVEL_FOR_NEED) == set(Need)
    assert set(FACTS_FOR_LEVEL) == set(Level)
