"""POST /v1/route. Thin: validate, call the domain, shape the answer."""

from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends

from app.dependencies import get_clinic_hours, get_facts, get_now
from app.domain.care.models import CareInput, ClinicHours
from app.domain.care.rules import decide
from app.domain.facts import CareFact
from app.domain.safety.engine import evaluate
from app.schemas import CareOut, FactOut, RouteRequest, RouteResponse

router = APIRouter(prefix="/v1")


@router.post("/route")
def route(
    request: RouteRequest,
    facts: Annotated[dict[str, CareFact], Depends(get_facts)],
    hours: Annotated[ClinicHours, Depends(get_clinic_hours)],
    now: Annotated[datetime, Depends(get_now)],
) -> RouteResponse:
    # Red-flag rules always run first; care-level rules only when nothing fired.
    safety = evaluate(request.text, request.answers)
    care = None
    if not safety.is_emergency:
        decision = decide(
            CareInput(
                symptoms=frozenset(request.symptoms),
                days=request.days,
                worse=request.worse,
                insurance=request.insurance,
            ),
            hours,
            now,
        )
        care = CareOut(
            level=decision.level,
            need=decision.need,
            reason_codes=list(decision.reason_codes),
            go_higher_if=list(decision.go_higher_if),
            facts=[FactOut(**facts[key].model_dump()) for key in decision.fact_keys],
        )
    return RouteResponse(
        emergency=safety.is_emergency,
        primary=safety.primary,
        actions=sorted(safety.actions),
        rule_ids=list(safety.rule_ids),
        care=care,
    )
