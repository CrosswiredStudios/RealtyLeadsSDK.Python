"""Region-related pydantic models."""

from __future__ import annotations

from uuid import UUID

from pydantic import Field

from .common import RealtyModel, response_field


class State(RealtyModel):
    """US state with optional lead counts."""

    id: UUID | None = Field(default=None)
    name: str = ""
    abbreviation: str = ""
    fips_code: str = response_field("fips", "FipsCode", default="")
    is_active: bool = response_field("isActive", "IsActive", default=True)
    verified_leads_count: int = response_field("leadCount", "VerifiedLeadsCount", default=0)


class County(RealtyModel):
    """County with optional lead counts."""

    id: UUID | None = Field(default=None)
    name: str = ""
    state_id: UUID | None = response_field("stateId", "StateId", default=None)
    fips_code: str = response_field("fullFips", "fips", "FipsCode", default="")
    is_active: bool = response_field("isActive", "IsActive", default=True)
    verified_leads_count: int = response_field("leadCount", "VerifiedLeadsCount", default=0)


class CountyDetail(County):
    """Extended county detail."""

    state_name: str | None = response_field("stateName", "StateName", default=None)
    cities_count: int = response_field("cityCount", "CitiesCount", default=0)


class City(RealtyModel):
    """City with optional lead counts."""

    id: UUID | None = Field(default=None)
    name: str = ""
    county_id: UUID | None = response_field("countyId", "CountyId", default=None)
    fips_code: str = response_field("placeFips", "FipsCode", default="")
    is_active: bool = response_field("isActive", "IsActive", default=True)
    verified_leads_count: int = response_field("leadCount", "VerifiedLeadsCount", default=0)


class RegionStats(RealtyModel):
    """Aggregate region statistics."""

    total_states: int = response_field("stateCount", "TotalStates", default=0)
    total_counties: int = response_field("countyCount", "TotalCounties", default=0)
    total_cities: int = response_field("cityCount", "TotalCities", default=0)


class RegionSearchResult(RealtyModel):
    """Full-text region search result."""

    query: str = ""
    states: list[State] = Field(default_factory=list)
    counties: list[County] = Field(default_factory=list)
    cities: list[City] = Field(default_factory=list)


class FipsLookupResult(RealtyModel):
    """FIPS code lookup result."""

    fips_code: str = response_field("fipsCode", "FipsCode", default="")
    state: State | None = None
    county: CountyDetail | None = None
