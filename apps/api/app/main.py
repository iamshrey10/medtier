"""FastAPI app. Routers stay thin; the rules live in app.domain."""

import os

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.domain.safety.text import MAX_TEXT_LENGTH
from app.routers import health, route


def _validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
    # A clear message for the one error users can cause by typing too much.
    # Never echo the text back: it may be a symptom description.
    if any(e["type"] == "string_too_long" and e["loc"][-1] == "text" for e in exc.errors()):
        return JSONResponse(
            status_code=422,
            content={
                "code": "text_too_long",
                "message": f"Please keep it under {MAX_TEXT_LENGTH} characters. "
                "Nothing was cut, so shorten it and try again.",
                "max_length": MAX_TEXT_LENGTH,
            },
        )
    return JSONResponse(
        status_code=422,
        content={
            "code": "invalid_request",
            "fields": [list(map(str, e["loc"])) for e in exc.errors()],
        },
    )


def create_app() -> FastAPI:
    app = FastAPI(title="MedTier API", version="0.1.0")
    origins = os.environ.get("MEDTIER_CORS_ORIGINS", "http://localhost:3000").split(",")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_methods=["POST"],
        allow_headers=["Content-Type"],
    )
    app.add_exception_handler(RequestValidationError, _validation_error)  # type: ignore[arg-type]
    app.include_router(health.router)
    app.include_router(route.router)
    return app


app = create_app()
