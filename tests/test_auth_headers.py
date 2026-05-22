"""Tests for auth header injection."""

from __future__ import annotations

import httpx
import pytest
import respx

from realtyleads import RealtyLeads


@pytest.fixture
def api_key():
    return "hlk_live_test_1234567890abcdef"


@respx.mock
def test_api_key_header_is_sent(api_key: str):
    """The X-Api-Key header should be set on every request."""
    route = respx.get(url__startswith="https://api.example.com/api/my-leads").mock(
        return_value=httpx.Response(200, json={"items": [], "totalCount": 0})
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    client.leads.list()

    assert route.called
    assert route.calls[0][0].headers["x-api-key"] == api_key


@respx.mock
def test_user_agent_header_is_sent(api_key: str):
    """The User-Agent header should identify the SDK."""
    route = respx.get(url__startswith="https://api.example.com/api/my-leads").mock(
        return_value=httpx.Response(200, json={"items": [], "totalCount": 0})
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    client.leads.list()

    assert route.called
    ua = route.calls[0][0].headers["user-agent"]
    assert ua.startswith("realtyleads-python/")


@respx.mock
def test_accept_header_is_json(api_key: str):
    """The Accept header should request JSON."""
    route = respx.get(url__startswith="https://api.example.com/api/my-leads").mock(
        return_value=httpx.Response(200, json={"items": [], "totalCount": 0})
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    client.leads.list()

    assert route.called
    assert route.calls[0][0].headers["accept"] == "application/json"


def test_missing_api_key_raises():
    """Missing API key should raise RealtyLeadsAuthError."""
    import os

    # Ensure env var is not set
    old = os.environ.pop("REALTYLEADS_API_KEY", None)
    try:
        from realtyleads import RealtyLeadsAuthError

        with pytest.raises(RealtyLeadsAuthError):
            RealtyLeads()
    finally:
        if old is not None:
            os.environ["REALTYLEADS_API_KEY"] = old


def test_env_api_key_is_used():
    """API key from environment variable should be used."""
    import os

    old = os.environ.get("REALTYLEADS_API_KEY")
    os.environ["REALTYLEADS_API_KEY"] = "hlk_live_from_env"
    try:
        client = RealtyLeads(base_url="https://api.example.com")
        assert client._transport.api_key == "hlk_live_from_env"
    finally:
        if old is not None:
            os.environ["REALTYLEADS_API_KEY"] = old
        else:
            os.environ.pop("REALTYLEADS_API_KEY", None)
