"""``/ai-allowlist`` — org allowlist entries + ML settings."""

from __future__ import annotations

from typing import List, Optional, Union

from ..models import AllowlistEntry, AllowlistSettings
from ._base import AsyncResource, SyncResource, compact


class Allowlist(SyncResource):
    def version(self) -> dict:
        """``GET /ai-allowlist/version``."""
        return self._t.request("GET", "/ai-allowlist/version")

    def list(self, *, raw: bool = False) -> Union[List[AllowlistEntry], dict]:
        """``GET /ai-allowlist`` — full snapshot."""
        data = self._t.request("GET", "/ai-allowlist")
        if raw:
            return data
        return [AllowlistEntry.from_dict(e) for e in (data or {}).get("entries", [])]

    def add(
        self,
        host_pattern: str,
        *,
        enabled: Optional[bool] = None,
        platform_id: Optional[str] = None,
        description: Optional[str] = None,
        raw: bool = False,
    ) -> Union[AllowlistEntry, dict]:
        """``POST /ai-allowlist/entries``."""
        body = compact(
            {
                "hostPattern": host_pattern,
                "enabled": enabled,
                "platformId": platform_id,
                "description": description,
            }
        )
        data = self._t.request("POST", "/ai-allowlist/entries", json=body)
        return data if raw else AllowlistEntry.from_dict(data)

    def update(
        self,
        entry_id: str,
        *,
        host_pattern: Optional[str] = None,
        enabled: Optional[bool] = None,
        platform_id: Optional[str] = None,
        description: Optional[str] = None,
        raw: bool = False,
    ) -> Union[AllowlistEntry, dict]:
        """``PATCH /ai-allowlist/entries/{id}``."""
        body = compact(
            {
                "hostPattern": host_pattern,
                "enabled": enabled,
                "platformId": platform_id,
                "description": description,
            }
        )
        data = self._t.request("PATCH", f"/ai-allowlist/entries/{entry_id}", json=body)
        return data if raw else AllowlistEntry.from_dict(data)

    def delete(self, entry_id: str) -> dict:
        """``DELETE /ai-allowlist/entries/{id}``."""
        return self._t.request("DELETE", f"/ai-allowlist/entries/{entry_id}")

    def get_settings(self, *, raw: bool = False) -> Union[AllowlistSettings, dict]:
        """``GET /ai-allowlist/settings``."""
        data = self._t.request("GET", "/ai-allowlist/settings")
        return data if raw else AllowlistSettings.from_dict(data)

    def update_settings(
        self,
        *,
        ml_risk_profile: Optional[str] = None,
        ml_block_ui_mode: Optional[str] = None,
        org_unknown_site_policy: Optional[str] = None,
        raw: bool = False,
    ) -> Union[AllowlistSettings, dict]:
        """``PATCH /ai-allowlist/settings``. Note: backend uses snake_case here."""
        body = compact(
            {
                "ml_risk_profile": ml_risk_profile,
                "ml_block_ui_mode": ml_block_ui_mode,
                "org_unknown_site_policy": org_unknown_site_policy,
            }
        )
        data = self._t.request("PATCH", "/ai-allowlist/settings", json=body)
        return data if raw else AllowlistSettings.from_dict(data)


class AsyncAllowlist(AsyncResource):
    async def version(self) -> dict:
        return await self._t.request("GET", "/ai-allowlist/version")

    async def list(self, *, raw: bool = False) -> Union[List[AllowlistEntry], dict]:
        data = await self._t.request("GET", "/ai-allowlist")
        if raw:
            return data
        return [AllowlistEntry.from_dict(e) for e in (data or {}).get("entries", [])]

    async def add(self, host_pattern: str, *, enabled=None, platform_id=None, description=None, raw=False):
        body = compact(
            {
                "hostPattern": host_pattern,
                "enabled": enabled,
                "platformId": platform_id,
                "description": description,
            }
        )
        data = await self._t.request("POST", "/ai-allowlist/entries", json=body)
        return data if raw else AllowlistEntry.from_dict(data)

    async def update(self, entry_id: str, *, host_pattern=None, enabled=None, platform_id=None, description=None, raw=False):
        body = compact(
            {
                "hostPattern": host_pattern,
                "enabled": enabled,
                "platformId": platform_id,
                "description": description,
            }
        )
        data = await self._t.request("PATCH", f"/ai-allowlist/entries/{entry_id}", json=body)
        return data if raw else AllowlistEntry.from_dict(data)

    async def delete(self, entry_id: str) -> dict:
        return await self._t.request("DELETE", f"/ai-allowlist/entries/{entry_id}")

    async def get_settings(self, *, raw: bool = False) -> Union[AllowlistSettings, dict]:
        data = await self._t.request("GET", "/ai-allowlist/settings")
        return data if raw else AllowlistSettings.from_dict(data)

    async def update_settings(self, *, ml_risk_profile=None, ml_block_ui_mode=None, org_unknown_site_policy=None, raw=False):
        body = compact(
            {
                "ml_risk_profile": ml_risk_profile,
                "ml_block_ui_mode": ml_block_ui_mode,
                "org_unknown_site_policy": org_unknown_site_policy,
            }
        )
        data = await self._t.request("PATCH", "/ai-allowlist/settings", json=body)
        return data if raw else AllowlistSettings.from_dict(data)
