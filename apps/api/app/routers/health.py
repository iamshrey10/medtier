"""Health checks. /healthz says the process is up; /readyz says the database answers.

Neither is on the safety path: /v1/route never needs the database.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy import Engine

from app.adapters.db import ping
from app.dependencies import get_engine

router = APIRouter()


@router.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/readyz")
def readyz(
    response: Response, engine: Annotated[Engine | None, Depends(get_engine)]
) -> dict[str, str]:
    if engine is None or not ping(engine):
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"status": "database unavailable"}
    return {"status": "ready"}
