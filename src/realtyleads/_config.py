"""Configuration defaults for the RealtyLeads SDK."""

from __future__ import annotations

DEFAULT_BASE_URL: str = "https://realtyleads.ai"
DEFAULT_TIMEOUT: float = 30.0
DEFAULT_MAX_RETRIES: int = 2
API_KEY_HEADER: str = "X-Api-Key"
ENV_API_KEY: str = "REALTYLEADS_API_KEY"
ENV_BASE_URL: str = "REALTYLEADS_BASE_URL"

# Retryable HTTP status codes
RETRYABLE_STATUS_CODES: frozenset[int] = frozenset({408, 429, 500, 502, 503, 504})

# SDK version (read from pyproject.toml at build time; fallback for dev)
SDK_VERSION: str = "0.1.0"
USER_AGENT: str = f"realtyleads-python/{SDK_VERSION}"
