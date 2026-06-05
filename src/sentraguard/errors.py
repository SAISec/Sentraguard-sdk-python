"""Exception taxonomy for the SentraGuard SDK.

Every HTTP error from the backend maps to a typed subclass of
:class:`SentraGuardError`, so callers can catch broadly or narrowly. The
backend returns errors as ``{"error": "<type>", "message": "<text>", ...}``;
:func:`error_from_response` maps the HTTP status code to the right class.
"""

from __future__ import annotations

from typing import Any, Optional


class SentraGuardError(Exception):
    """Base class for every error raised by the SDK."""

    def __init__(
        self,
        message: str,
        *,
        status_code: Optional[int] = None,
        error_type: Optional[str] = None,
        response: Optional[dict] = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.error_type = error_type
        self.response = response or {}

    def __str__(self) -> str:  # pragma: no cover - trivial
        if self.status_code is not None:
            return f"[{self.status_code}] {self.message}"
        return self.message


class ConfigurationError(SentraGuardError):
    """Raised when the SDK cannot resolve a usable configuration (e.g. no base URL)."""


class TransportError(SentraGuardError):
    """Raised when the request never produced an HTTP response (network/timeout)."""


class APIError(SentraGuardError):
    """Base class for errors that carry an HTTP status from the backend."""


class BadRequestError(APIError):
    """HTTP 400 — malformed request / failed validation of inputs."""


class AuthError(APIError):
    """HTTP 401 — missing or invalid credentials."""


class PermissionError_(APIError):
    """HTTP 403 — authenticated but not permitted. Exported as ``PermissionError``."""


class NotFoundError(APIError):
    """HTTP 404 — resource does not exist."""


class PayloadTooLargeError(APIError):
    """HTTP 413 — request body exceeds the server limit."""


class UnsupportedMediaError(APIError):
    """HTTP 415 — unsupported content type / file format."""


class RateLimitError(APIError):
    """HTTP 429 — too many requests. ``retry_after`` is seconds, if provided."""

    def __init__(self, message: str, *, retry_after: Optional[float] = None, **kwargs: Any) -> None:
        super().__init__(message, **kwargs)
        self.retry_after = retry_after


class ServerError(APIError):
    """HTTP 5xx — server-side failure."""


class ServiceUnavailableError(ServerError):
    """HTTP 503 — backend temporarily unavailable."""


class Blocked(SentraGuardError):
    """Raised when a guarded call is blocked by policy.

    Carries the :class:`~sentraguard.models.CheckResult` that triggered the
    block so callers can inspect ``.result.reasons`` / ``.result.risk``.
    """

    def __init__(self, message: str, *, result: Any = None) -> None:
        super().__init__(message)
        self.result = result


_STATUS_MAP = {
    400: BadRequestError,
    401: AuthError,
    403: PermissionError_,
    404: NotFoundError,
    413: PayloadTooLargeError,
    415: UnsupportedMediaError,
    429: RateLimitError,
    503: ServiceUnavailableError,
}


def error_from_response(
    status_code: int,
    payload: Optional[dict],
    *,
    retry_after: Optional[float] = None,
) -> APIError:
    """Build the right :class:`APIError` subclass for an HTTP error response."""
    payload = payload or {}
    error_type = payload.get("error")
    message = payload.get("message") or payload.get("error") or f"HTTP {status_code}"

    cls = _STATUS_MAP.get(status_code)
    if cls is None:
        cls = ServerError if status_code >= 500 else APIError

    if cls is RateLimitError:
        return RateLimitError(
            message,
            retry_after=retry_after,
            status_code=status_code,
            error_type=error_type,
            response=payload,
        )
    return cls(
        message,
        status_code=status_code,
        error_type=error_type,
        response=payload,
    )
