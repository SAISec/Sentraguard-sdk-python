"""``/setup`` — setup-token validation, device exchange, dashboard login."""

from __future__ import annotations

from typing import Optional, Union

from ..models import SetupSession
from ._base import AsyncResource, SyncResource, compact


class Setup(SyncResource):
    def validate_token(
        self, token: str, *, device_id: Optional[str] = None, reserve: bool = False
    ) -> dict:
        """``POST /setup/validate-token`` — check a setup token without consuming it."""
        body = compact({"token": token, "deviceId": device_id, "reserve": reserve or None})
        return self._t.request("POST", "/setup/validate-token", json=body)

    def exchange_token(
        self, token: str, device_id: str, *, raw: bool = False
    ) -> Union[SetupSession, dict]:
        """``POST /setup/exchange-token`` — enroll a device and get an API key."""
        body = {"token": token, "deviceId": device_id}
        data = self._t.request("POST", "/setup/exchange-token", json=body)
        return data if raw else SetupSession.from_dict(data)

    def dashboard_login(self, token: str, *, raw: bool = False) -> Union[SetupSession, dict]:
        """``POST /setup/dashboard-login`` — registry/allowlist key (no device consumed)."""
        data = self._t.request("POST", "/setup/dashboard-login", json={"token": token})
        return data if raw else SetupSession.from_dict(data)

    def register_device(
        self, device_id: str, *, user_agent: Optional[str] = None, token: Optional[str] = None
    ) -> dict:
        """``POST /setup/register-device`` (requires API key)."""
        body = compact({"deviceId": device_id, "userAgent": user_agent, "token": token})
        return self._t.request("POST", "/setup/register-device", json=body)

    def health(self) -> dict:
        return self._t.request("GET", "/setup/health")


class AsyncSetup(AsyncResource):
    async def validate_token(
        self, token: str, *, device_id: Optional[str] = None, reserve: bool = False
    ) -> dict:
        body = compact({"token": token, "deviceId": device_id, "reserve": reserve or None})
        return await self._t.request("POST", "/setup/validate-token", json=body)

    async def exchange_token(
        self, token: str, device_id: str, *, raw: bool = False
    ) -> Union[SetupSession, dict]:
        body = {"token": token, "deviceId": device_id}
        data = await self._t.request("POST", "/setup/exchange-token", json=body)
        return data if raw else SetupSession.from_dict(data)

    async def dashboard_login(self, token: str, *, raw: bool = False) -> Union[SetupSession, dict]:
        data = await self._t.request("POST", "/setup/dashboard-login", json={"token": token})
        return data if raw else SetupSession.from_dict(data)

    async def register_device(
        self, device_id: str, *, user_agent: Optional[str] = None, token: Optional[str] = None
    ) -> dict:
        body = compact({"deviceId": device_id, "userAgent": user_agent, "token": token})
        return await self._t.request("POST", "/setup/register-device", json=body)

    async def health(self) -> dict:
        return await self._t.request("GET", "/setup/health")
