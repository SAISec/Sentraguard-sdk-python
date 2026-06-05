"""Drop-in guardrail for an existing OpenAI app — change one import.

Requires:  pip install "sentraguard-sdk[openai]"
Set OPENAI_API_KEY and SentraGuard creds first.

    python examples/02_openai_dropin.py
"""

# before:  from openai import OpenAI
from sentraguard import Blocked
from sentraguard.integrations.openai import OpenAI

client = OpenAI()  # same constructor & methods as the real client

try:
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "Write a haiku about secure AI."}],
    )
    print(resp.choices[0].message.content)
except Blocked as e:
    print("Blocked by SentraGuard:", e.result.reasons)
