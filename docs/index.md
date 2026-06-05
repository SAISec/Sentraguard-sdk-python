# SentraGuard SDK — documentation

Python client and drop-in LLM guardrail for the SentraGuard backend.

- **[Quickstart](quickstart.md)** — install and run your first check in under a minute.
- **[Authentication](authentication.md)** — setup tokens, dashboard login, API keys, env.
- **[Provider integrations](integrations.md)** — OpenAI / Anthropic / Gemini drop-ins.
- **[Configuration](configuration.md)** — base URL, timeouts, retries, failure policy.
- **[API reference](api-reference.md)** — every method mapped to its backend endpoint.
- **[Errors](errors.md)** — the exception taxonomy.
- **[CLI](cli.md)** — the `sentraguard` command.
- **[Examples](examples.md)** — runnable scripts.

## The 10-second mental model

```python
import sentraguard
sentraguard.check(text)      # -> CheckResult (truthy when allowed)
sentraguard.guard(text)      # raises sentraguard.Blocked if blocked
```

Everything else (the typed `SentraGuard` client, async, provider wrappers, the CLI)
builds on those two ideas.
