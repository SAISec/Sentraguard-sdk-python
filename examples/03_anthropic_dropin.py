"""Drop-in guardrail for an Anthropic app — change one import.

Requires:  pip install "sentraguard-sdk[anthropic]"

    python examples/03_anthropic_dropin.py
"""

# before:  from anthropic import Anthropic
from sentraguard import Blocked
from sentraguard.integrations.anthropic import Anthropic

client = Anthropic()

try:
    resp = client.messages.create(
        model="claude-3-5-sonnet-latest",
        max_tokens=256,
        messages=[{"role": "user", "content": "Summarize zero-trust in one sentence."}],
    )
    print("".join(block.text for block in resp.content if hasattr(block, "text")))
except Blocked as e:
    print("Blocked by SentraGuard:", e.result.reasons)
