"""RealtyLeads Python SDK.

A typed, customer-facing SDK for accessing RealtyLeads data via API key authentication.

Quick start:

    >>> from realtyleads import RealtyLeads
    >>> client = RealtyLeads(api_key="hlk_live_...")
    >>> leads = client.leads.list(page_size=25)
"""

from __future__ import annotations

# Clients
from ._client import AsyncRealtyLeads, RealtyLeads

# Public exceptions
from ._errors import (
    RealtyLeadsAPIError,
    RealtyLeadsAuthError,
    RealtyLeadsError,
    RealtyLeadsForbiddenError,
    RealtyLeadsNotFoundError,
    RealtyLeadsRateLimitError,
    RealtyLeadsTimeoutError,
)

# Pagination
from ._pagination import Page

__all__ = [
    # Clients
    "AsyncRealtyLeads",
    "RealtyLeads",
    # Exceptions
    "RealtyLeadsAPIError",
    "RealtyLeadsAuthError",
    "RealtyLeadsError",
    "RealtyLeadsForbiddenError",
    "RealtyLeadsNotFoundError",
    "RealtyLeadsRateLimitError",
    "RealtyLeadsTimeoutError",
    # Pagination
    "Page",
]
