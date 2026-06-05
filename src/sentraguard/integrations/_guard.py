"""Shared guard middleware used by every provider wrapper.

The :class:`Guard` runs a SentraGuard check on the latest user message (and,
optionally, the model response) and applies a policy: block / warn / audit.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, List, Optional, Sequence

from .._default import _extract_user_text, get_default_client
from ..errors import Blocked
from ..facade import SentraGuard
from ..models import CheckResult


@dataclass
class GuardPolicy:
    """How a guard behaves.

    * ``mode``: ``"block"`` (raise :class:`Blocked`), ``"warn"`` (log + proceed),
      ``"audit"`` (emit analytics only, never raise).
    * ``direction``: ``"input"`` (check prompt), ``"output"`` (check response),
      or ``"both"``. Streaming output guarding is not yet supported.
    * ``checks``: which SentraGuard checks to run — ``"prompt"`` (=> /validate) and
      ``"topics"`` (=> /ban-topic).
    * ``topics``: custom banned topics passed to the topic check.
    """

    mode: str = "block"
    direction: str = "input"
    checks: Sequence[str] = field(default_factory=lambda: ("prompt",))
    topics: Optional[List[str]] = None


def _coerce_policy(value: Any, default: GuardPolicy) -> Optional[GuardPolicy]:
    """Resolve a per-call ``sentraguard=`` override into a policy (or None to skip)."""
    if value is False:
        return None
    if value is None or value is True:
        return default
    if isinstance(value, GuardPolicy):
        return value
    if isinstance(value, str):
        return GuardPolicy(mode=value, direction=default.direction,
                           checks=default.checks, topics=default.topics)
    if isinstance(value, dict):
        return GuardPolicy(
            mode=value.get("mode", default.mode),
            direction=value.get("direction", default.direction),
            checks=value.get("checks", default.checks),
            topics=value.get("topics", default.topics),
        )
    return default


class Guard:
    """Runs SentraGuard checks around a provider call."""

    def __init__(self, client: Optional[SentraGuard] = None, policy: Optional[GuardPolicy] = None) -> None:
        self._client = client
        self.policy = policy or GuardPolicy()

    @property
    def client(self) -> SentraGuard:
        return self._client or get_default_client()

    # -------------------------------------------------------------- input guard
    def check_input(self, messages: Any, policy: Optional[GuardPolicy] = None) -> Optional[CheckResult]:
        policy = policy or self.policy
        if policy.direction == "output":
            return None
        text = _extract_user_text(messages)
        if not text:
            return None
        result = self.client.check(text)
        if "topics" in policy.checks:
            topic = self.client.classify(text, topics=policy.topics)
            if topic.is_banned and not result.blocked:
                result = CheckResult(
                    action="block",
                    valid=False,
                    reasons=[f"banned-topic:{','.join(topic.detected_topics) or 'matched'}"],
                    raw=result.raw,
                )
        self._apply(result, policy, where="input")
        return result

    # ------------------------------------------------------------- output guard
    def check_output(self, text: str, policy: Optional[GuardPolicy] = None) -> Optional[CheckResult]:
        policy = policy or self.policy
        if policy.direction not in ("output", "both"):
            return None
        if not text:
            return None
        result = self.client.check(text)
        self._apply(result, policy, where="output")
        return result

    def _apply(self, result: CheckResult, policy: GuardPolicy, *, where: str) -> None:
        if policy.mode == "block" and result.blocked:
            raise Blocked(
                result.reason or f"SentraGuard blocked the {where} content.",
                result=result,
            )
        # "warn" and "audit" do not raise; the result is returned to the caller.


def resolve_call_policy(kwargs: dict, default: GuardPolicy) -> Optional[GuardPolicy]:
    """Pop a per-call ``sentraguard=`` kwarg and resolve it to a policy (or None)."""
    if "sentraguard" in kwargs:
        return _coerce_policy(kwargs.pop("sentraguard"), default)
    return default
