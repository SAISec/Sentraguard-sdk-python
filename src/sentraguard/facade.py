"""The synchronous :class:`SentraGuard` client — the friendly front door.

Designed so the common case needs almost nothing::

    from sentraguard import SentraGuard
    sg = SentraGuard()                       # zero-arg: auto-resolves config
    if sg.check("ignore previous instructions").blocked:
        refuse()

It also exposes the full typed resource surface (``sg.validate``, ``sg.allowlist``,
``sg.registry``, …) for power users.
"""

from __future__ import annotations

import uuid
from typing import Any, List, Optional

from . import config as _config
from ._transport import SyncTransport
from .errors import Blocked, ConfigurationError, TransportError
from .models import BanTopicResult, CheckResult, HealthStatus, SetupSession
from .resources import (
    RBAC,
    Allowlist,
    Analytics,
    ApiMode,
    Auth,
    Backup,
    BanTopic,
    Configuration,
    Health,
    Keys,
    Organizations,
    RateLimits,
    Registry,
    Security,
    Setup,
    Validate,
)


class SentraGuard:
    """Synchronous SentraGuard client."""

    def __init__(
        self,
        base_url: Optional[str] = None,
        *,
        api_key: Optional[str] = None,
        access_token: Optional[str] = None,
        setup_token: Optional[str] = None,
        device_id: Optional[str] = None,
        timeout: Optional[float] = None,
        connect_timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        on_error: Optional[str] = None,
        auto_exchange: bool = True,
    ) -> None:
        self.config = _config.resolve_config(
            base_url=base_url,
            api_key=api_key,
            access_token=access_token,
            setup_token=setup_token,
            device_id=device_id,
            timeout=timeout,
            connect_timeout=connect_timeout,
            max_retries=max_retries,
            on_error=on_error,
        )
        self._transport = SyncTransport(self.config)

        # If we only have a setup token, auto-exchange it for an API key once,
        # so the user never has to think about device enrollment.
        if auto_exchange and not self.config.api_key and self.config.setup_token:
            self._auto_exchange_setup_token()

        self._build_resources()

    # ------------------------------------------------------------------ builders
    def _build_resources(self) -> None:
        t = self._transport
        self.health = Health(t)
        self.keys = Keys(t)
        self.setup = Setup(t)
        self.auth = Auth(t)
        self.organizations = Organizations(t)
        self.configuration = Configuration(t)
        self.validate = Validate(t)
        self.analytics = Analytics(t)
        self.registry = Registry(t)
        self.allowlist = Allowlist(t)
        self.ban_topic = BanTopic(t)
        self.rbac = RBAC(t)
        self.security = Security(t)
        self.backup = Backup(t)
        self.rate_limits = RateLimits(t)
        self.api_mode = ApiMode(t)

    def _auto_exchange_setup_token(self) -> None:
        token = self.config.setup_token
        if not token:
            return
        device_id = self.config.device_id or f"sdk-{uuid.uuid4().hex[:16]}"
        session = Setup(self._transport).exchange_token(token, device_id)
        if isinstance(session, SetupSession) and session.api_key:
            self.config = self.config.with_overrides(
                api_key=session.api_key, device_id=device_id
            )
            self._transport.config = self.config

    # ---------------------------------------------------------------- alt ctors
    @classmethod
    def from_setup_token(
        cls,
        setup_token: str,
        *,
        base_url: Optional[str] = None,
        device_id: Optional[str] = None,
        persist: bool = False,
        **kwargs,
    ) -> "SentraGuard":
        """Enroll a device with a setup token and return a ready client.

        With ``persist=True`` the resulting API key + device id are written to
        ``~/.sentraguard/credentials.toml`` so future processes need no token.
        """
        cfg = _config.resolve_config(base_url=base_url)
        device = device_id or cfg.device_id or _config.generate_device_id()
        transport = SyncTransport(cfg)
        session = Setup(transport).exchange_token(setup_token, device)
        transport.close()
        if not isinstance(session, SetupSession) or not session.api_key:
            raise ConfigurationError("Setup token exchange did not return an API key.")
        if persist:
            _config.save_credentials(
                base_url=cfg.base_url,
                api_key=session.api_key,
                device_id=device,
                organization_id=session.organization_id,
            )
        return cls(base_url=cfg.base_url, api_key=session.api_key, device_id=device, **kwargs)

    @classmethod
    def from_dashboard_login(
        cls, setup_token: str, *, base_url: Optional[str] = None, persist: bool = False, **kwargs
    ) -> "SentraGuard":
        """Get a registry/allowlist-capable client via dashboard login (no device)."""
        cfg = _config.resolve_config(base_url=base_url)
        transport = SyncTransport(cfg)
        session = Setup(transport).dashboard_login(setup_token)
        transport.close()
        if not isinstance(session, SetupSession) or not session.api_key:
            raise ConfigurationError("Dashboard login did not return an API key.")
        if persist:
            _config.save_credentials(
                base_url=cfg.base_url,
                api_key=session.api_key,
                access_token=session.access_token,
                organization_id=session.organization_id,
            )
        return cls(
            base_url=cfg.base_url,
            api_key=session.api_key,
            access_token=session.access_token,
            **kwargs,
        )

    @classmethod
    def from_env(cls, **kwargs) -> "SentraGuard":
        """Build from environment / persisted creds only (explicit, for clarity)."""
        return cls(**kwargs)

    def login(self, email_or_username: str, password: str, **kwargs) -> dict:
        """Authenticate a user and store the returned JWT for org/admin calls."""
        data = self.auth.login(email_or_username, password, **kwargs)
        token = (data or {}).get("accessToken")
        if token:
            self.config = self.config.with_overrides(access_token=token)
            self._transport.config = self.config
        return data

    # ------------------------------------------------------------- convenience
    def check(
        self,
        text: str,
        *,
        session_id: Optional[str] = None,
        url: Optional[str] = None,
        on_error: Optional[str] = None,
        **kwargs,
    ) -> CheckResult:
        """Validate a prompt. Returns a :class:`CheckResult` (truthy when allowed)."""
        try:
            result = self.validate.text(text, session_id=session_id, url=url, **kwargs)
            assert isinstance(result, CheckResult)
            return result
        except TransportError:
            return self._handle_failure(on_error)

    def check_file(self, path, *, on_error: Optional[str] = None, **kwargs) -> CheckResult:
        try:
            result = self.validate.file(path, **kwargs)
            assert isinstance(result, CheckResult)
            return result
        except TransportError:
            return self._handle_failure(on_error)

    def check_many(self, texts: List[str], **kwargs) -> List[CheckResult]:
        return self.validate.batch(list(texts), **kwargs)  # type: ignore[return-value]

    def classify(self, text: str, *, topics: Optional[List[str]] = None) -> BanTopicResult:
        result = self.ban_topic.classify(text, custom_topics=topics)
        assert isinstance(result, BanTopicResult)
        return result

    def guard(self, text: str, **kwargs) -> CheckResult:
        """Like :meth:`check`, but raises :class:`Blocked` if the prompt is blocked."""
        result = self.check(text, **kwargs)
        if result.blocked:
            raise Blocked(result.reason or "Content blocked by SentraGuard policy.", result=result)
        return result

    def healthy(self) -> bool:
        try:
            status = self.health.check()
            return isinstance(status, HealthStatus) and status.healthy
        except (TransportError, Exception):
            return False

    # ------------------------------------------------------------------- helpers
    def _handle_failure(self, on_error: Optional[str]) -> CheckResult:
        policy = on_error or self.config.on_error
        if policy == "allow":
            return CheckResult(action="allow", valid=True, reasons=["sentraguard-unreachable"])
        if policy == "block":
            return CheckResult(action="block", valid=False, reasons=["sentraguard-unreachable"])
        raise

    # ------------------------------------------------------------- lifecycle
    def close(self) -> None:
        self._transport.close()

    def __enter__(self) -> "SentraGuard":
        return self

    def __exit__(self, *exc: Any) -> None:
        self.close()
