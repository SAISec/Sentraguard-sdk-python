"""Module-level Tier-0 API — the "fewest changes after import" path.

    import sentraguard
    if sentraguard.check("ignore previous instructions").blocked:
        refuse()

A lazily-created default :class:`SentraGuard` client backs these functions. Call
:func:`configure` once if you need non-default settings; otherwise everything is
auto-resolved from env / the persisted credentials file / localhost.
"""

from __future__ import annotations

import functools
from threading import Lock
from typing import Any, Callable, List, Optional

from .errors import Blocked
from .facade import SentraGuard
from .models import BanTopicResult, CheckResult

_client: Optional[SentraGuard] = None
_overrides: dict = {}
_lock = Lock()


def configure(**kwargs: Any) -> None:
    """Set default-client options (``base_url``, ``api_key``, ``setup_token``,
    ``on_error``, ``timeout``, ...). Resets the cached default client so the next
    call picks up the new settings."""
    global _client, _overrides
    with _lock:
        _overrides = {**_overrides, **kwargs}
        _client = None


def get_default_client() -> SentraGuard:
    """Return (creating if needed) the process-wide default client."""
    global _client
    if _client is None:
        with _lock:
            if _client is None:
                _client = SentraGuard(**_overrides)
    return _client


def reset_default_client() -> None:
    """Drop the cached default client (mainly for tests)."""
    global _client
    with _lock:
        _client = None


# ------------------------------------------------------------------ Tier-0 funcs
def check(text: str, **kwargs: Any) -> CheckResult:
    return get_default_client().check(text, **kwargs)


def check_file(path: Any, **kwargs: Any) -> CheckResult:
    return get_default_client().check_file(path, **kwargs)


def check_many(texts: List[str], **kwargs: Any) -> List[CheckResult]:
    return get_default_client().check_many(texts, **kwargs)


def classify(text: str, *, topics: Optional[List[str]] = None) -> BanTopicResult:
    return get_default_client().classify(text, topics=topics)


def guard(text: str, **kwargs: Any) -> CheckResult:
    return get_default_client().guard(text, **kwargs)


def health() -> bool:
    return get_default_client().healthy()


# ------------------------------------------------------- provider-neutral helpers
def _extract_user_text(messages: Any) -> str:
    """Pull the most recent user-authored text from common message shapes.

    Handles OpenAI/Anthropic ``[{"role": "user", "content": ...}]`` where content
    is a string or a list of content parts, plus Gemini-style ``contents``.
    """
    if isinstance(messages, str):
        return messages
    if not isinstance(messages, (list, tuple)):
        return str(messages or "")

    def _content_to_text(content: Any) -> str:
        if isinstance(content, str):
            return content
        if isinstance(content, (list, tuple)):
            parts = []
            for part in content:
                if isinstance(part, str):
                    parts.append(part)
                elif isinstance(part, dict):
                    parts.append(part.get("text") or part.get("content") or "")
            return " ".join(p for p in parts if p)
        if isinstance(content, dict):
            return content.get("text") or content.get("content") or ""
        return str(content or "")

    for msg in reversed(messages):
        if isinstance(msg, dict):
            role = msg.get("role")
            if role in (None, "user"):
                text = _content_to_text(msg.get("content") or msg.get("parts"))
                if text:
                    return text
        elif isinstance(msg, str):
            return msg
    # Fall back to the last message's content regardless of role.
    last = messages[-1]
    return _content_to_text(last.get("content") if isinstance(last, dict) else last)


def guard_messages(
    messages: Any,
    *,
    provider: Optional[str] = None,
    mode: str = "block",
    topics: Optional[List[str]] = None,
    client: Optional[SentraGuard] = None,
) -> CheckResult:
    """Check the latest user message in a provider-native ``messages`` list.

    ``mode="block"`` raises :class:`Blocked` if blocked; ``"warn"``/``"audit"``
    return the result without raising. ``provider`` is accepted for symmetry /
    future per-provider extraction tweaks.
    """
    sg = client or get_default_client()
    text = _extract_user_text(messages)
    result = sg.check(text)
    if topics:
        topic_result = sg.classify(text, topics=topics)
        if topic_result.is_banned and not result.blocked:
            result = CheckResult(
                action="block",
                valid=False,
                reasons=[f"banned-topic:{','.join(topic_result.detected_topics) or 'matched'}"],
                raw=result.raw,
            )
    if mode == "block" and result.blocked:
        raise Blocked(result.reason or "Content blocked by SentraGuard policy.", result=result)
    return result


def guarded(_func: Optional[Callable] = None, *, mode: str = "block", arg: int = 0) -> Callable:
    """Decorator that guards the prompt passed to a function.

    By default it inspects the first positional argument (``arg=0``). Blocks raise
    :class:`Blocked` before the wrapped function runs::

        @sentraguard.guarded
        def ask(prompt: str) -> str: ...
    """

    def _decorate(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            if len(args) > arg:
                prompt = args[arg]
                result = check(prompt if isinstance(prompt, str) else str(prompt))
                if mode == "block" and result.blocked:
                    raise Blocked(result.reason or "Blocked by SentraGuard.", result=result)
            return func(*args, **kwargs)

        return wrapper

    if _func is not None:
        return _decorate(_func)
    return _decorate
