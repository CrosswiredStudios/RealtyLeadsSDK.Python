"""Subscription resources for the RealtyLeads SDK.

Provides access to state subscriptions, available states, and seat info.
"""

from __future__ import annotations

import builtins

from .._transport import _AsyncTransport, _SyncTransport
from ..models.subscriptions import AvailableState, SeatInfo, StateSubscription


class SubscriptionsResource:
    """Sync resource for subscription operations."""

    def __init__(self, transport: _SyncTransport) -> None:
        self._transport = transport

    def list(self) -> list[StateSubscription]:
        """Get the current user's company subscriptions."""
        response = self._transport.request("GET", "/api/subscriptions")
        return [StateSubscription.model_validate(item) for item in response.json()]

    def available_states(self) -> builtins.list[AvailableState]:
        """Get all available states with lead counts and subscription status."""
        response = self._transport.request("GET", "/api/subscriptions/available-states")
        return [AvailableState.model_validate(item) for item in response.json()]

    def seats(self) -> SeatInfo:
        """Get seat allocation info for the current user's company."""
        response = self._transport.request("GET", "/api/subscriptions/seats")
        return SeatInfo.model_validate(response.json())


class AsyncSubscriptionsResource:
    """Async resource for subscription operations."""

    def __init__(self, transport: _AsyncTransport) -> None:
        self._transport = transport

    async def list(self) -> list[StateSubscription]:
        """Get the current user's company subscriptions (async)."""
        response = await self._transport.request("GET", "/api/subscriptions")
        return [StateSubscription.model_validate(item) for item in response.json()]

    async def available_states(self) -> builtins.list[AvailableState]:
        """Get all available states with lead counts and subscription status (async)."""
        response = await self._transport.request("GET", "/api/subscriptions/available-states")
        return [AvailableState.model_validate(item) for item in response.json()]

    async def seats(self) -> SeatInfo:
        """Get seat allocation info (async)."""
        response = await self._transport.request("GET", "/api/subscriptions/seats")
        return SeatInfo.model_validate(response.json())
