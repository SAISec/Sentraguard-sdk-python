"""Drop-in guardrail for Google's Gemini SDK (``google-genai``).

    # before:  from google import genai
    from sentraguard.integrations.gemini import Client
    client = Client()
    client.models.generate_content(model="gemini-1.5-flash", contents="...")  # guarded

A ``GenerativeModel`` shim is also provided for the legacy
``google-generativeai`` style.
"""

from __future__ import annotations

from typing import Any, Optional

from ..facade import SentraGuard
from ._guard import Guard, GuardPolicy, resolve_call_policy


def _require_genai():
    try:
        from google import genai  # noqa: F401
        return genai
    except ModuleNotFoundError as exc:  # pragma: no cover
        raise ModuleNotFoundError(
            "The 'google-genai' package is required for sentraguard.integrations.gemini. "
            "Install it with:  pip install 'sentraguard-sdk[google]'"
        ) from exc


def _response_text(resp: Any) -> str:
    try:
        text = getattr(resp, "text", None)
        if text:
            return text
        candidates = getattr(resp, "candidates", None) or []
        parts = []
        for cand in candidates:
            content = getattr(cand, "content", None)
            for part in getattr(content, "parts", []) or []:
                t = getattr(part, "text", None)
                if t:
                    parts.append(t)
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


class _GuardedModels:
    def __init__(self, real: Any, guard: Guard) -> None:
        self._real = real
        self._guard = guard

    def generate_content(self, *args: Any, **kwargs: Any) -> Any:
        policy = resolve_call_policy(kwargs, self._guard.policy)
        contents = kwargs.get("contents")
        if contents is None and args:
            # google-genai uses keyword args, but be defensive.
            contents = args[-1]
        if policy is not None:
            self._guard.check_input(contents, policy)
        resp = self._real.generate_content(*args, **kwargs)
        if policy is not None and policy.direction in ("output", "both"):
            self._guard.check_output(_response_text(resp), policy)
        return resp

    def __getattr__(self, name: str) -> Any:
        return getattr(self._real, name)


class Client:
    """Guarded mirror of ``google.genai.Client``."""

    def __init__(self, *args: Any, sentraguard: Any = None,
                 sentraguard_client: Optional[SentraGuard] = None, **kwargs: Any) -> None:
        genai = _require_genai()
        self._client = genai.Client(*args, **kwargs)
        self._guard = Guard(client=sentraguard_client, policy=_coerce(sentraguard))
        self.models = _GuardedModels(self._client.models, self._guard)

    def __getattr__(self, name: str) -> Any:
        return getattr(self._client, name)


class GenerativeModel:
    """Guarded shim resembling the legacy ``google.generativeai.GenerativeModel``.

    Uses the ``google-genai`` client under the hood: ``generate_content(contents)``
    is guarded, then delegated to ``client.models.generate_content(model=...)``.
    """

    def __init__(self, model_name: str, *, sentraguard: Any = None,
                 sentraguard_client: Optional[SentraGuard] = None, **kwargs: Any) -> None:
        genai = _require_genai()
        self._model_name = model_name
        self._client = genai.Client(**kwargs)
        self._guard = Guard(client=sentraguard_client, policy=_coerce(sentraguard))

    def generate_content(self, contents: Any, **kwargs: Any) -> Any:
        policy = resolve_call_policy(kwargs, self._guard.policy)
        if policy is not None:
            self._guard.check_input(contents, policy)
        resp = self._client.models.generate_content(
            model=self._model_name, contents=contents, **kwargs
        )
        if policy is not None and policy.direction in ("output", "both"):
            self._guard.check_output(_response_text(resp), policy)
        return resp


__all__ = ["Client", "GenerativeModel"]
