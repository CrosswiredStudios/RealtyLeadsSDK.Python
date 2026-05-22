"""Pagination helpers for the RealtyLeads SDK.

The API returns paginated results wrapped in:
{
  "items": [...],
  "totalCount": N
}
"""

from __future__ import annotations

from collections.abc import AsyncIterator, Iterator
from typing import TYPE_CHECKING, Any, Generic, TypeVar

import httpx

if TYPE_CHECKING:
    from ._transport import _AsyncTransport, _SyncTransport

T = TypeVar("T")


class Page(Generic[T]):
    """A single page of results from a paginated API endpoint."""

    def __init__(self, items: list[T], total_count: int) -> None:
        self.items = items
        self.total_count = total_count

    @property
    def has_next(self) -> bool:
        """Whether more pages may exist (best-effort heuristic)."""
        return len(self.items) > 0


def _parse_page_response(response: httpx.Response, item_type: type[T]) -> Page[T]:
    """Parse a paginated API response into a Page object."""
    data = response.json()
    items_raw = data.get("items", [])
    total_count = int(data.get("totalCount", 0))

    # For now, return raw dicts; model conversion happens at the resource layer
    return Page(items=items_raw, total_count=total_count)


class Paginator(Generic[T]):
    """Sync iterator over all pages of a paginated endpoint."""

    def __init__(
        self,
        transport: _SyncTransport,
        path: str,
        params: dict[str, Any] | None = None,
        page_size: int = 100,
    ) -> None:
        self.transport = transport
        self.path = path
        self.params = dict(params or {})
        self.page_size = page_size

    def __iter__(self) -> Iterator[T]:
        page_num = 1
        while True:
            self.params["page"] = page_num
            self.params["pageSize"] = self.page_size

            response = self.transport.request("GET", self.path, params=self.params)
            data = response.json()
            items = data.get("items", [])
            total_count = int(data.get("totalCount", 0))

            if not items:
                break

            yield from items

            # Stop when we've fetched all items
            if page_num * self.page_size >= total_count:
                break

            page_num += 1


class AsyncPaginator(Generic[T]):
    """Async iterator over all pages of a paginated endpoint."""

    def __init__(
        self,
        transport: _AsyncTransport,
        path: str,
        params: dict[str, Any] | None = None,
        page_size: int = 100,
    ) -> None:
        self.transport = transport
        self.path = path
        self.params = dict(params or {})
        self.page_size = page_size

    async def __aiter__(self) -> AsyncIterator[T]:
        page_num = 1
        while True:
            self.params["page"] = page_num
            self.params["pageSize"] = self.page_size

            response = await self.transport.request("GET", self.path, params=self.params)
            data = response.json()
            items = data.get("items", [])
            total_count = int(data.get("totalCount", 0))

            if not items:
                break

            for item in items:
                yield item

            # Stop when we've fetched all items
            if page_num * self.page_size >= total_count:
                break

            page_num += 1
