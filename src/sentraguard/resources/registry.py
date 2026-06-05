"""``/ai-registry`` — org AI-site registry entries."""

from __future__ import annotations

from typing import List, Optional, Union

from ..models import RegistryEntry
from ._base import AsyncResource, SyncResource, compact


class Registry(SyncResource):
    def version(self) -> dict:
        return self._t.request("GET", "/ai-registry/version")

    def list(self, *, raw: bool = False) -> Union[List[RegistryEntry], dict]:
        data = self._t.request("GET", "/ai-registry")
        if raw:
            return data
        return [RegistryEntry.from_dict(e) for e in (data or {}).get("entries", [])]

    def add(
        self,
        host_pattern: str,
        *,
        enabled: Optional[bool] = None,
        platform_id: Optional[str] = None,
        description: Optional[str] = None,
        raw: bool = False,
    ) -> Union[RegistryEntry, dict]:
        body = compact(
            {
                "hostPattern": host_pattern,
                "enabled": enabled,
                "platformId": platform_id,
                "description": description,
            }
        )
        data = self._t.request("POST", "/ai-registry/entries", json=body)
        return data if raw else RegistryEntry.from_dict(data)

    def update(
        self,
        entry_id: str,
        *,
        host_pattern: Optional[str] = None,
        enabled: Optional[bool] = None,
        platform_id: Optional[str] = None,
        description: Optional[str] = None,
        raw: bool = False,
    ) -> Union[RegistryEntry, dict]:
        body = compact(
            {
                "hostPattern": host_pattern,
                "enabled": enabled,
                "platformId": platform_id,
                "description": description,
            }
        )
        data = self._t.request("PATCH", f"/ai-registry/entries/{entry_id}", json=body)
        return data if raw else RegistryEntry.from_dict(data)

    def delete(self, entry_id: str) -> dict:
        return self._t.request("DELETE", f"/ai-registry/entries/{entry_id}")


class AsyncRegistry(AsyncResource):
    async def version(self) -> dict:
        return await self._t.request("GET", "/ai-registry/version")

    async def list(self, *, raw: bool = False) -> Union[List[RegistryEntry], dict]:
        data = await self._t.request("GET", "/ai-registry")
        if raw:
            return data
        return [RegistryEntry.from_dict(e) for e in (data or {}).get("entries", [])]

    async def add(self, host_pattern: str, *, enabled=None, platform_id=None, description=None, raw=False):
        body = compact(
            {
                "hostPattern": host_pattern,
                "enabled": enabled,
                "platformId": platform_id,
                "description": description,
            }
        )
        data = await self._t.request("POST", "/ai-registry/entries", json=body)
        return data if raw else RegistryEntry.from_dict(data)

    async def update(self, entry_id: str, *, host_pattern=None, enabled=None, platform_id=None, description=None, raw=False):
        body = compact(
            {
                "hostPattern": host_pattern,
                "enabled": enabled,
                "platformId": platform_id,
                "description": description,
            }
        )
        data = await self._t.request("PATCH", f"/ai-registry/entries/{entry_id}", json=body)
        return data if raw else RegistryEntry.from_dict(data)

    async def delete(self, entry_id: str) -> dict:
        return await self._t.request("DELETE", f"/ai-registry/entries/{entry_id}")
