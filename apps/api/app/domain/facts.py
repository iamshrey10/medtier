"""A fact the app shows: a phone number, hours, a cost or a legal claim. Pure, no I/O."""

import re
from datetime import date

from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

KEY_PATTERN = re.compile(r"^[a-z][a-z0-9_]*$")


class CareFact(BaseModel):
    """Every fact carries its source and the date it was last checked, and the UI shows both."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    key: str
    value: dict[str, JsonValue]
    source_label: str = Field(min_length=1)
    source_url: str
    last_verified_at: date

    @field_validator("key")
    @classmethod
    def _snake_case_key(cls, key: str) -> str:
        if not KEY_PATTERN.match(key):
            raise ValueError("key must be lower snake_case")
        return key

    @field_validator("source_url")
    @classmethod
    def _https_source(cls, url: str) -> str:
        if not url.startswith("https://"):
            raise ValueError("source_url must be an https link")
        return url
