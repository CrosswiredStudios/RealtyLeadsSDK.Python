"""Region resources for the RealtyLeads SDK.

Provides access to states, counties, cities, FIPS lookup, and region search.
"""

from __future__ import annotations

from typing import Any
from uuid import UUID

from .._transport import _AsyncTransport, _SyncTransport
from ..models.regions import (
    City,
    County,
    CountyDetail,
    FipsLookupResult,
    RegionSearchResult,
    RegionStats,
    State,
)


class RegionsResource:
    """Sync resource for region operations."""

    def __init__(self, transport: _SyncTransport) -> None:
        self._transport = transport

    # --- States ---

    def states(self, active_only: bool = True) -> list[State]:
        """Get all states, optionally filtered to active only."""
        response = self._transport.request("GET", "/api/regions/states", params={"activeOnly": active_only})
        return [State.model_validate(item) for item in response.json()]

    def state(self, id_or_abbreviation: UUID | str) -> State | None:
        """Get a state by GUID, abbreviation (e.g. "TX"), or FIPS code."""
        try:
            response = self._transport.request("GET", f"/api/regions/states/{id_or_abbreviation}")
            return State.model_validate(response.json())
        except Exception as exc:
            from .._errors import RealtyLeadsNotFoundError

            if isinstance(exc, RealtyLeadsNotFoundError):
                return None
            raise

    def state_lookup(self, active_only: bool = True) -> list[State]:
        """Get lightweight state lookup data without lead-count aggregation."""
        response = self._transport.request("GET", "/api/regions/lookup/states", params={"activeOnly": active_only})
        return [State.model_validate(item) for item in response.json()]

    # --- Counties ---

    def counties(self, state_id_or_abbreviation: UUID | str, active_only: bool = True) -> list[County]:
        """Get all counties in a state."""
        response = self._transport.request(
            "GET",
            f"/api/regions/states/{state_id_or_abbreviation}/counties",
            params={"activeOnly": active_only},
        )
        return [County.model_validate(item) for item in response.json()]

    def county(self, id_or_fips: UUID | str) -> CountyDetail | None:
        """Get a county by GUID or 5-digit FIPS code."""
        try:
            response = self._transport.request("GET", f"/api/regions/counties/{id_or_fips}")
            return CountyDetail.model_validate(response.json())
        except Exception as exc:
            from .._errors import RealtyLeadsNotFoundError

            if isinstance(exc, RealtyLeadsNotFoundError):
                return None
            raise

    def county_lookup(self, state_id_or_abbreviation: UUID | str, active_only: bool = True) -> list[County]:
        """Get lightweight county lookup data without lead-count aggregation."""
        response = self._transport.request(
            "GET",
            f"/api/regions/lookup/states/{state_id_or_abbreviation}/counties",
            params={"activeOnly": active_only},
        )
        return [County.model_validate(item) for item in response.json()]

    # --- Cities ---

    def cities(self, county_id_or_fips: UUID | str, active_only: bool = True) -> list[City]:
        """Get all cities in a county."""
        response = self._transport.request(
            "GET",
            f"/api/regions/counties/{county_id_or_fips}/cities",
            params={"activeOnly": active_only},
        )
        return [City.model_validate(item) for item in response.json()]

    def city_lookup(self, county_id_or_fips: UUID | str, active_only: bool = True) -> list[City]:
        """Get lightweight city lookup data without lead-count aggregation."""
        response = self._transport.request(
            "GET",
            f"/api/regions/lookup/counties/{county_id_or_fips}/cities",
            params={"activeOnly": active_only},
        )
        return [City.model_validate(item) for item in response.json()]

    # --- Search & FIPS ---

    def search(
        self,
        query: str,
        type: str = "all",
        limit: int = 10,
        state_filter: str | None = None,
    ) -> RegionSearchResult:
        """Full-text search across states, counties, and cities."""
        params: dict[str, Any] = {
            "q": query,
            "type": type,
            "limit": limit,
        }
        if state_filter is not None:
            params["stateFilter"] = state_filter

        response = self._transport.request("GET", "/api/regions/search", params=params)
        return RegionSearchResult.model_validate(response.json())

    def lookup_fips(self, fips_code: str) -> FipsLookupResult | None:
        """Lookup a region by FIPS code. 2-digit returns state, 5-digit returns county+state."""
        try:
            response = self._transport.request("GET", f"/api/regions/lookup/fips/{fips_code}")
            return FipsLookupResult.model_validate(response.json())
        except Exception as exc:
            from .._errors import RealtyLeadsNotFoundError

            if isinstance(exc, RealtyLeadsNotFoundError):
                return None
            raise

    def stats(self) -> RegionStats:
        """Get aggregate region statistics."""
        response = self._transport.request("GET", "/api/regions/stats")
        return RegionStats.model_validate(response.json())


class AsyncRegionsResource:
    """Async resource for region operations."""

    def __init__(self, transport: _AsyncTransport) -> None:
        self._transport = transport

    async def states(self, active_only: bool = True) -> list[State]:
        """Get all states (async)."""
        response = await self._transport.request("GET", "/api/regions/states", params={"activeOnly": active_only})
        return [State.model_validate(item) for item in response.json()]

    async def state(self, id_or_abbreviation: UUID | str) -> State | None:
        """Get a state by GUID, abbreviation, or FIPS (async)."""
        try:
            response = await self._transport.request("GET", f"/api/regions/states/{id_or_abbreviation}")
            return State.model_validate(response.json())
        except Exception as exc:
            from .._errors import RealtyLeadsNotFoundError

            if isinstance(exc, RealtyLeadsNotFoundError):
                return None
            raise

    async def state_lookup(self, active_only: bool = True) -> list[State]:
        """Get lightweight state lookup (async)."""
        response = await self._transport.request(
            "GET", "/api/regions/lookup/states", params={"activeOnly": active_only}
        )
        return [State.model_validate(item) for item in response.json()]

    async def counties(self, state_id_or_abbreviation: UUID | str, active_only: bool = True) -> list[County]:
        """Get all counties in a state (async)."""
        response = await self._transport.request(
            "GET",
            f"/api/regions/states/{state_id_or_abbreviation}/counties",
            params={"activeOnly": active_only},
        )
        return [County.model_validate(item) for item in response.json()]

    async def county(self, id_or_fips: UUID | str) -> CountyDetail | None:
        """Get a county by GUID or FIPS (async)."""
        try:
            response = await self._transport.request("GET", f"/api/regions/counties/{id_or_fips}")
            return CountyDetail.model_validate(response.json())
        except Exception as exc:
            from .._errors import RealtyLeadsNotFoundError

            if isinstance(exc, RealtyLeadsNotFoundError):
                return None
            raise

    async def county_lookup(self, state_id_or_abbreviation: UUID | str, active_only: bool = True) -> list[County]:
        """Get lightweight county lookup (async)."""
        response = await self._transport.request(
            "GET",
            f"/api/regions/lookup/states/{state_id_or_abbreviation}/counties",
            params={"activeOnly": active_only},
        )
        return [County.model_validate(item) for item in response.json()]

    async def cities(self, county_id_or_fips: UUID | str, active_only: bool = True) -> list[City]:
        """Get all cities in a county (async)."""
        response = await self._transport.request(
            "GET",
            f"/api/regions/counties/{county_id_or_fips}/cities",
            params={"activeOnly": active_only},
        )
        return [City.model_validate(item) for item in response.json()]

    async def city_lookup(self, county_id_or_fips: UUID | str, active_only: bool = True) -> list[City]:
        """Get lightweight city lookup (async)."""
        response = await self._transport.request(
            "GET",
            f"/api/regions/lookup/counties/{county_id_or_fips}/cities",
            params={"activeOnly": active_only},
        )
        return [City.model_validate(item) for item in response.json()]

    async def search(
        self,
        query: str,
        type: str = "all",
        limit: int = 10,
        state_filter: str | None = None,
    ) -> RegionSearchResult:
        """Full-text region search (async)."""
        params: dict[str, Any] = {"q": query, "type": type, "limit": limit}
        if state_filter is not None:
            params["stateFilter"] = state_filter

        response = await self._transport.request("GET", "/api/regions/search", params=params)
        return RegionSearchResult.model_validate(response.json())

    async def lookup_fips(self, fips_code: str) -> FipsLookupResult | None:
        """FIPS code lookup (async)."""
        try:
            response = await self._transport.request("GET", f"/api/regions/lookup/fips/{fips_code}")
            return FipsLookupResult.model_validate(response.json())
        except Exception as exc:
            from .._errors import RealtyLeadsNotFoundError

            if isinstance(exc, RealtyLeadsNotFoundError):
                return None
            raise

    async def stats(self) -> RegionStats:
        """Get aggregate region statistics (async)."""
        response = await self._transport.request("GET", "/api/regions/stats")
        return RegionStats.model_validate(response.json())
