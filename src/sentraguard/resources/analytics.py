"""``/analytics`` — event ingestion + dashboard reads."""

from __future__ import annotations

from typing import Any, Optional

from ._base import AsyncResource, SyncResource, compact


def _event_body(event_type, session_id, url, timestamp, user_agent, data) -> dict:
    return compact(
        {
            "eventType": event_type,
            "sessionId": session_id,
            "url": url,
            "timestamp": timestamp,
            "userAgent": user_agent,
            "data": data,
        }
    )


class Analytics(SyncResource):
    def event(
        self,
        event_type: str,
        session_id: str,
        *,
        url: Optional[str] = None,
        timestamp: Optional[str] = None,
        user_agent: Optional[str] = None,
        data: Optional[dict] = None,
    ) -> dict:
        """``POST /analytics/event``."""
        body = _event_body(event_type, session_id, url, timestamp, user_agent, data)
        return self._t.request("POST", "/analytics/event", json=body)

    def dashboard(self, *, params: Optional[dict] = None) -> dict:
        """``GET /analytics/dashboard``."""
        return self._t.request("GET", "/analytics/dashboard", params=params)

    def session(self, session_id: str) -> dict:
        return self._t.request("GET", f"/analytics/session/{session_id}")

    def export(self, *, params: Optional[dict] = None) -> Any:
        return self._t.request("GET", "/analytics/dashboard/export", params=params)


class AsyncAnalytics(AsyncResource):
    async def event(
        self,
        event_type: str,
        session_id: str,
        *,
        url: Optional[str] = None,
        timestamp: Optional[str] = None,
        user_agent: Optional[str] = None,
        data: Optional[dict] = None,
    ) -> dict:
        body = _event_body(event_type, session_id, url, timestamp, user_agent, data)
        return await self._t.request("POST", "/analytics/event", json=body)

    async def dashboard(self, *, params: Optional[dict] = None) -> dict:
        return await self._t.request("GET", "/analytics/dashboard", params=params)

    async def session(self, session_id: str) -> dict:
        return await self._t.request("GET", f"/analytics/session/{session_id}")

    async def export(self, *, params: Optional[dict] = None) -> Any:
        return await self._t.request("GET", "/analytics/dashboard/export", params=params)
