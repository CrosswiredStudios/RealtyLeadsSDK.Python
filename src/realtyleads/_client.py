"""Main client classes for the RealtyLeads SDK.

Provides both sync (:class:`RealtyLeads`) and async (:class:`AsyncRealtyLeads`) clients.
"""

from __future__ import annotations

import os
from typing import Any

import httpx

from ._config import DEFAULT_BASE_URL, DEFAULT_MAX_RETRIES, DEFAULT_TIMEOUT
from ._transport import _AsyncTransport, _SyncTransport
from .resources.exports import AsyncExportsResource, ExportsResource
from .resources.leads import AsyncLeadsResource, LeadsResource
from .resources.regions import AsyncRegionsResource, RegionsResource
from .resources.subscriptions import AsyncSubscriptionsResource, SubscriptionsResource


def _resolve_base_url_arg(base_url: str) -> str | None:
    """Return None if base_url is the default (so env var can override), else return it."""
    if base_url == DEFAULT_BASE_URL and os.environ.get("REALTYLEADS_BASE_URL"):
        return None
    return base_url


class RealtyLeads:
    """Synchronous client for the RealtyLeads API.

    Args:
        api_key: Your RealtyLeads API key (prefixed ``hlk_live_``).
            Falls back to the ``REALTYLEADS_API_KEY`` environment variable.
        base_url: Base URL for the API. Defaults to ``https://realtyleads.ai``.
        timeout: Request timeout in seconds, or an :class:`httpx.Timeout`.
        max_retries: Number of retries for transient HTTP errors.

    Example:

        >>> from realtyleads import RealtyLeads
        >>> client = RealtyLeads(api_key="hlk_live_...")
        >>> leads = client.leads.list(page_size=25)
    """

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float | httpx.Timeout = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
    ) -> None:
        self._transport = _SyncTransport(
            api_key=api_key,
            base_url=_resolve_base_url_arg(base_url),
            timeout=timeout,
            max_retries=max_retries,
        )

        # Resources
        self.leads = LeadsResource(self._transport)
        self.regions = RegionsResource(self._transport)
        self.exports = ExportsResource(self._transport)
        self.subscriptions = SubscriptionsResource(self._transport)

    def close(self) -> None:
        """Close the underlying HTTP client."""
        self._transport.close()

    def __enter__(self) -> RealtyLeads:
        return self

    def __exit__(self, *exc_info: Any) -> None:
        self.close()


class AsyncRealtyLeads:
    """Asynchronous client for the RealtyLeads API.

    Args:
        api_key: Your RealtyLeads API key (prefixed ``hlk_live_``).
            Falls back to the ``REALTYLEADS_API_KEY`` environment variable.
        base_url: Base URL for the API. Defaults to ``https://realtyleads.ai``.
        timeout: Request timeout in seconds, or an :class:`httpx.Timeout`.
        max_retries: Number of retries for transient HTTP errors.

    Example:

        >>> from realtyleads import AsyncRealtyLeads
        >>> async with AsyncRealtyLeads() as client:
        ...     leads = await client.leads.list(page_size=50)
    """

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float | httpx.Timeout = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
    ) -> None:
        self._transport = _AsyncTransport(
            api_key=api_key,
            base_url=_resolve_base_url_arg(base_url),
            timeout=timeout,
            max_retries=max_retries,
        )

        # Resources
        self.leads = AsyncLeadsResource(self._transport)
        self.regions = AsyncRegionsResource(self._transport)
        self.exports = AsyncExportsResource(self._transport)
        self.subscriptions = AsyncSubscriptionsResource(self._transport)

    async def close(self) -> None:
        """Close the underlying HTTP client."""
        await self._transport.close()

    async def __aenter__(self) -> AsyncRealtyLeads:
        return self

    async def __aexit__(self, *exc_info: Any) -> None:
        await self.close()
