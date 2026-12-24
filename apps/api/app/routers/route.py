"""POST /v1/route. Thin: validate, call the domain, shape the answer."""

from fastapi import APIRouter

from app.domain.safety.engine import evaluate
from app.schemas import RouteRequest, RouteResponse

router = APIRouter(prefix="/v1")


@router.post("/route")
def route(request: RouteRequest) -> RouteResponse:
    result = evaluate(request.text, request.answers)
    return RouteResponse(
        emergency=result.is_emergency,
        primary=result.primary,
        actions=sorted(result.actions),
        rule_ids=list(result.rule_ids),
    )
