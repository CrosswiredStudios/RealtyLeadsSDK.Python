"""Tests for error handling and typed exceptions."""

from __future__ import annotations

import httpx
import pytest
import respx

from realtyleads import (
    RealtyLeads,
    RealtyLeadsAPIError,
    RealtyLeadsAuthError,
    RealtyLeadsForbiddenError,
    RealtyLeadsNotFoundError,
    RealtyLeadsRateLimitError,
)


@pytest.fixture
def api_key():
    return "hlk_live_test_errors"


@respx.mock
def test_401_raises_auth_error(api_key: str):
    """HTTP 401 should raise RealtyLeadsAuthError."""
    respx.get("https://api.example.com/api/my-leads").mock(
        return_value=httpx.Response(401, json={"message": "Invalid API key"})
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    with pytest.raises(RealtyLeadsAuthError, match="Invalid API key"):
        client.leads.list()


@respx.mock
def test_403_raises_forbidden_error(api_key: str):
    """HTTP 403 should raise RealtyLeadsForbiddenError."""
    respx.get("https://api.example.com/api/my-leads").mock(
        return_value=httpx.Response(403, json={"message": "Access denied"})
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    with pytest.raises(RealtyLeadsForbiddenError, match="Access denied"):
        client.leads.list()


@respx.mock
def test_404_raises_not_found_error(api_key: str):
    """HTTP 404 should raise RealtyLeadsNotFoundError."""
    respx.get("https://api.example.com/api/my-leads/nonexistent-id").mock(
        return_value=httpx.Response(404, json={"message": "Lead not found"})
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    with pytest.raises(RealtyLeadsNotFoundError, match="Lead not found"):
        client.leads.get("nonexistent-id")


@respx.mock
def test_429_raises_rate_limit_error_with_metadata(api_key: str):
    """HTTP 429 should raise RealtyLeadsRateLimitError with retry metadata."""
    respx.get("https://api.example.com/api/my-leads").mock(
        return_value=httpx.Response(
            429,
            json={"message": "Rate limit exceeded"},
            headers={
                "Retry-After": "30",
                "X-RateLimit-Limit": "60",
                "X-RateLimit-Remaining": "0",
            },
        )
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com", max_retries=0)
    with pytest.raises(RealtyLeadsRateLimitError) as exc_info:
        client.leads.list()

    err = exc_info.value
    assert err.retry_after == 30
    assert err.limit == 60
    assert err.remaining == 0


@respx.mock
def test_500_raises_api_error(api_key: str):
    """HTTP 500 should raise RealtyLeadsAPIError."""
    respx.get("https://api.example.com/api/my-leads").mock(
        return_value=httpx.Response(500, json={"message": "Internal server error"})
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com", max_retries=0)
    with pytest.raises(RealtyLeadsAPIError, match="Internal server error"):
        client.leads.list()


@respx.mock
def test_error_message_fallback_to_text(api_key: str):
    """When response is not JSON, error message should fall back to text."""
    respx.get("https://api.example.com/api/my-leads").mock(
        return_value=httpx.Response(500, text="Server crashed")
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com", max_retries=0)
    with pytest.raises(RealtyLeadsAPIError, match="Server crashed"):
        client.leads.list()


@respx.mock
def test_retry_on_429_then_succeeds(api_key: str):
    """A 429 followed by a 200 should succeed after retry."""
    route = respx.get("https://api.example.com/api/my-leads")
    route.side_effect = [
        httpx.Response(429, headers={"Retry-After": "0"}),
        httpx.Response(200, json={"items": [], "totalCount": 0}),
    ]

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com", max_retries=1)
    page = client.leads.list()

    assert len(page.items) == 0
    assert route.call_count == 2
