"""Custom exceptions for the RealtyLeads SDK."""

from __future__ import annotations

from httpx import Response


class RealtyLeadsError(Exception):
    """Base exception for all RealtyLeads errors."""

    pass


class RealtyLeadsAuthError(RealtyLeadsError):
    """Raised when authentication fails (401) or the API key is missing."""

    pass


class RealtyLeadsForbiddenError(RealtyLeadsError):
    """Raised when the API key lacks permission for a resource (403)."""

    pass


class RealtyLeadsNotFoundError(RealtyLeadsError):
    """Raised when a requested resource does not exist (404)."""

    pass


class RealtyLeadsRateLimitError(RealtyLeadsError):
    """Raised when the API rate limit is exceeded (429)."""

    def __init__(self, message: str, *, retry_after: int = 0, limit: int = 0, remaining: int = 0) -> None:
        super().__init__(message)
        self.retry_after = retry_after
        self.limit = limit
        self.remaining = remaining


class RealtyLeadsAPIError(RealtyLeadsError):
    """Raised for other non-success HTTP responses."""

    def __init__(self, message: str, *, status_code: int = 0, response: Response | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.response = response


class RealtyLeadsTimeoutError(RealtyLeadsError):
    """Raised when a request times out."""

    pass
