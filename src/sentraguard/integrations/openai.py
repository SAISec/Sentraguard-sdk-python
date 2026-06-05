"""Drop-in guardrail for the official ``openai`` SDK.

    # before:  from openai import OpenAI
    from sentraguard.integrations.openai import OpenAI
    client = OpenAI()                                  # same constructor
    client.chat.completions.create(model="gpt-4o", messages=[...])  # auto-guarded

Everything not intercepted is delegated to the real client, so embeddings, files,
models, etc. work unchanged.
"""

from __future__ import annotations

from typing import Any, Optional

from ..facade import SentraGuard
from ._guard import Guard, GuardPolicy, resolve_call_policy


def _require_openai():
    try:
        import openai  # noqa: F401
    except ModuleNotFoundError as exc:  # pragma: no cover
        raise ModuleNotFoundError(
            "The 'openai' package is required for sentraguard.integrations.openai. "
            "Install it with:  pip install 'sentraguard-sdk[openai]'"
        ) from exc
    return openai


def _response_text(resp: Any) -> str:
    try:
        choice = resp.choices[0]
        msg = getattr(choice, "message", None)
        if msg is not None:
            return getattr(msg, "content", "") or ""
        return getattr(choice, "text", "") or ""
    except Exception:
        return ""


def _forwarder_base_url(client: Optional[SentraGuard]) -> str:
    base = (client or SentraGuard()).config.base_url.rstrip("/")
    return f"{base}/api/v1/api-mode/openai"


class _GuardedCompletions:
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


class _GuardedChat:
    def __init__(self, real: Any, guard: Guard) -> None:
        self._real = real
        self.completions = _GuardedCompletions(real.completions, guard)

    def __getattr__(self, name: str) -> Any:
        return getattr(self._real, name)


class OpenAI:
    """Guarded mirror of ``openai.OpenAI``."""

    def __init__(
        self,
        *args: Any,
        sentraguard: Any = None,
        sentraguard_client: Optional[SentraGuard] = None,
        use_forwarder: bool = False,
        **kwargs: Any,
    ) -> None:
        openai = _require_openai()
        policy = _coerce(sentraguard)
        if use_forwarder:
            kwargs.setdefault("base_url", _forwarder_base_url(sentraguard_client))
        self._client = openai.OpenAI(*args, **kwargs)
        self._guard = Guard(client=sentraguard_client, policy=policy)
        self.chat = _GuardedChat(self._client.chat, self._guard)

    def __getattr__(self, name: str) -> Any:
        return getattr(self._client, name)


class _AsyncGuardedCompletions:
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


class _AsyncGuardedChat:
    def __init__(self, real: Any, guard: Guard) -> None:
        self._real = real
        self.completions = _AsyncGuardedCompletions(real.completions, guard)

    def __getattr__(self, name: str) -> Any:
        return getattr(self._real, name)


class AsyncOpenAI:
    """Guarded mirror of ``openai.AsyncOpenAI``."""

    def __init__(
        self,
        *args: Any,
        sentraguard: Any = None,
        sentraguard_client: Optional[SentraGuard] = None,
        use_forwarder: bool = False,
        **kwargs: Any,
    ) -> None:
        openai = _require_openai()
        policy = _coerce(sentraguard)
        if use_forwarder:
            kwargs.setdefault("base_url", _forwarder_base_url(sentraguard_client))
        self._client = openai.AsyncOpenAI(*args, **kwargs)
        self._guard = Guard(client=sentraguard_client, policy=policy)
        self.chat = _AsyncGuardedChat(self._client.chat, self._guard)

    def __getattr__(self, name: str) -> Any:
        return getattr(self._client, name)


def _coerce(sentraguard: Any) -> GuardPolicy:
    if isinstance(sentraguard, GuardPolicy):
        return sentraguard
    if isinstance(sentraguard, dict):
        return GuardPolicy(**{k: v for k, v in sentraguard.items() if k in GuardPolicy.__annotations__})
    if isinstance(sentraguard, str):
        return GuardPolicy(mode=sentraguard)
    return GuardPolicy()


__all__ = ["OpenAI", "AsyncOpenAI"]
