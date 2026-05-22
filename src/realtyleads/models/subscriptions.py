"""Subscription-related pydantic models."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from uuid import UUID

from pydantic import Field

from .common import RealtyModel, response_field


class SubscriptionPlan(str, Enum):
    """Subscription billing plan."""

    MONTHLY = "Monthly"
    ANNUAL = "Annual"


class SubscriptionStatus(str, Enum):
    """Subscription lifecycle status."""

    ACTIVE = "Active"
    CANCELLED = "Cancelled"
    PAST_DUE = "PastDue"


class StateSubscription(RealtyModel):
    """A user's subscription to a state."""

    id: UUID | None = Field(default=None)
    state_id: UUID | None = response_field("stateId", "StateId", default=None)
    state_name: str = response_field("stateName", "StateName", default="")
    plan: SubscriptionPlan | int | str = ""
    status: SubscriptionStatus | int | str = ""
    started_at: datetime | None = response_field("currentPeriodStart", "StartedAt", default=None)
    current_period_end: datetime | None = response_field("currentPeriodEnd", "CurrentPeriodEnd", default=None)
    cancel_at_period_end: bool = response_field("cancelAtPeriodEnd", "CancelAtPeriodEnd", default=False)


class AvailableState(RealtyModel):
    """Available state with lead counts and subscription status."""

    id: UUID | None = response_field("stateId", "id", default=None)
    name: str = ""
    abbreviation: str = ""
    verified_leads_count: int = response_field("activeLeadCount", "VerifiedLeadsCount", default=0)
    cities_count: int = response_field("cityCount", "CitiesCount", default=0)
    counties_count: int = response_field("countyCount", "CountiesCount", default=0)
    is_subscribed: bool = response_field("isSubscribed", "IsSubscribed", default=False)


class SeatInfo(RealtyModel):
    """Seat allocation info for a company."""

    total_seats: int = response_field("totalSeats", "TotalSeats", default=0)
    paid_seats: int = Field(alias="paidSeats", default=0)
    used_seats: int = response_field("usedSeats", "UsedSeats", default=0)
    available_seats: int = response_field("availableSeats", "AvailableSeats", default=0)
    max_seats: int = response_field("maxSeats", "MaxSeats", default=0)
