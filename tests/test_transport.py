from __future__ import annotations

import httpx
import pytest
import respx

from sentraguard import SentraGuard
from sentraguard._transport import _join_url
from sentraguard.errors import (
    AuthError,
    BadRequestError,
    PermissionError_,
    RateLimitError,
    ServerError,
    TransportError,
)
from tests.conftest import API, allow_payload


def test_join_url_adds_prefix():
    assert _join_url("http://h:3001", "/validate") == "http://h:3001/api/v1/validate"


def test_join_url_no_double_prefix():
    assert _join_url("http://h:3001/api/v1", "validate") == "http://h:3001/api/v1/validate"


@respx.mock
def test_headers_include_api_key(client):
    route = respx.post(f"{API}/validate").mock(return_value=httpx.Response(200, json=allow_payload()))
    client.check("hello")
    assert route.calls.last.request.headers["x-api-key"] == "test-key"


@respx.mock
@pytest.mark.parametrize(
    "status,exc",
    [
        (400, BadRequestError),
        (401, AuthError),
        (403, PermissionError_),
        (429, RateLimitError),
        (500, ServerError),
    ],
)
def test_error_mapping(client, status, exc):
    respx.post(f"{API}/validate").mock(
        return_value=httpx.Response(status, json={"error": "X", "message": "boom"})
    )
    with pytest.raises(exc):
        client.check("hi")


@respx.mock
def test_rate_limit_retry_after(client):
    respx.post(f"{API}/validate").mock(
        return_value=httpx.Response(429, headers={"Retry-After": "0"}, json={"message": "slow down"})
    )
    with pytest.raises(RateLimitError) as ei:
        client.check("hi")
    assert ei.value.retry_after == 0.0


@respx.mock
def test_retry_then_success_on_503(base_url):
    sg = SentraGuard(base_url=base_url, api_key="k", max_retries=2)
    route = respx.post(f"{API}/validate").mock(
        side_effect=[
            httpx.Response(503, json={"message": "starting"}),
            httpx.Response(200, json=allow_payload()),
        ]
    )
    result = sg.check("hi")
    assert result.allowed
    assert route.call_count == 2
    sg.close()


@respx.mock
def test_network_error_becomes_transport_error(base_url):
    sg = SentraGuard(base_url=base_url, api_key="k", max_retries=0)
    respx.post(f"{API}/validate").mock(side_effect=httpx.ConnectError("no route"))
    with pytest.raises(TransportError):
        sg.check("hi")
    sg.close()
