from __future__ import annotations

import httpx
import respx

from tests.conftest import API


@respx.mock
def test_health(client):
    respx.get(f"{API}/health").mock(
        return_value=httpx.Response(200, json={"status": "healthy", "version": "2.0.0", "uptime": 5})
    )
    h = client.health.check()
    assert h.healthy and h.version == "2.0.0"
    assert bool(h) is True


@respx.mock
def test_allowlist_list(client):
    respx.get(f"{API}/ai-allowlist").mock(
        return_value=httpx.Response(
            200,
            json={
                "version": "1",
                "etag": "e",
                "entries": [
                    {"id": "1", "hostPattern": "chatgpt.com", "platformId": "chatgpt", "enabled": True},
                    {"id": "2", "hostPattern": "claude.ai", "enabled": False},
                ],
            },
        )
    )
    entries = client.allowlist.list()
    assert [e.host_pattern for e in entries] == ["chatgpt.com", "claude.ai"]
    assert entries[1].enabled is False


@respx.mock
def test_allowlist_get_settings(client):
    respx.get(f"{API}/ai-allowlist/settings").mock(
        return_value=httpx.Response(
            200,
            json={
                "settings": {
                    "ml_risk_profile": "balanced",
                    "ml_block_ui_mode": "common_screen",
                    "org_unknown_site_policy": "block",
                },
                "runtime_profile": "balanced",
                "updatedAt": "2026-06-01T00:00:00Z",
            },
        )
    )
    s = client.allowlist.get_settings()
    assert s.ml_risk_profile == "balanced"
    assert s.runtime_profile == "balanced"


@respx.mock
def test_allowlist_update_settings_sends_snake_case(client):
    route = respx.patch(f"{API}/ai-allowlist/settings").mock(
        return_value=httpx.Response(200, json={"settings": {"ml_risk_profile": "strong"}})
    )
    client.allowlist.update_settings(ml_risk_profile="strong", ml_block_ui_mode="toast")
    body = route.calls.last.request.read()
    assert b"ml_risk_profile" in body and b"strong" in body and b"ml_block_ui_mode" in body


@respx.mock
def test_allowlist_add(client):
    route = respx.post(f"{API}/ai-allowlist/entries").mock(
        return_value=httpx.Response(201, json={"id": "9", "hostPattern": "slack.com", "enabled": True})
    )
    e = client.allowlist.add("slack.com", description="fp")
    assert e.host_pattern == "slack.com"
    body = route.calls.last.request.read()
    assert b"hostPattern" in body and b"slack.com" in body


@respx.mock
def test_registry_list(client):
    respx.get(f"{API}/ai-registry").mock(
        return_value=httpx.Response(200, json={"entries": [{"id": "1", "hostPattern": "poe.com"}]})
    )
    entries = client.registry.list()
    assert entries[0].host_pattern == "poe.com"


@respx.mock
def test_ban_topic_classify(client):
    respx.post(f"{API}/ban-topic/classify").mock(
        return_value=httpx.Response(200, json={"classification": {"isBanned": False, "confidence": 0.1}})
    )
    res = client.ban_topic.classify("hello")
    assert not res.is_banned
    assert bool(res) is True


@respx.mock
def test_analytics_event(client):
    route = respx.post(f"{API}/analytics/event").mock(
        return_value=httpx.Response(200, json={"success": True})
    )
    client.analytics.event("genai_site_blocked", "sess-1", data={"hostname": "x.com"})
    body = route.calls.last.request.read()
    assert b"eventType" in body and b"sessionId" in body


@respx.mock
def test_validate_image(client):
    route = respx.post(f"{API}/validate/image").mock(
        return_value=httpx.Response(200, json={"action": "allow", "valid": True, "piiDetected": False})
    )
    r = client.validate.image(b"\x89PNG fake", file_name="a.png")
    assert r.allowed
    assert route.called
