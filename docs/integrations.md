# Provider integrations (drop-in guardrails)

Each wrapper mirrors the official provider client. Change one import; your call sites
stay the same. Prompts (and optionally responses) flow through SentraGuard's existing
`/validate` and `/ban-topic` endpoints before/after the provider call.

Install the matching extra:

```bash
pip install "sentraguard-sdk[openai]"      # or [anthropic], [google], [all]
```

## OpenAI

```python
# before:  from openai import OpenAI
from sentraguard.integrations.openai import OpenAI, AsyncOpenAI

client = OpenAI()
client.chat.completions.create(model="gpt-4o", messages=[...])   # raises Blocked if unsafe
```

## Anthropic

```python
from sentraguard.integrations.anthropic import Anthropic, AsyncAnthropic

client = Anthropic()
client.messages.create(model="claude-3-5-sonnet-latest", max_tokens=512, messages=[...])
```

## Gemini (google-genai)

```python
from sentraguard.integrations.gemini import Client, GenerativeModel

client = Client()
client.models.generate_content(model="gemini-1.5-flash", contents="...")
```

## Controlling the guard

Pass `sentraguard=` to the constructor (applies to all calls) or to an individual
`create()` (per-call override):

| Value | Effect |
|---|---|
| `"block"` (default) | raise `sentraguard.Blocked` if blocked |
| `"warn"` | log + proceed (never raises) |
| `"audit"` | emit analytics only |
| `False` | skip the guard for this call |
| `{"direction": "both", "checks": ("prompt", "topics"), "topics": [...]}` | fine-grained policy |

```python
client = OpenAI(sentraguard={"direction": "both"})        # check input AND output
client.chat.completions.create(..., sentraguard=False)    # bypass once
client.chat.completions.create(..., sentraguard="warn")   # don't raise, just log
```

- **Input** is always checked (works with streaming too).
- **Output** checking (`direction="output"|"both"`) applies to non-streaming
  responses; streaming-output guarding is not yet supported.

## Without swapping your client

If you'd rather not change the client, guard the messages yourself:

```python
import sentraguard
sentraguard.guard_messages(messages, provider="openai")   # raises Blocked if unsafe
```

## Optional: route through the backend forwarder

The OpenAI wrapper can also send the actual provider call through SentraGuard's
existing OpenAI-compatible endpoint (when the backend has the forwarder enabled):

```python
client = OpenAI(use_forwarder=True)
```
