"""Lead resources for the RealtyLeads SDK.

Provides access to verified inheritance leads, lead detail, stats, and CRM actions.
"""

from __future__ import annotations

import builtins
from collections.abc import AsyncIterator, Iterator
from datetime import date, datetime
from typing import Any
from uuid import UUID

from .._pagination import AsyncPaginator, Page, Paginator
from .._transport import _AsyncTransport, _SyncTransport
from ..models.leads import (
    LeadDetail,
    LeadStatusChange,
    LeadTagSuggestion,
    MyLead,
    MyLeadDetail,
    MyLeadStats,
)


class LeadsResource:
    """Sync resource for lead operations."""

    def __init__(self, transport: _SyncTransport) -> None:
        self._transport = transport

    # --- Read operations ---

    def list(
        self,
        page: int = 1,
        page_size: int = 20,
        status: str | None = None,
        rank: int | None = None,
        workflow_tag_id: UUID | str | None = None,
        profile_tag_id: UUID | str | None = None,
        is_archived: bool | None = None,
        is_contacted: bool | None = None,
        freshness: str | None = None,
        freshness_sort: str | None = None,
        city: str | None = None,
        search: str | None = None,
        min_score: float | None = None,
        date_of_death_from: date | str | None = None,
        date_of_death_to: date | str | None = None,
        state_id: UUID | str | None = None,
        county_id: UUID | str | None = None,
        city_id: UUID | str | None = None,
        lead_types: list[str] | None = None,
    ) -> Page[MyLead]:
        """Get paginated verified leads.

        Returns a :class:`Page` of :class:`MyLead` objects.
        Use :meth:`iter_all` to iterate over all pages automatically.
        """
        params: dict[str, Any] = {
            "page": page,
            "pageSize": page_size,
        }

        if status is not None:
            params["status"] = status
        if rank is not None:
            params["rank"] = rank
        if workflow_tag_id is not None:
            params["workflowTagId"] = str(workflow_tag_id)
        if profile_tag_id is not None:
            params["profileTagId"] = str(profile_tag_id)
        if is_archived is not None:
            params["isArchived"] = is_archived
        if is_contacted is not None:
            params["isContacted"] = is_contacted
        if freshness is not None:
            params["freshness"] = freshness
        if freshness_sort is not None:
            params["freshnessSort"] = freshness_sort
        if city is not None:
            params["city"] = city
        if search is not None:
            params["search"] = search
        if min_score is not None:
            params["minScore"] = min_score
        if date_of_death_from is not None:
            params["dateOfDeathFrom"] = _format_date(date_of_death_from)
        if date_of_death_to is not None:
            params["dateOfDeathTo"] = _format_date(date_of_death_to)
        if state_id is not None:
            params["stateId"] = str(state_id)
        if county_id is not None:
            params["countyId"] = str(county_id)
        if city_id is not None:
            params["cityId"] = str(city_id)
        if lead_types is not None:
            params["leadTypes"] = ",".join(lead_types)

        response = self._transport.request("GET", "/api/my-leads", params=params)
        data = response.json()
        items = [MyLead.model_validate(item) for item in data.get("items", [])]
        return Page(items=items, total_count=int(data.get("totalCount", 0)))

    def iter_all(
        self,
        page_size: int = 100,
        **kwargs: Any,
    ) -> Iterator[MyLead]:
        """Iterate over all verified leads across all pages.

        Accepts the same filter kwargs as :meth:`list`.
        """
        paginator: Paginator[dict[str, Any]] = Paginator(
            self._transport,
            "/api/my-leads",
            params=_build_params(kwargs),
            page_size=page_size,
        )
        for raw_item in paginator:
            yield MyLead.model_validate(raw_item)

    def get(self, lead_id: UUID | str) -> MyLeadDetail:
        """Get full detail for a verified inheritance lead."""
        response = self._transport.request("GET", f"/api/my-leads/{lead_id}")
        return MyLeadDetail.model_validate(response.json())

    def get_generic(self, lead_id: UUID | str) -> LeadDetail:
        """Get polymorphic detail for a non-inheritance lead (foreclosure/collections/divorce)."""
        response = self._transport.request("GET", f"/api/leads/{lead_id}")
        return LeadDetail.model_validate(response.json())

    def stats(self) -> MyLeadStats:
        """Get dashboard summary statistics."""
        response = self._transport.request("GET", "/api/my-leads/stats")
        return MyLeadStats.model_validate(response.json())

    # --- CRM actions ---

    def update_status(
        self,
        lead_id: UUID | str,
        status: str,
        reason: str | None = None,
    ) -> None:
        """Update the CRM status of a lead."""
        body: dict[str, Any] = {"status": status}
        if reason is not None:
            body["reason"] = reason
        self._transport.request("PUT", f"/api/my-leads/{lead_id}/status", json=body)

    def archive(self, lead_id: UUID | str) -> None:
        """Archive a lead."""
        self._transport.request("PUT", f"/api/my-leads/{lead_id}/archive")

    def unarchive(self, lead_id: UUID | str) -> None:
        """Unarchive a previously archived lead."""
        self._transport.request("PUT", f"/api/my-leads/{lead_id}/unarchive")

    def mark_contacted(
        self,
        lead_id: UUID | str,
        contacted_at: datetime | str | None = None,
    ) -> None:
        """Mark a lead as contacted."""
        body: dict[str, Any] = {}
        if contacted_at is not None:
            body["contactedAt"] = _format_datetime(contacted_at)
        self._transport.request("PUT", f"/api/my-leads/{lead_id}/contacted", json=body or None)

    def history(self, lead_id: UUID | str) -> builtins.list[LeadStatusChange]:
        """Get the status change audit trail for a lead."""
        response = self._transport.request("GET", f"/api/my-leads/{lead_id}/history")
        return [LeadStatusChange.model_validate(item) for item in response.json()]

    # --- Notes ---

    def notes_create(self, lead_id: UUID | str, content: str) -> None:
        """Add a note to a lead."""
        self._transport.request("POST", f"/api/my-leads/{lead_id}/notes", json={"content": content})

    def notes_update(self, lead_id: UUID | str, note_id: UUID | str, content: str) -> None:
        """Edit an existing note on a lead."""
        self._transport.request("PUT", f"/api/my-leads/{lead_id}/notes/{note_id}", json={"content": content})

    def notes_delete(self, lead_id: UUID | str, note_id: UUID | str) -> None:
        """Delete a note from a lead."""
        self._transport.request("DELETE", f"/api/my-leads/{lead_id}/notes/{note_id}")

    # --- Tags ---

    def tags_suggestions(
        self, query: str | None = None, limit: int = 20
    ) -> builtins.list[LeadTagSuggestion]:
        """Get tag autocomplete suggestions."""
        params: dict[str, Any] = {"limit": limit}
        if query:
            params["query"] = query
        response = self._transport.request("GET", "/api/my-leads/tags/suggestions", params=params)
        return [LeadTagSuggestion.model_validate(item) for item in response.json()]

    def tags_assign(self, lead_id: UUID | str, tag_definition_id: UUID | str, content: str | None = None) -> None:
        """Assign a tag to a lead."""
        body: dict[str, Any] = {"tagDefinitionId": str(tag_definition_id)}
        if content is not None:
            body["content"] = content
        self._transport.request("POST", f"/api/my-leads/{lead_id}/tags", json=body)

    def tags_remove(self, lead_id: UUID | str, tag_definition_id: UUID | str) -> None:
        """Remove a tag from a lead."""
        self._transport.request("DELETE", f"/api/my-leads/{lead_id}/tags/{tag_definition_id}")


class AsyncLeadsResource:
    """Async resource for lead operations."""

    def __init__(self, transport: _AsyncTransport) -> None:
        self._transport = transport

    async def list(
        self,
        page: int = 1,
        page_size: int = 20,
        status: str | None = None,
        rank: int | None = None,
        workflow_tag_id: UUID | str | None = None,
        profile_tag_id: UUID | str | None = None,
        is_archived: bool | None = None,
        is_contacted: bool | None = None,
        freshness: str | None = None,
        freshness_sort: str | None = None,
        city: str | None = None,
        search: str | None = None,
        min_score: float | None = None,
        date_of_death_from: date | str | None = None,
        date_of_death_to: date | str | None = None,
        state_id: UUID | str | None = None,
        county_id: UUID | str | None = None,
        city_id: UUID | str | None = None,
        lead_types: list[str] | None = None,
    ) -> Page[MyLead]:
        """Get paginated verified leads (async)."""
        params: dict[str, Any] = {
            "page": page,
            "pageSize": page_size,
        }

        if status is not None:
            params["status"] = status
        if rank is not None:
            params["rank"] = rank
        if workflow_tag_id is not None:
            params["workflowTagId"] = str(workflow_tag_id)
        if profile_tag_id is not None:
            params["profileTagId"] = str(profile_tag_id)
        if is_archived is not None:
            params["isArchived"] = is_archived
        if is_contacted is not None:
            params["isContacted"] = is_contacted
        if freshness is not None:
            params["freshness"] = freshness
        if freshness_sort is not None:
            params["freshnessSort"] = freshness_sort
        if city is not None:
            params["city"] = city
        if search is not None:
            params["search"] = search
        if min_score is not None:
            params["minScore"] = min_score
        if date_of_death_from is not None:
            params["dateOfDeathFrom"] = _format_date(date_of_death_from)
        if date_of_death_to is not None:
            params["dateOfDeathTo"] = _format_date(date_of_death_to)
        if state_id is not None:
            params["stateId"] = str(state_id)
        if county_id is not None:
            params["countyId"] = str(county_id)
        if city_id is not None:
            params["cityId"] = str(city_id)
        if lead_types is not None:
            params["leadTypes"] = ",".join(lead_types)

        response = await self._transport.request("GET", "/api/my-leads", params=params)
        data = response.json()
        items = [MyLead.model_validate(item) for item in data.get("items", [])]
        return Page(items=items, total_count=int(data.get("totalCount", 0)))

    async def iter_all(
        self,
        page_size: int = 100,
        **kwargs: Any,
    ) -> AsyncIterator[MyLead]:
        """Iterate over all verified leads across all pages (async)."""
        paginator: AsyncPaginator[dict[str, Any]] = AsyncPaginator(
            self._transport,
            "/api/my-leads",
            params=_build_params(kwargs),
            page_size=page_size,
        )
        async for raw_item in paginator:
            yield MyLead.model_validate(raw_item)

    async def get(self, lead_id: UUID | str) -> MyLeadDetail:
        """Get full detail for a verified inheritance lead (async)."""
        response = await self._transport.request("GET", f"/api/my-leads/{lead_id}")
        return MyLeadDetail.model_validate(response.json())

    async def get_generic(self, lead_id: UUID | str) -> LeadDetail:
        """Get polymorphic detail for a non-inheritance lead (async)."""
        response = await self._transport.request("GET", f"/api/leads/{lead_id}")
        return LeadDetail.model_validate(response.json())

    async def stats(self) -> MyLeadStats:
        """Get dashboard summary statistics (async)."""
        response = await self._transport.request("GET", "/api/my-leads/stats")
        return MyLeadStats.model_validate(response.json())

    async def update_status(
        self,
        lead_id: UUID | str,
        status: str,
        reason: str | None = None,
    ) -> None:
        """Update the CRM status of a lead (async)."""
        body: dict[str, Any] = {"status": status}
        if reason is not None:
            body["reason"] = reason
        await self._transport.request("PUT", f"/api/my-leads/{lead_id}/status", json=body)

    async def archive(self, lead_id: UUID | str) -> None:
        """Archive a lead (async)."""
        await self._transport.request("PUT", f"/api/my-leads/{lead_id}/archive")

    async def unarchive(self, lead_id: UUID | str) -> None:
        """Unarchive a previously archived lead (async)."""
        await self._transport.request("PUT", f"/api/my-leads/{lead_id}/unarchive")

    async def mark_contacted(
        self,
        lead_id: UUID | str,
        contacted_at: datetime | str | None = None,
    ) -> None:
        """Mark a lead as contacted (async)."""
        body: dict[str, Any] = {}
        if contacted_at is not None:
            body["contactedAt"] = _format_datetime(contacted_at)
        await self._transport.request("PUT", f"/api/my-leads/{lead_id}/contacted", json=body or None)

    async def history(self, lead_id: UUID | str) -> builtins.list[LeadStatusChange]:
        """Get the status change audit trail for a lead (async)."""
        response = await self._transport.request("GET", f"/api/my-leads/{lead_id}/history")
        return [LeadStatusChange.model_validate(item) for item in response.json()]

    async def notes_create(self, lead_id: UUID | str, content: str) -> None:
        """Add a note to a lead (async)."""
        await self._transport.request("POST", f"/api/my-leads/{lead_id}/notes", json={"content": content})

    async def notes_update(self, lead_id: UUID | str, note_id: UUID | str, content: str) -> None:
        """Edit an existing note on a lead (async)."""
        await self._transport.request("PUT", f"/api/my-leads/{lead_id}/notes/{note_id}", json={"content": content})

    async def notes_delete(self, lead_id: UUID | str, note_id: UUID | str) -> None:
        """Delete a note from a lead (async)."""
        await self._transport.request("DELETE", f"/api/my-leads/{lead_id}/notes/{note_id}")

    async def tags_suggestions(
        self, query: str | None = None, limit: int = 20
    ) -> builtins.list[LeadTagSuggestion]:
        """Get tag autocomplete suggestions (async)."""
        params: dict[str, Any] = {"limit": limit}
        if query:
            params["query"] = query
        response = await self._transport.request("GET", "/api/my-leads/tags/suggestions", params=params)
        return [LeadTagSuggestion.model_validate(item) for item in response.json()]

    async def tags_assign(self, lead_id: UUID | str, tag_definition_id: UUID | str, content: str | None = None) -> None:
        """Assign a tag to a lead (async)."""
        body: dict[str, Any] = {"tagDefinitionId": str(tag_definition_id)}
        if content is not None:
            body["content"] = content
        await self._transport.request("POST", f"/api/my-leads/{lead_id}/tags", json=body)

    async def tags_remove(self, lead_id: UUID | str, tag_definition_id: UUID | str) -> None:
        """Remove a tag from a lead (async)."""
        await self._transport.request("DELETE", f"/api/my-leads/{lead_id}/tags/{tag_definition_id}")


# --- Helpers ---

def _format_date(value: date | str) -> str:
    if isinstance(value, date):
        return value.isoformat()
    return str(value)


def _format_datetime(value: datetime | str) -> str:
    if isinstance(value, datetime):
        return value.isoformat()
    return str(value)


def _build_params(kwargs: dict[str, Any]) -> dict[str, Any]:
    """Convert snake_case kwargs to camelCase API params."""
    param_map = {
        "status": "status",
        "rank": "rank",
        "workflow_tag_id": "workflowTagId",
        "profile_tag_id": "profileTagId",
        "is_archived": "isArchived",
        "is_contacted": "isContacted",
        "freshness": "freshness",
        "freshness_sort": "freshnessSort",
        "city": "city",
        "search": "search",
        "min_score": "minScore",
        "date_of_death_from": "dateOfDeathFrom",
        "date_of_death_to": "dateOfDeathTo",
        "state_id": "stateId",
        "county_id": "countyId",
        "city_id": "cityId",
        "lead_types": "leadTypes",
    }
    result: dict[str, Any] = {}
    for key, value in kwargs.items():
        if value is None:
            continue
        api_key = param_map.get(key, key)
        if isinstance(value, list):
            result[api_key] = ",".join(str(v) for v in value)
        elif isinstance(value, UUID):
            result[api_key] = str(value)
        else:
            result[api_key] = value
    return result


# --- Helpers are defined above, no extra imports needed ---
