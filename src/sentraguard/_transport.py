"""HTTP transport for the SentraGuard SDK (sync + async).

Responsibilities:
  * Join the configured base URL with ``/api/v1`` and the endpoint path.
  * Attach ``x-api-key`` and/or ``Authorization: Bearer`` headers.
  * Apply a sensible timeout and retry/backoff on 429 + 5xx (honouring
    ``Retry-After``).
  * Decode JSON and map HTTP errors onto the typed exception taxonomy.

API keys are never logged. Request/response metadata is emitted only at DEBUG.
"""

from __future__ import annotations

import logging
import time
from typing import Any, Optional

import httpx

from ._version import __version__
from .config import ClientConfig
from .errors import RateLimitError, TransportError, error_from_response

logger = logging.getLogger("sentraguard")

API_PREFIX = "/api/v1"
_RETRY_STATUSES = {429, 502, 503, 504}


def _join_url(base_url: str, path: str) -> str:
    base = base_url.rstrip("/")
    if base.endswith(API_PREFIX):
        root = base
    else:
        root = base + API_PREFIX
    return root + "/" + path.lstrip("/")


def _auth_headers(config: ClientConfig) -> dict:
    headers = {
        "Accept": "application/json",
        "User-Agent": f"sentraguard-sdk/{__version__} (httpx)",
    }
    if config.api_key:
        headers["x-api-key"] = config.api_key
    if config.access_token:
        headers["Authorization"] = f"Bearer {config.access_token}"
    headers.update(config.extra_headers or {})
    return headers


def _parse_retry_after(response: httpx.Response) -> Optional[float]:
    value = response.headers.get("Retry-After")
    if not value:
        return None
    try:
        return float(value)
    except ValueError:
        return None


def _backoff_seconds(attempt: int, retry_after: Optional[float]) -> float:
    if retry_after is not None:
        return min(retry_after, 30.0)
    return min(0.5 * (2 ** attempt), 8.0)


def _decode(response: httpx.Response) -> Any:
    if not response.content:
        return None
    ctype = response.headers.get("Content-Type", "")
    if "application/json" in ctype:
        try:
            return response.json()
        except ValueError:
            return None
    return response.text


def _raise_for_status(response: httpx.Response) -> None:
    if response.status_code < 400:
        return
    payload = _decode(response)
    if not isinstance(payload, dict):
        payload = {"message": str(payload) if payload else None}
    raise error_from_response(
        response.status_code,
        payload,
        retry_after=_parse_retry_after(response),
    )


class SyncTransport:
    """Thin synchronous HTTP layer shared by every resource."""

    def __init__(self, config: ClientConfig, client: Optional[httpx.Client] = None) -> None:
        self.config = config
        timeout = httpx.Timeout(config.timeout, connect=config.connect_timeout)
        self._client = client or httpx.Client(timeout=timeout)
        self._owns_client = client is None

    def request(self, method: str, path: str, *, json: Any = None, params: Any = None) -> Any:
        url = _join_url(self.config.base_url, path)
        headers = _auth_headers(self.config)
        for attempt in range(self.config.max_retries + 1):
            try:
                response = self._client.request(
                    method, url, json=json, params=params, headers=headers
                )
            except httpx.HTTPError as exc:  # network/timeout: retry then surface
                if attempt < self.config.max_retries:
                    time.sleep(_backoff_seconds(attempt, None))
                    continue
                raise TransportError(f"Request to {url} failed: {exc}") from exc

            if response.status_code in _RETRY_STATUSES and attempt < self.config.max_retries:
                time.sleep(_backoff_seconds(attempt, _parse_retry_after(response)))
                continue

            _raise_for_status(response)
            return _decode(response)

        # Only reached if every retry hit a retryable status.
        _raise_for_status(response)  # type: ignore[possibly-undefined]
        return _decode(response)  # type: ignore[possibly-undefined]

    def close(self) -> None:
        if self._owns_client:
            self._client.close()


class AsyncTransport:
    """Thin asynchronous HTTP layer shared by every async resource."""

    def __init__(self, config: ClientConfig, client: Optional[httpx.AsyncClient] = None) -> None:
        self.config = config
        timeout = httpx.Timeout(config.timeout, connect=config.connect_timeout)
        self._client = client or httpx.AsyncClient(timeout=timeout)
        self._owns_client = client is None

    async def request(self, method: str, path: str, *, json: Any = None, params: Any = None) -> Any:
        import asyncio

        url = _join_url(self.config.base_url, path)
        headers = _auth_headers(self.config)
        for attempt in range(self.config.max_retries + 1):
            try:
                response = await self._client.request(
                    method, url, json=json, params=params, headers=headers
                )
            except httpx.HTTPError as exc:
                if attempt < self.config.max_retries:
                    await asyncio.sleep(_backoff_seconds(attempt, None))
                    continue
                raise TransportError(f"Request to {url} failed: {exc}") from exc

            if response.status_code in _RETRY_STATUSES and attempt < self.config.max_retries:
                await asyncio.sleep(_backoff_seconds(attempt, _parse_retry_after(response)))
                continue

            _raise_for_status(response)
            return _decode(response)

        _raise_for_status(response)  # type: ignore[possibly-undefined]
        return _decode(response)  # type: ignore[possibly-undefined]

    async def aclose(self) -> None:
        if self._owns_client:
            await self._client.aclose()


__all__ = ["SyncTransport", "AsyncTransport", "RateLimitError", "_join_url"]
