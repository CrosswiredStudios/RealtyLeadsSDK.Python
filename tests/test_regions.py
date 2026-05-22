"""Tests for region resource operations."""

from __future__ import annotations

import httpx
import pytest
import respx

from realtyleads import RealtyLeads

# Valid UUID strings for mock data
STATE_ID_TX = "11111111-1111-1111-1111-111111111111"
STATE_ID_CA = "22222222-2222-2222-2222-222222222222"
COUNTY_ID_1 = "33333333-3333-3333-3333-333333333333"
COUNTY_ID_2 = "44444444-4444-4444-4444-444444444444"
CITY_ID_1 = "55555555-5555-5555-5555-555555555555"


@pytest.fixture
def api_key():
    return "hlk_live_test_regions"


@respx.mock
def test_list_states(api_key: str):
    """states() should return a list of State models."""
    mock_states = [
        {"id": STATE_ID_TX, "name": "Texas", "abbreviation": "TX", "FipsCode": "48", "IsActive": True},
        {"id": STATE_ID_CA, "name": "California", "abbreviation": "CA", "FipsCode": "06", "IsActive": True},
    ]

    respx.get("https://api.example.com/api/regions/states").mock(
        return_value=httpx.Response(200, json=mock_states)
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    states = client.regions.states()

    assert len(states) == 2
    assert states[0].abbreviation == "TX"


@respx.mock
def test_get_state_by_abbreviation(api_key: str):
    """state('TX') should return a State model."""
    mock_state = {"id": STATE_ID_TX, "name": "Texas", "abbreviation": "TX", "FipsCode": "48"}

    respx.get("https://api.example.com/api/regions/states/TX").mock(
        return_value=httpx.Response(200, json=mock_state)
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    state = client.regions.state("TX")

    assert state is not None
    assert state.name == "Texas"


@respx.mock
def test_get_state_not_found_returns_none(api_key: str):
    """state('XX') should return None for non-existent states."""
    respx.get("https://api.example.com/api/regions/states/XX").mock(
        return_value=httpx.Response(404, json={"message": "Not found"})
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    result = client.regions.state("XX")

    assert result is None


@respx.mock
def test_list_counties(api_key: str):
    """counties('TX') should return a list of County models."""
    mock_counties = [
        {"id": COUNTY_ID_1, "name": "Harris", "FipsCode": "48201"},
        {"id": COUNTY_ID_2, "name": "Dallas", "FipsCode": "48113"},
    ]

    respx.get("https://api.example.com/api/regions/states/TX/counties").mock(
        return_value=httpx.Response(200, json=mock_counties)
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    counties = client.regions.counties("TX")

    assert len(counties) == 2


@respx.mock
def test_search_regions(api_key: str):
    """search() should return a RegionSearchResult."""
    mock_result = {
        "query": "Houston",
        "cities": [{"id": CITY_ID_1, "name": "Houston", "countyId": COUNTY_ID_1}],
        "states": [],
        "counties": [],
    }

    respx.get("https://api.example.com/api/regions/search").mock(
        return_value=httpx.Response(200, json=mock_result)
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    result = client.regions.search("Houston", type="city")

    assert result.query == "Houston"
    assert len(result.cities) == 1


@respx.mock
def test_lookup_fips(api_key: str):
    """lookup_fips() should return FipsLookupResult."""
    mock_result = {
        "FipsCode": "48201",
        "county": {"id": COUNTY_ID_1, "name": "Harris"},
        "state": {"abbreviation": "TX"},
    }

    respx.get("https://api.example.com/api/regions/lookup/fips/48201").mock(
        return_value=httpx.Response(200, json=mock_result)
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    result = client.regions.lookup_fips("48201")

    assert result is not None


@respx.mock
def test_region_stats(api_key: str):
    """stats() should return RegionStats."""
    mock_stats = {"TotalStates": 50, "TotalCounties": 3143, "TotalCities": 19495}

    respx.get("https://api.example.com/api/regions/stats").mock(
        return_value=httpx.Response(200, json=mock_stats)
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    stats = client.regions.stats()

    assert stats.total_states == 50
