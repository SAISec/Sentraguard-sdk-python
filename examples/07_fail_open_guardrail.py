"""Make checks non-fatal (fail-open) in one line, so a backend outage never
breaks your app. Flip to "block" for fail-closed.

    python examples/07_fail_open_guardrail.py
"""

import sentraguard

# One global switch. Per-call override is also available: check(text, on_error="block").
sentraguard.configure(on_error="allow")

result = sentraguard.check("hello world")
if result.reasons == ["sentraguard-unreachable"]:
    print("Backend was unreachable — failed open (allowed).")
elif result.blocked:
    print("Blocked:", result.reason)
else:
    print("Allowed.")
