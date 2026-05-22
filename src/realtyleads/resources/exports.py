"""Export resources for the RealtyLeads SDK.

Provides access to export job creation, listing, downloading, and polling.
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any
from uuid import UUID

import httpx

from .._transport import _AsyncTransport, _SyncTransport
from ..models.exports import CreateExportRequest, ExportJob


class ExportsResource:
    """Sync resource for export operations."""

    def __init__(self, transport: _SyncTransport) -> None:
        self._transport = transport

    def create(
        self,
        export_type: str = "Realty",
        pipeline: dict[str, Any] | None = None,
        columns: list[str] | None = None,
    ) -> ExportJob:
        """Queue a new export job.

        Args:
            export_type: Type of export (e.g. "Realty").
            pipeline: Filter pipeline configuration to apply.
            columns: Column names to include in the CSV.

        Returns:
            The created :class:`ExportJob`.
        """
        body = CreateExportRequest(
            exportType=export_type,
            pipeline=pipeline or {},
            columns=columns,
        )
        response = self._transport.request("POST", "/api/exports", json=body.model_dump(by_alias=True))
        return ExportJob.model_validate(response.json())

    def list(self) -> list[ExportJob]:
        """Get all export jobs for the current user."""
        response = self._transport.request("GET", "/api/exports")
        return [ExportJob.model_validate(item) for item in response.json()]

    def download(
        self, job_id: UUID | str, path: str | Path
    ) -> Path:
        """Download an export CSV to disk.

        Streams the response without loading the entire file into memory.

        Args:
            job_id: The export job ID.
            path: Destination file path.

        Returns:
            The :class:`Path` of the downloaded file.
        """
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)

        # Use raw httpx client for streaming download (bypass retry wrapper)
        from .._config import API_KEY_HEADER, USER_AGENT

        with httpx.Client(
            headers={API_KEY_HEADER: self._transport.api_key, "User-Agent": USER_AGENT},
            timeout=httpx.Timeout(self._transport._client.timeout),
        ) as client:
            url = f"{self._transport.base_url}/api/exports/{job_id}/download"
            with client.stream("GET", url) as response:
                response.raise_for_status()
                with target.open("wb") as f:
                    for chunk in response.iter_bytes(chunk_size=8192):
                        f.write(chunk)

        return target

    def wait(
        self,
        job_id: UUID | str,
        timeout: float = 300.0,
        poll_interval: float = 5.0,
    ) -> ExportJob:
        """Poll an export job until it completes or fails.

        Args:
            job_id: The export job ID.
            timeout: Maximum time to wait in seconds.
            poll_interval: Seconds between polls.

        Returns:
            The final :class:`ExportJob` state.

        Raises:
            TimeoutError: If the job does not complete within *timeout* seconds.
            RuntimeError: If the job fails.
        """
        deadline = time.monotonic() + timeout

        while time.monotonic() < deadline:
            jobs = self.list()
            job = next((j for j in jobs if str(j.id) == str(job_id)), None)

            if job is None:
                raise RuntimeError(f"Export job {job_id} not found")

            status_str = str(job.status).lower()
            if status_str in ("completed",):
                return job
            if status_str in ("failed",):
                msg = job.error_message or "Export failed"
                raise RuntimeError(msg)

            time.sleep(poll_interval)

        raise TimeoutError(f"Export job {job_id} did not complete within {timeout}s")


class AsyncExportsResource:
    """Async resource for export operations."""

    def __init__(self, transport: _AsyncTransport) -> None:
        self._transport = transport

    async def create(
        self,
        export_type: str = "Realty",
        pipeline: dict[str, Any] | None = None,
        columns: list[str] | None = None,
    ) -> ExportJob:
        """Queue a new export job (async)."""
        body = CreateExportRequest(
            exportType=export_type,
            pipeline=pipeline or {},
            columns=columns,
        )
        response = await self._transport.request("POST", "/api/exports", json=body.model_dump(by_alias=True))
        return ExportJob.model_validate(response.json())

    async def list(self) -> list[ExportJob]:
        """Get all export jobs (async)."""
        response = await self._transport.request("GET", "/api/exports")
        return [ExportJob.model_validate(item) for item in response.json()]

    async def download(
        self, job_id: UUID | str, path: str | Path
    ) -> Path:
        """Download an export CSV to disk (async)."""
        import asyncio

        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)

        from .._config import API_KEY_HEADER, USER_AGENT

        async with httpx.AsyncClient(
            headers={API_KEY_HEADER: self._transport.api_key, "User-Agent": USER_AGENT},
            timeout=httpx.Timeout(self._transport._client.timeout),
        ) as client:
            url = f"{self._transport.base_url}/api/exports/{job_id}/download"
            async with client.stream("GET", url) as response:
                response.raise_for_status()
                loop = asyncio.get_event_loop()
                with target.open("wb") as f:
                    async for chunk in response.aiter_bytes(chunk_size=8192):
                        await loop.run_in_executor(None, f.write, chunk)

        return target

    async def wait(
        self,
        job_id: UUID | str,
        timeout: float = 300.0,
        poll_interval: float = 5.0,
    ) -> ExportJob:
        """Poll an export job until completion (async)."""
        import asyncio

        deadline = time.monotonic() + timeout

        while time.monotonic() < deadline:
            jobs = await self.list()
            job = next((j for j in jobs if str(j.id) == str(job_id)), None)

            if job is None:
                raise RuntimeError(f"Export job {job_id} not found")

            status_str = str(job.status).lower()
            if status_str in ("completed",):
                return job
            if status_str in ("failed",):
                msg = job.error_message or "Export failed"
                raise RuntimeError(msg)

            await asyncio.sleep(poll_interval)

        raise TimeoutError(f"Export job {job_id} did not complete within {timeout}s")
