"""Tests for subscription resource operations."""

from __future__ import annotations

import httpx
import pytest
import respx

from realtyleads import RealtyLeads

# Valid UUID strings for mock data
SUB_ID = "11111111-1111-1111-1111-111111111111"
STATE_ID_TX = "22222222-2222-2222-2222-222222222222"
STATE_ID_FL = "33333333-3333-3333-3333-333333333333"


@pytest.fixture
def api_key():
    return "hlk_live_test_subs"


@respx.mock
def test_list_subscriptions(api_key: str):
    """list() should return StateSubscription models."""
    mock_subs = [
        {
            "id": SUB_ID,
            "StateId": STATE_ID_TX,
            "StateName": "Texas",
            "plan": "Monthly",
            "status": "Active",
        }
    ]

    respx.get("https://api.example.com/api/subscriptions").mock(
        return_value=httpx.Response(200, json=mock_subs)
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    subs = client.subscriptions.list()

    assert len(subs) == 1
    assert subs[0].state_name == "Texas"


@respx.mock
def test_available_states(api_key: str):
    """available_states() should return AvailableState models."""
    mock_states = [
        {
            "id": STATE_ID_TX,
            "name": "Texas",
            "abbreviation": "TX",
            "VerifiedLeadsCount": 500,
            "IsSubscribed": True,
        },
        {
            "id": STATE_ID_FL,
            "name": "Florida",
            "abbreviation": "FL",
            "VerifiedLeadsCount": 300,
            "IsSubscribed": False,
        },
    ]

    respx.get("https://api.example.com/api/subscriptions/available-states").mock(
        return_value=httpx.Response(200, json=mock_states)
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    states = client.subscriptions.available_states()

    assert len(states) == 2
    assert any(s.abbreviation == "TX" for s in states)


@respx.mock
def test_seats(api_key: str):
    """seats() should return SeatInfo."""
    mock_seats = {
        "TotalSeats": 10,
        "UsedSeats": 3,
        "AvailableSeats": 7,
        "MaxSeats": 20,
    }

    respx.get("https://api.example.com/api/subscriptions/seats").mock(
        return_value=httpx.Response(200, json=mock_seats)
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    seats = client.subscriptions.seats()

    assert seats.total_seats == 10
    assert seats.available_seats == 7
