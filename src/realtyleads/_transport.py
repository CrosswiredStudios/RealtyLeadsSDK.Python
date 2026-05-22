"""HTTP transport layer for the RealtyLeads SDK.

Provides both sync and async HTTP clients with automatic auth header injection,
retry logic for transient errors, and typed exception raising.
"""

from __future__ import annotations

import time
from typing import Any

import httpx
from httpx import TimeoutException

from ._config import (
    API_KEY_HEADER,
    RETRYABLE_STATUS_CODES,
    USER_AGENT,
)
from ._errors import (
    RealtyLeadsAPIError,
    RealtyLeadsAuthError,
    RealtyLeadsForbiddenError,
    RealtyLeadsNotFoundError,
    RealtyLeadsRateLimitError,
    RealtyLeadsTimeoutError,
)


def _resolve_api_key(api_key: str | None) -> str:
    """Resolve API key from constructor arg or environment variable."""
    import os

    if api_key:
        return api_key
    env_val = os.environ.get("REALTYLEADS_API_KEY")
    if env_val:
        return env_val
    raise RealtyLeadsAuthError(
        "No API key provided. Set REALTYLEADS_API_KEY or pass api_key to the client."
    )


def _resolve_base_url(base_url: str | None) -> str:
    """Resolve base URL from constructor arg or environment variable."""
    import os

    if base_url:
        return base_url.rstrip("/")
    env_val = os.environ.get("REALTYLEADS_BASE_URL")
    if env_val:
        return env_val.rstrip("/")
    from ._config import DEFAULT_BASE_URL

    return DEFAULT_BASE_URL


def _raise_for_response(response: httpx.Response) -> None:
    """Raise a typed SDK exception for non-2xx responses."""
    status = response.status_code

    if status == 401:
        msg = _extract_error_message(response) or "Authentication failed. Check your API key."
        raise RealtyLeadsAuthError(msg)

    if status == 403:
        msg = _extract_error_message(response) or "Forbidden. Your API key lacks permission for this resource."
        raise RealtyLeadsForbiddenError(msg)

    if status == 404:
        msg = _extract_error_message(response) or "Resource not found."
        raise RealtyLeadsNotFoundError(msg)

    if status == 429:
        retry_after = int(response.headers.get("Retry-After", 0))
        limit = int(response.headers.get("X-RateLimit-Limit", 0))
        remaining = int(response.headers.get("X-RateLimit-Remaining", 0))
        msg = _extract_error_message(response) or "Rate limit exceeded."
        raise RealtyLeadsRateLimitError(msg, retry_after=retry_after, limit=limit, remaining=remaining)

    if status >= 400:
        msg = _extract_error_message(response) or f"API error (HTTP {status})"
        raise RealtyLeadsAPIError(msg, status_code=status, response=response)


def _extract_error_message(response: httpx.Response) -> str | None:
    """Extract a human-readable error message from the response body."""
    try:
        data = response.json()
        if isinstance(data, dict):
            return data.get("message") or data.get("error") or data.get("title")
    except Exception:
        pass
    text = response.text.strip()
    return text if text else None


class _SyncTransport:
    """Synchronous HTTP transport with retry logic."""

    def __init__(
        self,
        *,
        api_key: str | None,
        base_url: str | None,
        timeout: float | httpx.Timeout,
        max_retries: int,
    ) -> None:
        self.api_key = _resolve_api_key(api_key)
        self.base_url = _resolve_base_url(base_url)
        self.max_retries = max_retries

        if isinstance(timeout, int | float):
            timeout = httpx.Timeout(float(timeout))

        self._client = httpx.Client(
            base_url=self.base_url,
            timeout=timeout,
            headers={
                API_KEY_HEADER: self.api_key,
                "User-Agent": USER_AGENT,
                "Accept": "application/json",
            },
        )

    def request(self, method: str, path: str, **kwargs: Any) -> httpx.Response:
        """Execute an HTTP request with retry logic."""
        last_error: Exception | None = None

        for attempt in range(self.max_retries + 1):
            try:
                response = self._client.request(method, path, **kwargs)
            except TimeoutException as exc:
                raise RealtyLeadsTimeoutError(f"Request timed out: {method} {path}") from exc
            except httpx.NetworkError as exc:
                last_error = exc
                continue

            if response.status_code in RETRYABLE_STATUS_CODES and attempt < self.max_retries:
                retry_after = int(response.headers.get("Retry-After", 1))
                time.sleep(retry_after)
                continue

            if response.status_code >= 400:
                _raise_for_response(response)

            return response

        raise RealtyLeadsAPIError(f"Request failed after {self.max_retries + 1} attempts") from last_error

    def close(self) -> None:
        self._client.close()


class _AsyncTransport:
    """Asynchronous HTTP transport with retry logic."""

    def __init__(
        self,
        *,
        api_key: str | None,
        base_url: str | None,
        timeout: float | httpx.Timeout,
        max_retries: int,
    ) -> None:
        self.api_key = _resolve_api_key(api_key)
        self.base_url = _resolve_base_url(base_url)
        self.max_retries = max_retries

        if isinstance(timeout, int | float):
            timeout = httpx.Timeout(float(timeout))

        self._client = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=timeout,
            headers={
                API_KEY_HEADER: self.api_key,
                "User-Agent": USER_AGENT,
                "Accept": "application/json",
            },
        )

    async def request(self, method: str, path: str, **kwargs: Any) -> httpx.Response:
        """Execute an async HTTP request with retry logic."""
        import asyncio

        last_error: Exception | None = None

        for attempt in range(self.max_retries + 1):
            try:
                response = await self._client.request(method, path, **kwargs)
            except TimeoutException as exc:
                raise RealtyLeadsTimeoutError(f"Request timed out: {method} {path}") from exc
            except httpx.NetworkError as exc:
                last_error = exc
                continue

            if response.status_code in RETRYABLE_STATUS_CODES and attempt < self.max_retries:
                retry_after = int(response.headers.get("Retry-After", 1))
                await asyncio.sleep(retry_after)
                continue

            if response.status_code >= 400:
                _raise_for_response(response)

            return response

        raise RealtyLeadsAPIError(f"Request failed after {self.max_retries + 1} attempts") from last_error

    async def close(self) -> None:
        await self._client.aclose()
