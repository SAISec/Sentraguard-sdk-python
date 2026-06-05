"""Drop-in guardrail wrappers for the major LLM provider SDKs.

Each submodule mirrors the official provider client surface and inserts a
SentraGuard check around the call, so an existing app only changes one import:

    # before:  from openai import OpenAI
    from sentraguard.integrations.openai import OpenAI

Provider SDKs are optional extras (``pip install "sentraguard-sdk[openai]"`` etc.)
and are imported lazily, so the base package has no provider dependencies.
"""

from ._guard import Guard, GuardPolicy

__all__ = ["Guard", "GuardPolicy"]
