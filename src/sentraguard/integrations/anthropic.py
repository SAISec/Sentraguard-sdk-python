"""Drop-in guardrail for the official ``anthropic`` SDK.

    # before:  from anthropic import Anthropic
    from sentraguard.integrations.anthropic import Anthropic
    client = Anthropic()
    client.messages.create(model="claude-3-5-sonnet-latest", max_tokens=512,
                           messages=[{"role": "user", "content": "..."}])  # auto-guarded
"""

from __future__ import annotations

from typing import Any, Optional

from ..facade import SentraGuard
from ._guard import Guard, GuardPolicy, resolve_call_policy


def _require_anthropic():
    try:
        import anthropic  # noqa: F401
    except ModuleNotFoundError as exc:  # pragma: no cover
        raise ModuleNotFoundError(
            "The 'anthropic' package is required for sentraguard.integrations.anthropic. "
            "Install it with:  pip install 'sentraguard-sdk[anthropic]'"
        ) from exc
    return anthropic


def _response_text(resp: Any) -> str:
    try:
        blocks = getattr(resp, "content", None) or []
        parts = []
        for block in blocks:
            text = getattr(block, "text", None)
            if text:
                parts.append(text)
        return " ".join(parts)
    except Exception:
        return ""


def _coerce(sentraguard: Any) -> GuardPolicy:
    if isinstance(sentraguard, GuardPolicy):
        return sentraguard
    if isinstance(sentraguard, dict):
        return GuardPolicy(**{k: v for k, v in sentraguard.items() if k in GuardPolicy.__annotations__})
    if isinstance(sentraguard, str):
        return GuardPolicy(mode=sentraguard)
    return GuardPolicy()


class _GuardedMessages:
    def __init__(self, real: Any, guard: Guard) -> None:
        self._real = real
        self._guard = guard

    def create(self, *args: Any, **kwargs: Any) -> Any:
        policy = resolve_call_policy(kwargs, self._guard.policy)
        if policy is not None:
            self._guard.check_input(kwargs.get("messages"), policy)
        resp = self._real.create(*args, **kwargs)
        if policy is not None and policy.direction in ("output", "both") and not kwargs.get("stream"):
            self._guard.check_output(_response_text(resp), policy)
        return resp

    def __getattr__(self, name: str) -> Any:
        return getattr(self._real, name)


class _AsyncGuardedMessages:
    def __init__(self, real: Any, guard: Guard) -> None:
        self._real = real
        self._guard = guard

    async def create(self, *args: Any, **kwargs: Any) -> Any:
        policy = resolve_call_policy(kwargs, self._guard.policy)
        if policy is not None:
            self._guard.check_input(kwargs.get("messages"), policy)
        resp = await self._real.create(*args, **kwargs)
        if policy is not None and policy.direction in ("output", "both") and not kwargs.get("stream"):
            self._guard.check_output(_response_text(resp), policy)
        return resp

    def __getattr__(self, name: str) -> Any:
        return getattr(self._real, name)


class Anthropic:
    """Guarded mirror of ``anthropic.Anthropic``."""

    def __init__(self, *args: Any, sentraguard: Any = None,
                 sentraguard_client: Optional[SentraGuard] = None, **kwargs: Any) -> None:
        anthropic = _require_anthropic()
        self._client = anthropic.Anthropic(*args, **kwargs)
        self._guard = Guard(client=sentraguard_client, policy=_coerce(sentraguard))
        self.messages = _GuardedMessages(self._client.messages, self._guard)

    def __getattr__(self, name: str) -> Any:
        return getattr(self._client, name)


class AsyncAnthropic:
    """Guarded mirror of ``anthropic.AsyncAnthropic``."""

    def __init__(self, *args: Any, sentraguard: Any = None,
                 sentraguard_client: Optional[SentraGuard] = None, **kwargs: Any) -> None:
        anthropic = _require_anthropic()
        self._client = anthropic.AsyncAnthropic(*args, **kwargs)
        self._guard = Guard(client=sentraguard_client, policy=_coerce(sentraguard))
        self.messages = _AsyncGuardedMessages(self._client.messages, self._guard)

    def __getattr__(self, name: str) -> Any:
        return getattr(self._client, name)


__all__ = ["Anthropic", "AsyncAnthropic"]
