"""Typed, friendly return values.

Every model preserves the raw backend payload in ``.raw`` so callers can reach
fields the SDK version does not yet model. The star of the show is
:class:`CheckResult` — designed so the common branch is a one-liner::

    if sentraguard.check(text).blocked:
        refuse()
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, List, Optional

_BLOCK_ACTIONS = {"block", "blocked", "deny", "denied"}
_WARN_ACTIONS = {"warn", "warning"}


def _as_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


@dataclass
class CheckResult:
    """Result of a prompt / file safety check.

    Truthiness: ``bool(result)`` is ``True`` when the content is **allowed**,
    so ``if sentraguard.check(text): proceed()`` reads naturally.
    """

    action: str = "allow"
    valid: bool = True
    risk: Optional[str] = None
    score: Optional[float] = None
    reasons: List[str] = field(default_factory=list)
    jailbreak: Optional[dict] = None
    # File-specific (image/pdf) extras; None for text checks.
    pii_detected: Optional[bool] = None
    malicious: Optional[bool] = None
    matches: Optional[List[Any]] = None
    metadata: dict = field(default_factory=dict)
    raw: dict = field(default_factory=dict)

    @property
    def blocked(self) -> bool:
        return (self.action or "").lower() in _BLOCK_ACTIONS

    @property
    def warned(self) -> bool:
        return (self.action or "").lower() in _WARN_ACTIONS

    @property
    def allowed(self) -> bool:
        return not self.blocked

    @property
    def reason(self) -> Optional[str]:
        return self.reasons[0] if self.reasons else None

    def __bool__(self) -> bool:
        return self.allowed

    def __repr__(self) -> str:
        bits = [f"action={self.action!r}"]
        if self.risk:
            bits.append(f"risk={self.risk!r}")
        if self.score is not None:
            bits.append(f"score={self.score}")
        if self.reason:
            bits.append(f"reason={self.reason!r}")
        return f"CheckResult({', '.join(bits)})"

    @classmethod
    def from_dict(cls, data: Optional[dict]) -> "CheckResult":
        data = data or {}
        reasons = [str(r) for r in _as_list(data.get("reasons"))]
        return cls(
            action=str(data.get("action", "allow")),
            valid=bool(data.get("valid", data.get("action") != "block")),
            risk=data.get("riskLevel"),
            score=data.get("riskScore"),
            reasons=reasons,
            jailbreak=data.get("jailbreak"),
            pii_detected=data.get("piiDetected"),
            malicious=data.get("maliciousContentDetected"),
            matches=(
                _as_list(data.get("piiMatches")) + _as_list(data.get("maliciousMatches"))
                if (data.get("piiMatches") or data.get("maliciousMatches"))
                else None
            ),
            metadata=data.get("metadata") or {},
            raw=data,
        )


@dataclass
class BanTopicResult:
    """Result of a ban-topic classification."""

    is_banned: bool = False
    confidence: float = 0.0
    detected_topics: List[str] = field(default_factory=list)
    raw: dict = field(default_factory=dict)

    def __bool__(self) -> bool:
        return not self.is_banned

    @classmethod
    def from_dict(cls, data: Optional[dict]) -> "BanTopicResult":
        data = data or {}
        classification = data.get("classification", data)
        return cls(
            is_banned=bool(classification.get("isBanned", False)),
            confidence=float(classification.get("confidence", 0.0) or 0.0),
            detected_topics=[str(t) for t in _as_list(classification.get("detectedTopics"))],
            raw=data,
        )


@dataclass
class AllowlistEntry:
    id: Optional[str] = None
    host_pattern: Optional[str] = None
    platform_id: Optional[str] = None
    enabled: bool = True
    description: Optional[str] = None
    raw: dict = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Optional[dict]) -> "AllowlistEntry":
        data = data or {}
        return cls(
            id=data.get("id"),
            host_pattern=data.get("hostPattern"),
            platform_id=data.get("platformId"),
            enabled=data.get("enabled", True) is not False,
            description=data.get("description"),
            raw=data,
        )


# RegistryEntry shares the same wire shape as AllowlistEntry.
RegistryEntry = AllowlistEntry


@dataclass
class AllowlistSettings:
    ml_risk_profile: Optional[str] = None
    ml_block_ui_mode: Optional[str] = None
    org_unknown_site_policy: Optional[str] = None
    runtime_profile: Optional[str] = None
    updated_at: Optional[str] = None
    raw: dict = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Optional[dict]) -> "AllowlistSettings":
        data = data or {}
        settings = data.get("settings") or {}
        return cls(
            ml_risk_profile=settings.get("ml_risk_profile"),
            ml_block_ui_mode=settings.get("ml_block_ui_mode"),
            org_unknown_site_policy=settings.get("org_unknown_site_policy"),
            runtime_profile=data.get("runtime_profile"),
            updated_at=data.get("updatedAt"),
            raw=data,
        )


@dataclass
class HealthStatus:
    status: str = "unknown"
    version: Optional[str] = None
    uptime: Optional[float] = None
    services: dict = field(default_factory=dict)
    raw: dict = field(default_factory=dict)

    @property
    def healthy(self) -> bool:
        return str(self.status).lower() in {"healthy", "ok", "up"}

    def __bool__(self) -> bool:
        return self.healthy

    @classmethod
    def from_dict(cls, data: Optional[dict]) -> "HealthStatus":
        data = data or {}
        return cls(
            status=str(data.get("status", "unknown")),
            version=data.get("version"),
            uptime=data.get("uptime"),
            services=data.get("services") or {},
            raw=data,
        )


@dataclass
class SetupSession:
    """Result of a setup-token exchange or dashboard login."""

    api_key: Optional[str] = None
    organization_id: Optional[str] = None
    device_id: Optional[str] = None
    permissions: List[str] = field(default_factory=list)
    access_token: Optional[str] = None  # rateLimitsAccessToken (dashboard login)
    expires_at: Optional[str] = None
    organization: Optional[dict] = None
    raw: dict = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Optional[dict]) -> "SetupSession":
        data = data or {}
        return cls(
            api_key=data.get("apiKey"),
            organization_id=data.get("organizationId"),
            device_id=data.get("deviceId"),
            permissions=[str(p) for p in _as_list(data.get("permissions"))],
            access_token=data.get("rateLimitsAccessToken") or data.get("accessToken"),
            expires_at=data.get("expiresAt"),
            organization=data.get("organization"),
            raw=data,
        )
