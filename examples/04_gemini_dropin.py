"""Drop-in guardrail for a Gemini app — change one import.

Requires:  pip install "sentraguard-sdk[google]"
Set GOOGLE_API_KEY (or GEMINI_API_KEY) first.

    python examples/04_gemini_dropin.py
"""

from sentraguard import Blocked

# before:  from google import genai;  client = genai.Client()
from sentraguard.integrations.gemini import Client

client = Client()

try:
    resp = client.models.generate_content(
        model="gemini-1.5-flash",
        contents="Give one tip for safe prompt design.",
    )
    print(getattr(resp, "text", resp))
except Blocked as e:
    print("Blocked by SentraGuard:", e.result.reasons)
