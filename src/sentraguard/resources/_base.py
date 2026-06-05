"""Base classes that hold a transport and a few shared helpers.

Every resource takes exact-wire request bodies. We deliberately do NOT do any
automatic snake_case <-> camelCase conversion, because the backend mixes the two
(``inputValue`` / ``sessionId`` are camelCase but ``ml_risk_profile`` /
``feature_vector`` are snake_case). Each method maps pythonic kwargs to the exact
field names the backend expects, which is both safer and self-documenting.
"""

from __future__ import annotations

from typing import Any, Dict

from .._transport import AsyncTransport, SyncTransport


def compact(data: Dict[str, Any]) -> Dict[str, Any]:
    """Drop keys whose value is ``None`` so we never send nulls the API rejects."""
    return {k: v for k, v in data.items() if v is not None}


class SyncResource:
    def __init__(self, transport: SyncTransport) -> None:
        self._t = transport


class AsyncResource:
    def __init__(self, transport: AsyncTransport) -> None:
        self._t = transport
