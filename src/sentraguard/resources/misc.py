"""Thinner admin/auxiliary resource groups: keys, auth, organizations,
configuration, rbac, security, backup, rate_limits, api_mode.

These wrap the backend faithfully but return raw dicts (no bespoke models) —
they are administrative surfaces used less often than the guardrail core.
"""

from __future__ import annotations

from typing import Any, List, Optional

from ._base import AsyncResource, SyncResource, compact


# --------------------------------------------------------------------------- keys
class Keys(SyncResource):
    def current(self) -> dict:
        return self._t.request("GET", "/keys/current")

    def list(self) -> dict:
        return self._t.request("GET", "/keys/list")

    def generate(self, *, description: Optional[str] = None) -> dict:
        return self._t.request("POST", "/keys/generate", json=compact({"description": description}))

    def revoke(self, key: str) -> dict:
        return self._t.request("DELETE", f"/keys/revoke/{key}")


class AsyncKeys(AsyncResource):
    async def current(self) -> dict:
        return await self._t.request("GET", "/keys/current")

    async def list(self) -> dict:
        return await self._t.request("GET", "/keys/list")

    async def generate(self, *, description: Optional[str] = None) -> dict:
        return await self._t.request("POST", "/keys/generate", json=compact({"description": description}))

    async def revoke(self, key: str) -> dict:
        return await self._t.request("DELETE", f"/keys/revoke/{key}")


# --------------------------------------------------------------------------- auth
class Auth(SyncResource):
    def login(self, email_or_username: str, password: str, *, mfa_code: Optional[str] = None,
              organization_id: Optional[str] = None) -> dict:
        body = compact({
            "emailOrUsername": email_or_username,
            "password": password,
            "mfaCode": mfa_code,
            "organizationId": organization_id,
        })
        return self._t.request("POST", "/auth/login", json=body)

    def register(self, email: str, username: str, password: str, **kwargs) -> dict:
        body = compact({
            "email": email, "username": username, "password": password,
            "firstName": kwargs.get("first_name"), "lastName": kwargs.get("last_name"),
            "organizationName": kwargs.get("organization_name"),
            "organizationSubdomain": kwargs.get("organization_subdomain"),
        })
        return self._t.request("POST", "/auth/register", json=body)

    def refresh(self, refresh_token: Optional[str] = None) -> dict:
        return self._t.request("POST", "/auth/refresh", json=compact({"refreshToken": refresh_token}))

    def logout(self, *, session_id: Optional[str] = None, all_sessions: Optional[bool] = None) -> dict:
        return self._t.request("POST", "/auth/logout",
                               json=compact({"sessionId": session_id, "allSessions": all_sessions}))


class AsyncAuth(AsyncResource):
    async def login(self, email_or_username: str, password: str, *, mfa_code=None, organization_id=None) -> dict:
        body = compact({
            "emailOrUsername": email_or_username, "password": password,
            "mfaCode": mfa_code, "organizationId": organization_id,
        })
        return await self._t.request("POST", "/auth/login", json=body)

    async def refresh(self, refresh_token: Optional[str] = None) -> dict:
        return await self._t.request("POST", "/auth/refresh", json=compact({"refreshToken": refresh_token}))

    async def logout(self, *, session_id=None, all_sessions=None) -> dict:
        return await self._t.request("POST", "/auth/logout",
                                     json=compact({"sessionId": session_id, "allSessions": all_sessions}))


# ------------------------------------------------------------------ organizations
class Organizations(SyncResource):
    def list(self, *, params: Optional[dict] = None) -> dict:
        return self._t.request("GET", "/organizations", params=params)

    def get(self, org_id: str) -> dict:
        return self._t.request("GET", f"/organizations/{org_id}")

    def create(self, name: str, subdomain: str, *, display_name: Optional[str] = None,
               plan: Optional[str] = None) -> dict:
        body = compact({"name": name, "subdomain": subdomain, "displayName": display_name, "plan": plan})
        return self._t.request("POST", "/organizations", json=body)


class AsyncOrganizations(AsyncResource):
    async def list(self, *, params: Optional[dict] = None) -> dict:
        return await self._t.request("GET", "/organizations", params=params)

    async def get(self, org_id: str) -> dict:
        return await self._t.request("GET", f"/organizations/{org_id}")

    async def create(self, name: str, subdomain: str, *, display_name=None, plan=None) -> dict:
        body = compact({"name": name, "subdomain": subdomain, "displayName": display_name, "plan": plan})
        return await self._t.request("POST", "/organizations", json=body)


# ------------------------------------------------------------------- configuration
class Configuration(SyncResource):
    def get(self) -> dict:
        return self._t.request("GET", "/configuration")

    def features(self) -> dict:
        return self._t.request("GET", "/configuration/features")

    def set_feature(self, feature_name: str, *, enabled: bool, mode: Optional[str] = None,
                    settings: Optional[dict] = None) -> dict:
        body = compact({"enabled": enabled, "mode": mode, "settings": settings})
        return self._t.request("PUT", f"/configuration/features/{feature_name}", json=body)


class AsyncConfiguration(AsyncResource):
    async def get(self) -> dict:
        return await self._t.request("GET", "/configuration")

    async def features(self) -> dict:
        return await self._t.request("GET", "/configuration/features")

    async def set_feature(self, feature_name: str, *, enabled: bool, mode=None, settings=None) -> dict:
        body = compact({"enabled": enabled, "mode": mode, "settings": settings})
        return await self._t.request("PUT", f"/configuration/features/{feature_name}", json=body)


# --------------------------------------------------------------------------- rbac
class RBAC(SyncResource):
    def roles(self) -> dict:
        return self._t.request("GET", "/rbac/roles")

    def hierarchy(self) -> dict:
        return self._t.request("GET", "/rbac/roles/hierarchy")

    def create_role(self, name: str, permissions: List[str], *, description: Optional[str] = None,
                    level: Optional[int] = None) -> dict:
        body = compact({"name": name, "permissions": permissions, "description": description, "level": level})
        return self._t.request("POST", "/rbac/roles", json=body)

    def update_role(self, role_name: str, permissions: List[str]) -> dict:
        return self._t.request("PUT", f"/rbac/roles/{role_name}", json={"permissions": permissions})

    def delete_role(self, role_name: str) -> dict:
        return self._t.request("DELETE", f"/rbac/roles/{role_name}")


class AsyncRBAC(AsyncResource):
    async def roles(self) -> dict:
        return await self._t.request("GET", "/rbac/roles")

    async def hierarchy(self) -> dict:
        return await self._t.request("GET", "/rbac/roles/hierarchy")


# ----------------------------------------------------------------------- security
class Security(SyncResource):
    def metrics(self, *, time_range: Optional[str] = None) -> dict:
        return self._t.request("GET", "/security/metrics", params=compact({"timeRange": time_range}))

    def alerts(self, *, params: Optional[dict] = None) -> dict:
        return self._t.request("GET", "/security/alerts", params=params)

    def acknowledge(self, alert_id: str) -> dict:
        return self._t.request("POST", f"/security/alerts/{alert_id}/acknowledge")

    def export(self, *, params: Optional[dict] = None) -> Any:
        return self._t.request("GET", "/security/export", params=params)


class AsyncSecurity(AsyncResource):
    async def metrics(self, *, time_range: Optional[str] = None) -> dict:
        return await self._t.request("GET", "/security/metrics", params=compact({"timeRange": time_range}))

    async def alerts(self, *, params: Optional[dict] = None) -> dict:
        return await self._t.request("GET", "/security/alerts", params=params)


# ------------------------------------------------------------------------- backup
class Backup(SyncResource):
    def create(self, **kwargs) -> dict:
        return self._t.request("POST", "/backup/create", json=compact(kwargs))

    def list(self) -> dict:
        return self._t.request("GET", "/backup/list")

    def stats(self) -> dict:
        return self._t.request("GET", "/backup/stats")


class AsyncBackup(AsyncResource):
    async def list(self) -> dict:
        return await self._t.request("GET", "/backup/list")

    async def stats(self) -> dict:
        return await self._t.request("GET", "/backup/stats")


# -------------------------------------------------------------------- rate_limits
class RateLimits(SyncResource):
    def setup_tokens(self) -> dict:
        return self._t.request("GET", "/admin/rate-limits/setup-tokens")

    def config(self, setup_token_id: str) -> dict:
        return self._t.request("GET", f"/admin/rate-limits/config/{setup_token_id}")

    def update_config(self, setup_token_id: str, *, rps: Optional[int] = None,
                      rpm: Optional[int] = None, burst: Optional[int] = None) -> dict:
        body = compact({"rps": rps, "rpm": rpm, "burst": burst})
        return self._t.request("PATCH", f"/admin/rate-limits/config/{setup_token_id}", json=body)

    def usage(self, setup_token_id: str) -> dict:
        return self._t.request("GET", f"/admin/rate-limits/usage/{setup_token_id}")


class AsyncRateLimits(AsyncResource):
    async def setup_tokens(self) -> dict:
        return await self._t.request("GET", "/admin/rate-limits/setup-tokens")

    async def config(self, setup_token_id: str) -> dict:
        return await self._t.request("GET", f"/admin/rate-limits/config/{setup_token_id}")


# ----------------------------------------------------------------------- api_mode
class ApiMode(SyncResource):
    def chat_completions(self, *, model: str, messages: list, **kwargs) -> dict:
        """``POST /api-mode/openai/chat/completions`` (OpenAI-compatible, non-streaming)."""
        body = {"model": model, "messages": messages, "stream": False, **kwargs}
        return self._t.request("POST", "/api-mode/openai/chat/completions", json=body)


class AsyncApiMode(AsyncResource):
    async def chat_completions(self, *, model: str, messages: list, **kwargs) -> dict:
        body = {"model": model, "messages": messages, "stream": False, **kwargs}
        return await self._t.request("POST", "/api-mode/openai/chat/completions", json=body)
