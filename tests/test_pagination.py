"""Tests for pagination helpers."""

from __future__ import annotations

import httpx
import pytest
import respx

from realtyleads import RealtyLeads


@pytest.fixture
def api_key():
    return "hlk_live_test_pagination"


@respx.mock
def test_list_returns_page_with_items(api_key: str):
    """list() should return a Page with parsed items and total_count."""
    mock_data = {
        "items": [
            {"id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890", "OwnerName": "John Doe", "Score": 85.0},
            {"id": "b2c3d4e5-f6a7-8901-bcde-f12345678901", "OwnerName": "Jane Smith", "Score": 92.0},
        ],
        "totalCount": 2,
    }

    respx.get(url__startswith="https://api.example.com/api/my-leads").mock(
        return_value=httpx.Response(200, json=mock_data)
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    page = client.leads.list()

    assert len(page.items) == 2
    assert page.total_count == 2
    assert page.has_next is True


@respx.mock
def test_list_empty_page(api_key: str):
    """Empty results should return an empty Page."""
    respx.get(url__startswith="https://api.example.com/api/my-leads").mock(
        return_value=httpx.Response(200, json={"items": [], "totalCount": 0})
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    page = client.leads.list()

    assert len(page.items) == 0
    assert page.total_count == 0


@respx.mock
def test_iter_all_fetches_multiple_pages(api_key: str):
    """iter_all should paginate until all items are fetched."""
    # Single route with side_effect for multiple page responses
    route = respx.get(url__startswith="https://api.example.com/api/my-leads")
    route.side_effect = [
        # Page 1: 2 items, total 3
        httpx.Response(200, json={
            "items": [
                {"id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890", "OwnerName": "A"},
                {"id": "b2c3d4e5-f6a7-8901-bcde-f12345678901", "OwnerName": "B"},
            ],
            "totalCount": 3,
        }),
        # Page 2: 1 item (last page)
        httpx.Response(200, json={
            "items": [
                {"id": "c3d4e5f6-a7b8-9012-cdef-123456789012", "OwnerName": "C"},
            ],
            "totalCount": 3,
        }),
    ]

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    all_leads = list(client.leads.iter_all(page_size=2))

    assert len(all_leads) == 3


@respx.mock
def test_iter_all_stops_on_empty_page(api_key: str):
    """iter_all should stop when an empty page is returned."""
    respx.get("https://api.example.com/api/my-leads").mock(
        return_value=httpx.Response(200, json={"items": [], "totalCount": 0})
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    all_leads = list(client.leads.iter_all())

    assert len(all_leads) == 0
