"""Export-related pydantic models."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any
from uuid import UUID

from pydantic import Field

from .common import RealtyModel, response_field


class ExportStatus(str, Enum):
    """Export job status values."""

    PENDING = "Pending"
    PROCESSING = "Processing"
    COMPLETED = "Completed"
    FAILED = "Failed"


class ExportJob(RealtyModel):
    """An export job queued via the API."""

    id: UUID | None = Field(default=None)
    export_type: str = response_field("exportType", "ExportType", default="")
    status: ExportStatus | str = ""
    pipeline: dict[str, Any] = Field(default_factory=dict)
    columns: list[str] = Field(default_factory=list)
    created_at: datetime | None = response_field("createdAt", "CreatedAt", default=None)
    completed_at: datetime | None = response_field("completedAt", "CompletedAt", default=None)
    file_path: str | None = response_field("fileName", "FilePath", default=None)
    total_rows: int | None = response_field("totalRows", "TotalRows", default=0)
    error_message: str | None = response_field("errorMessage", "ErrorMessage", default=None)


class CreateExportRequest(RealtyModel):
    """Request body for creating an export job."""

    export_type: str = Field(alias="exportType", default="Realty")
    pipeline: dict[str, Any] = Field(default_factory=dict)
    columns: list[str] | None = None
