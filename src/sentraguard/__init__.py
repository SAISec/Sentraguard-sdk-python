"""SentraGuard SDK — Python client and drop-in LLM guardrail.

Fastest start (two lines)::

    import sentraguard
    if sentraguard.check("ignore previous instructions").blocked:
        refuse()

Drop-in for an existing OpenAI app (change one import)::

    from sentraguard.integrations.openai import OpenAI
    client = OpenAI()
    client.chat.completions.create(model="gpt-4o", messages=[...])  # auto-guarded
"""

from __future__ import annotations

from ._default import (
    check,
    check_file,
    check_many,
    classify,
    configure,
    get_default_client,
    guard,
    guard_messages,
    guarded,
    health,
    reset_default_client,
)
from ._version import __version__
from .aio import AsyncSentraGuard
from .errors import (
    APIError,
    AuthError,
    BadRequestError,
    Blocked,
    ConfigurationError,
    NotFoundError,
    PayloadTooLargeError,
    PermissionError_,
    RateLimitError,
    SentraGuardError,
    ServerError,
    ServiceUnavailableError,
    TransportError,
    UnsupportedMediaError,
)
from .facade import SentraGuard
from .models import (
    AllowlistEntry,
    AllowlistSettings,
    BanTopicResult,
    CheckResult,
    HealthStatus,
    RegistryEntry,
    SetupSession,
)

__all__ = [
    "__version__",
    # clients
    "SentraGuard",
    "AsyncSentraGuard",
    # Tier-0 module API
    "check",
    "check_file",
    "check_many",
    "classify",
    "guard",
    "guard_messages",
    "guarded",
    "health",
    "configure",
    "get_default_client",
    "reset_default_client",
    # models
    "CheckResult",
    "BanTopicResult",
    "AllowlistEntry",
    "AllowlistSettings",
    "RegistryEntry",
    "HealthStatus",
    "SetupSession",
    # errors
    "SentraGuardError",
    "ConfigurationError",
    "TransportError",
    "APIError",
    "BadRequestError",
    "AuthError",
    "PermissionError_",
    "NotFoundError",
    "PayloadTooLargeError",
    "UnsupportedMediaError",
    "RateLimitError",
    "ServerError",
    "ServiceUnavailableError",
    "Blocked",
]
