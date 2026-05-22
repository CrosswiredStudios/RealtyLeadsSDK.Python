"""Lead-related pydantic models."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any
from uuid import UUID

from pydantic import Field

from .common import RealtyModel, response_field


class LeadTag(RealtyModel):
    """A tag assigned to a lead."""

    id: UUID | None = Field(default=None)
    name: str = ""
    color: str = ""
    tag_type: str = Field(alias="tagType", default="")


class LeadNote(RealtyModel):
    """A note on a lead."""

    id: UUID | None = Field(default=None)
    content: str = ""
    created_at: datetime | None = response_field("createdAt", "CreatedAt", default=None)
    updated_at: datetime | None = response_field("editedAt", "UpdatedAt", default=None)


class LeadStatusChange(RealtyModel):
    """A status change audit entry."""

    id: UUID | None = Field(default=None)
    old_status: int | str = response_field("fromStatus", "OldStatus", default="")
    new_status: int | str = response_field("toStatus", "NewStatus", default="")
    reason: str | None = None
    changed_at: datetime | None = response_field("changedAt", "ChangedAt", default=None)
    changed_by: str | None = response_field("changedBy", "ChangedBy", default=None)


class HeirDetail(RealtyModel):
    """Living heir detail."""

    id: UUID | None = Field(default=None)
    full_name: str = response_field("name", "FullName", default="")
    relationship: str = ""
    address_line_1: str = Field(alias="AddressLine1", default="")
    address_line_2: str = Field(alias="AddressLine2", default="")
    city: str = ""
    state_code: str = response_field("stateCode", "StateCode", default="")
    postal_code: str = response_field("postalCode", "PostalCode", default="")
    phone_number: str | None = response_field("phoneNumber", "PhoneNumber", default=None)
    email: str | None = None


class MyLead(RealtyModel):
    """A verified inheritance lead from the user's subscribed cities."""

    id: UUID | None = response_field("inheritanceLeadId", "id", default=None)
    owner_name: str = response_field("ownerName", "OwnerName", default="")
    date_of_death: date | None = response_field("dateOfDeath", "DateOfDeath", default=None)
    address_line_1: str = response_field("address", "AddressLine1", default="")
    address_line_2: str = response_field("addressLine2", "AddressLine2", default="")
    city_name: str | None = response_field("cityName", "CityName", default=None)
    county_name: str | None = response_field("countyName", "CountyName", default=None)
    state_code: str | None = response_field("stateAbbreviation", "StateCode", default=None)
    postal_code: str = response_field("postalCode", "PostalCode", default="")
    score: float = 0.0
    rank: int | None = None
    status: int | str = ""
    is_archived: bool = response_field("isArchived", "IsArchived", default=False)
    is_contacted: bool = response_field("isContacted", "IsContacted", default=False)
    contacted_at: datetime | None = response_field("firstContactedAt", "ContactedAt", default=None)
    heirs_count: int = response_field("totalHeirs", "HeirsCount", default=0)
    tags: list[LeadTag] = Field(default_factory=list)
    created_at: datetime | None = response_field("createdAt", "CreatedAt", default=None)


class MyLeadDetail(RealtyModel):
    """Full detail for a verified inheritance lead."""

    id: UUID | None = response_field("inheritanceLeadId", "id", default=None)
    owner_name: str = response_field("ownerName", "OwnerName", default="")
    date_of_death: date | None = response_field("dateOfDeath", "DateOfDeath", default=None)
    address_line_1: str = response_field("address", "AddressLine1", default="")
    address_line_2: str = response_field("addressLine2", "AddressLine2", default="")
    city_name: str | None = response_field("cityName", "CityName", default=None)
    county_name: str | None = response_field("countyName", "CountyName", default=None)
    state_code: str | None = response_field("stateAbbreviation", "StateCode", default=None)
    postal_code: str = response_field("postalCode", "PostalCode", default="")
    score: float = 0.0
    rank: int | None = None
    status: int | str = ""
    is_archived: bool = response_field("isArchived", "IsArchived", default=False)
    is_contacted: bool = response_field("isContacted", "IsContacted", default=False)
    contacted_at: datetime | None = response_field("firstContactedAt", "ContactedAt", default=None)
    living_heirs: list[HeirDetail] = response_field("heirs", "LivingHeirs", default_factory=list)
    notes: list[LeadNote] = Field(default_factory=list)
    status_history: list[LeadStatusChange] = response_field("statusHistory", "StatusHistory", default_factory=list)
    tags: list[LeadTag] = Field(default_factory=list)
    created_at: datetime | None = response_field("createdAt", "CreatedAt", default=None)
    updated_at: datetime | None = response_field("updatedAt", "UpdatedAt", default=None)


class LeadDetail(RealtyModel):
    """Polymorphic lead detail for non-inheritance leads."""

    id: UUID | None = Field(default=None)
    lead_type: int | str = response_field("leadType", "LeadType", default="")
    foreclosure: dict[str, Any] | None = None
    collections: dict[str, Any] | None = None
    divorce: dict[str, Any] | None = None


class MyLeadStats(RealtyModel):
    """Dashboard summary statistics for leads."""

    total: int = response_field("totalLeads", "total", default=0)
    available: int = response_field("availableCount", "available", default=0)
    denied: int = response_field("deniedCount", "denied", default=0)
    in_contract: int = response_field("inContractCount", "inContract", default=0)
    bad_contact: int = response_field("badContactInfoCount", "badContact", default=0)
    completed: int = response_field("completedCount", "completed", default=0)
    cities_owned: int = response_field("citiesOwned", "CitiesOwned", default=0)


class LeadTagSuggestion(RealtyModel):
    """Autocomplete tag suggestion."""

    id: UUID | None = Field(default=None)
    name: str = response_field("displayName", "name", default="")
    color: str = ""
    usage_count: int = Field(alias="UsageCount", default=0)
