"""Common pydantic models shared across resources."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Generic, TypeVar
from uuid import UUID

from pydantic import AliasChoices, BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel


class RealtyModel(BaseModel):
    """Base model with lenient config for API response parsing."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, from_attributes=True)


def response_field(alias: str, *legacy_aliases: str, **kwargs: Any) -> Any:
    """Build a response field that accepts current and legacy API aliases."""
    return Field(alias=alias, validation_alias=AliasChoices(alias, *legacy_aliases), **kwargs)


T = TypeVar("T")


class PaginatedResult(RealtyModel, Generic[T]):
    """Generic paginated wrapper matching the API's { items: [...], totalCount: N } shape."""

    items: list[T] = Field(default_factory=list)
    total_count: int = Field(alias="totalCount", default=0)


class GuidField:
    """Helper for UUID fields that may come as strings from JSON."""

    @staticmethod
    def parse(value: Any) -> UUID | None:
        if value is None:
            return None
        if isinstance(value, UUID):
            return value
        return UUID(str(value))


# --- Common nested models ---


class Address(RealtyModel):
    """Address value object."""

    line_1: str = Field(alias="Line1", default="")
    line_2: str = Field(alias="Line2", default="")
    city: str = ""
    state_code: str = Field(alias="StateCode", default="")
    postal_code: str = Field(alias="PostalCode", default="")


class Timestamps(RealtyModel):
    """Created/updated timestamps."""

    created_at: datetime | None = Field(alias="CreatedAt", default=None)
    updated_at: datetime | None = Field(alias="UpdatedAt", default=None)
