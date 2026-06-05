"""``/health`` and liveness/readiness/metrics probes."""

from __future__ import annotations

from typing import Union

from ..models import HealthStatus
from ._base import AsyncResource, SyncResource


class Health(SyncResource):
    def check(self, *, raw: bool = False) -> Union[HealthStatus, dict]:
        """``GET /health``."""
        data = self._t.request("GET", "/health")
        return data if raw else HealthStatus.from_dict(data)

    def detailed(self) -> dict:
        """``GET /health/detailed`` (requires auth)."""
        return self._t.request("GET", "/health/detailed")

    def ready(self) -> dict:
        return self._t.request("GET", "/ready")

    def live(self) -> dict:
        return self._t.request("GET", "/live")

    def telemetry(self) -> dict:
        return self._t.request("GET", "/health/telemetry")


class AsyncHealth(AsyncResource):
    async def check(self, *, raw: bool = False) -> Union[HealthStatus, dict]:
        data = await self._t.request("GET", "/health")
        return data if raw else HealthStatus.from_dict(data)

    async def detailed(self) -> dict:
        return await self._t.request("GET", "/health/detailed")

    async def ready(self) -> dict:
        return await self._t.request("GET", "/ready")

    async def live(self) -> dict:
        return await self._t.request("GET", "/live")

    async def telemetry(self) -> dict:
        return await self._t.request("GET", "/health/telemetry")
