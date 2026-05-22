"""Tests for lead resource operations."""

from __future__ import annotations

import httpx
import pytest
import respx

from realtyleads import RealtyLeads


@pytest.fixture
def api_key():
    return "hlk_live_test_leads"


@respx.mock
def test_list_with_filters(api_key: str):
    """list() should pass filter parameters correctly."""
    route = respx.get("https://api.example.com/api/my-leads").mock(
        return_value=httpx.Response(200, json={"items": [], "totalCount": 0})
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    client.leads.list(state_id="TX", status="available", min_score=75.0, page_size=50)

    assert route.called
    params = dict(route.calls[0][0].url.params)
    assert params.get("stateId") == "TX"
    assert params.get("status") == "available"
    assert params.get("minScore") == "75.0"
    assert params.get("pageSize") == "50"


@respx.mock
def test_get_lead_detail(api_key: str):
    """get() should return a MyLeadDetail with heirs."""
    mock_detail = {
        "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
        "OwnerName": "John Doe",
        "AddressLine1": "123 Main St",
        "CityName": "Houston",
        "StateCode": "TX",
        "Score": 88.5,
        "Status": "Available",
        "LivingHeirs": [
            {
                "id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
                "FullName": "Jane Doe",
                "Relationship": "Daughter",
            }
        ],
        "Notes": [],
        "StatusHistory": [],
    }

    respx.get("https://api.example.com/api/my-leads/a1b2c3d4-e5f6-7890-abcd-ef1234567890").mock(
        return_value=httpx.Response(200, json=mock_detail)
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    detail = client.leads.get("a1b2c3d4-e5f6-7890-abcd-ef1234567890")

    assert detail.owner_name == "John Doe"
    assert len(detail.living_heirs) == 1
    assert detail.living_heirs[0].full_name == "Jane Doe"


@respx.mock
def test_stats(api_key: str):
    """stats() should return MyLeadStats."""
    mock_stats = {
        "total": 150,
        "available": 80,
        "denied": 20,
        "inContract": 30,
        "badContact": 10,
        "completed": 10,
        "citiesOwned": 5,
    }

    respx.get("https://api.example.com/api/my-leads/stats").mock(
        return_value=httpx.Response(200, json=mock_stats)
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    stats = client.leads.stats()

    assert stats.total == 150
    assert stats.available == 80


@respx.mock
def test_update_status(api_key: str):
    """update_status() should send a PUT request with status and reason."""
    route = respx.put("https://api.example.com/api/my-leads/lead-123/status").mock(
        return_value=httpx.Response(204)
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    client.leads.update_status("lead-123", status="in_contract", reason="Interested.")

    assert route.called


@respx.mock
def test_archive_and_unarchive(api_key: str):
    """archive() and unarchive() should send PUT requests."""
    archive_route = respx.put("https://api.example.com/api/my-leads/lead-123/archive").mock(
        return_value=httpx.Response(204)
    )
    unarchive_route = respx.put("https://api.example.com/api/my-leads/lead-123/unarchive").mock(
        return_value=httpx.Response(204)
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    client.leads.archive("lead-123")
    client.leads.unarchive("lead-123")

    assert archive_route.called
    assert unarchive_route.called


@respx.mock
def test_notes_crud(api_key: str):
    """Notes create/update/delete should send correct requests."""
    respx.post("https://api.example.com/api/my-leads/lead-123/notes").mock(
        return_value=httpx.Response(204)
    )
    respx.put("https://api.example.com/api/my-leads/lead-123/notes/note-456").mock(
        return_value=httpx.Response(204)
    )
    respx.delete("https://api.example.com/api/my-leads/lead-123/notes/note-456").mock(
        return_value=httpx.Response(204)
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    client.leads.notes_create("lead-123", content="First note.")
    client.leads.notes_update("lead-123", "note-456", content="Updated note.")
    client.leads.notes_delete("lead-123", "note-456")


TAG_ID_1 = "11111111-1111-1111-1111-111111111111"
TAG_ID_2 = "22222222-2222-2222-2222-222222222222"
HIST_ID = "33333333-3333-3333-3333-333333333333"
LEAD_ID = "44444444-4444-4444-4444-444444444444"


@respx.mock
def test_tags_suggestions(api_key: str):
    """tags_suggestions() should return a list of suggestions."""
    mock_suggestions = [
        {"id": TAG_ID_1, "name": "Hot Lead", "color": "#FF0000", "usageCount": 42},
        {"id": TAG_ID_2, "name": "Follow Up", "color": "#00FF00", "usageCount": 15},
    ]

    respx.get("https://api.example.com/api/my-leads/tags/suggestions").mock(
        return_value=httpx.Response(200, json=mock_suggestions)
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    suggestions = client.leads.tags_suggestions(query="hot")

    assert len(suggestions) == 2
    assert suggestions[0].name == "Hot Lead"


@respx.mock
def test_history(api_key: str):
    """history() should return status change audit trail."""
    mock_history = [
        {
            "id": HIST_ID,
            "OldStatus": "Available",
            "NewStatus": "InContract",
            "ChangedAt": "2024-01-15T10:30:00Z",
        }
    ]

    respx.get(f"https://api.example.com/api/my-leads/{LEAD_ID}/history").mock(
        return_value=httpx.Response(200, json=mock_history)
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    history = client.leads.history(LEAD_ID)

    assert len(history) == 1
    assert history[0].new_status == "InContract"
