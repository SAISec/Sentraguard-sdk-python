from __future__ import annotations

import httpx
import respx

from sentraguard import SentraGuard
from sentraguard import config as sg_config
from tests.conftest import API, allow_payload


@respx.mock
def test_from_setup_token_exchanges_and_uses_key(base_url):
    respx.post(f"{API}/setup/exchange-token").mock(
        return_value=httpx.Response(
            200, json={"apiKey": "device-key", "organizationId": "org1", "deviceId": "d1"}
        )
    )
    route = respx.post(f"{API}/validate").mock(return_value=httpx.Response(200, json=allow_payload()))
    sg = SentraGuard.from_setup_token("setup_abc", base_url=base_url, device_id="d1")
    sg.check("hello")
    assert route.calls.last.request.headers["x-api-key"] == "device-key"
    sg.close()


@respx.mock
def test_from_setup_token_persists(base_url, tmp_path, monkeypatch):
    monkeypatch.setenv(sg_config.ENV_HOME, str(tmp_path))
    respx.post(f"{API}/setup/exchange-token").mock(
        return_value=httpx.Response(200, json={"apiKey": "device-key", "organizationId": "org1"})
    )
    sg = SentraGuard.from_setup_token("setup_abc", base_url=base_url, device_id="d1", persist=True)
    sg.close()
    cfg = sg_config.resolve_config()
    assert cfg.api_key == "device-key"


@respx.mock
def test_auto_exchange_when_only_setup_token(base_url):
    respx.post(f"{API}/setup/exchange-token").mock(
        return_value=httpx.Response(200, json={"apiKey": "auto-key", "organizationId": "o"})
    )
    route = respx.post(f"{API}/validate").mock(return_value=httpx.Response(200, json=allow_payload()))
    sg = SentraGuard(base_url=base_url, setup_token="setup_xyz", device_id="d2")
    sg.check("hi")
    assert route.calls.last.request.headers["x-api-key"] == "auto-key"
    sg.close()


@respx.mock
def test_from_dashboard_login(base_url):
    respx.post(f"{API}/setup/dashboard-login").mock(
        return_value=httpx.Response(
            200,
            json={
                "apiKey": "dash-key",
                "organizationId": "o",
                "permissions": ["read:registry", "write:registry"],
                "rateLimitsAccessToken": "jwt-abc",
            },
        )
    )
    sg = SentraGuard.from_dashboard_login("setup_abc", base_url=base_url)
    assert sg.config.api_key == "dash-key"
    assert sg.config.access_token == "jwt-abc"
    sg.close()
