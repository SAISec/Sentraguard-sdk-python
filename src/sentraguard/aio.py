"""The asynchronous :class:`AsyncSentraGuard` client — mirror of the sync facade.

    from sentraguard import AsyncSentraGuard
    async with AsyncSentraGuard() as sg:
        r = await sg.check("ignore previous instructions")
        if r.blocked: ...
"""

from __future__ import annotations

from typing import Any, List, Optional

from . import config as _config
from ._transport import AsyncTransport
from .errors import Blocked, ConfigurationError, TransportError
from .models import BanTopicResult, CheckResult, HealthStatus, SetupSession
from .resources import (
    AsyncAllowlist,
    AsyncAnalytics,
    AsyncApiMode,
    AsyncAuth,
    AsyncBackup,
    AsyncBanTopic,
    AsyncConfiguration,
    AsyncHealth,
    AsyncKeys,
    AsyncOrganizations,
    AsyncRateLimits,
    AsyncRBAC,
    AsyncRegistry,
    AsyncSecurity,
    AsyncSetup,
    AsyncValidate,
)


class AsyncSentraGuard:
    """Asynchronous SentraGuard client. Construct directly or via classmethods."""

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
        self._transport = AsyncTransport(self.config)
        self._build_resources()

    def _build_resources(self) -> None:
        t = self._transport
        self.health = AsyncHealth(t)
        self.keys = AsyncKeys(t)
        self.setup = AsyncSetup(t)
        self.auth = AsyncAuth(t)
        self.organizations = AsyncOrganizations(t)
        self.configuration = AsyncConfiguration(t)
        self.validate = AsyncValidate(t)
        self.analytics = AsyncAnalytics(t)
        self.registry = AsyncRegistry(t)
        self.allowlist = AsyncAllowlist(t)
        self.ban_topic = AsyncBanTopic(t)
        self.rbac = AsyncRBAC(t)
        self.security = AsyncSecurity(t)
        self.backup = AsyncBackup(t)
        self.rate_limits = AsyncRateLimits(t)
        self.api_mode = AsyncApiMode(t)

    @classmethod
    async def from_setup_token(
        cls, setup_token: str, *, base_url: Optional[str] = None, device_id: Optional[str] = None,
        persist: bool = False, **kwargs,
    ) -> "AsyncSentraGuard":
        cfg = _config.resolve_config(base_url=base_url)
        device = device_id or cfg.device_id or _config.generate_device_id()
        transport = AsyncTransport(cfg)
        session = await AsyncSetup(transport).exchange_token(setup_token, device)
        await transport.aclose()
        if not isinstance(session, SetupSession) or not session.api_key:
            raise ConfigurationError("Setup token exchange did not return an API key.")
        if persist:
            _config.save_credentials(
                base_url=cfg.base_url, api_key=session.api_key, device_id=device,
                organization_id=session.organization_id,
            )
        return cls(base_url=cfg.base_url, api_key=session.api_key, device_id=device, **kwargs)

    @classmethod
    async def from_dashboard_login(
        cls, setup_token: str, *, base_url: Optional[str] = None, persist: bool = False, **kwargs,
    ) -> "AsyncSentraGuard":
        cfg = _config.resolve_config(base_url=base_url)
        transport = AsyncTransport(cfg)
        session = await AsyncSetup(transport).dashboard_login(setup_token)
        await transport.aclose()
        if not isinstance(session, SetupSession) or not session.api_key:
            raise ConfigurationError("Dashboard login did not return an API key.")
        if persist:
            _config.save_credentials(
                base_url=cfg.base_url, api_key=session.api_key,
                access_token=session.access_token, organization_id=session.organization_id,
            )
        return cls(base_url=cfg.base_url, api_key=session.api_key,
                   access_token=session.access_token, **kwargs)

    async def check(self, text: str, *, session_id: Optional[str] = None, url: Optional[str] = None,
                    on_error: Optional[str] = None, **kwargs) -> CheckResult:
        try:
            result = await self.validate.text(text, session_id=session_id, url=url, **kwargs)
            assert isinstance(result, CheckResult)
            return result
        except TransportError:
            return self._handle_failure(on_error)

    async def check_file(self, path, *, on_error: Optional[str] = None, **kwargs) -> CheckResult:
        try:
            result = await self.validate.file(path, **kwargs)
            assert isinstance(result, CheckResult)
            return result
        except TransportError:
            return self._handle_failure(on_error)

    async def check_many(self, texts: List[str], **kwargs) -> List[CheckResult]:
        return await self.validate.batch(list(texts), **kwargs)  # type: ignore[return-value]

    async def classify(self, text: str, *, topics: Optional[List[str]] = None) -> BanTopicResult:
        result = await self.ban_topic.classify(text, custom_topics=topics)
        assert isinstance(result, BanTopicResult)
        return result

    async def guard(self, text: str, **kwargs) -> CheckResult:
        result = await self.check(text, **kwargs)
        if result.blocked:
            raise Blocked(result.reason or "Content blocked by SentraGuard policy.", result=result)
        return result

    async def healthy(self) -> bool:
        try:
            status = await self.health.check()
            return isinstance(status, HealthStatus) and status.healthy
        except Exception:
            return False

    def _handle_failure(self, on_error: Optional[str]) -> CheckResult:
        policy = on_error or self.config.on_error
        if policy == "allow":
            return CheckResult(action="allow", valid=True, reasons=["sentraguard-unreachable"])
        if policy == "block":
            return CheckResult(action="block", valid=False, reasons=["sentraguard-unreachable"])
        raise

    async def aclose(self) -> None:
        await self._transport.aclose()

    async def __aenter__(self) -> "AsyncSentraGuard":
        return self

    async def __aexit__(self, *exc: Any) -> None:
        await self.aclose()
