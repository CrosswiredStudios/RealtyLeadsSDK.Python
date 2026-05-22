"""Tests for export resource operations."""

from __future__ import annotations

import httpx
import pytest
import respx

from realtyleads import RealtyLeads


@pytest.fixture
def api_key():
    return "hlk_live_test_exports"


EXPORT_JOB_ID = "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
EXPORT_JOB_ID_2 = "b2c3d4e5-f6a7-8901-bcde-f12345678901"


@respx.mock
def test_create_export(api_key: str):
    """create() should POST and return an ExportJob."""
    mock_job = {
        "id": EXPORT_JOB_ID,
        "ExportType": "Realty",
        "status": "Pending",
        "createdAt": "2024-01-15T10:00:00Z",
    }

    respx.post("https://api.example.com/api/exports").mock(
        return_value=httpx.Response(202, json=mock_job)
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    job = client.exports.create(export_type="Realty", columns=["Name", "Address"])

    assert job.export_type == "Realty"


@respx.mock
def test_list_exports(api_key: str):
    """list() should return a list of ExportJob models."""
    mock_jobs = [
        {"id": EXPORT_JOB_ID, "ExportType": "Realty", "status": "Completed"},
        {"id": EXPORT_JOB_ID_2, "ExportType": "Leads", "status": "Pending"},
    ]

    respx.get("https://api.example.com/api/exports").mock(
        return_value=httpx.Response(200, json=mock_jobs)
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    jobs = client.exports.list()

    assert len(jobs) == 2


@respx.mock
def test_download_export(api_key: str, tmp_path):
    """download() should stream CSV to disk."""
    csv_content = "Name,Address\nJohn Doe,123 Main St\n"

    respx.get(f"https://api.example.com/api/exports/{EXPORT_JOB_ID}/download").mock(
        return_value=httpx.Response(200, content=csv_content.encode())
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    output_path = tmp_path / "export.csv"
    result = client.exports.download(EXPORT_JOB_ID, path=output_path)

    assert result == output_path
    assert output_path.read_text() == csv_content


@respx.mock
def test_wait_until_completed(api_key: str):
    """wait() should poll until the job is completed."""
    # First call: Pending, second call: Completed
    route = respx.get("https://api.example.com/api/exports")
    route.side_effect = [
        httpx.Response(200, json=[{"id": EXPORT_JOB_ID, "status": "Pending"}]),
        httpx.Response(200, json=[{"id": EXPORT_JOB_ID, "status": "Completed"}]),
    ]

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    job = client.exports.wait(EXPORT_JOB_ID, poll_interval=0.01)

    assert str(job.status).lower() == "completed"


@respx.mock
def test_wait_raises_on_failure(api_key: str):
    """wait() should raise RuntimeError if the job fails."""
    respx.get("https://api.example.com/api/exports").mock(
        return_value=httpx.Response(200, json=[
            {"id": EXPORT_JOB_ID, "status": "Failed", "ErrorMessage": "Database timeout"}
        ])
    )

    client = RealtyLeads(api_key=api_key, base_url="https://api.example.com")
    with pytest.raises(RuntimeError, match="Database timeout"):
        client.exports.wait(EXPORT_JOB_ID, poll_interval=0.01)
