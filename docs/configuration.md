# Configuration

All options can be passed to `SentraGuard(...)` / `AsyncSentraGuard(...)`, or set once
globally for the module-level API via `sentraguard.configure(...)`.

| Option | Default | Meaning |
|---|---|---|
| `base_url` | `http://127.0.0.1:3001` | Backend root (the SDK appends `/api/v1`). |
| `api_key` | — | `x-api-key` credential. |
| `access_token` | — | JWT for org/admin endpoints (`Authorization: Bearer`). |
| `setup_token` | — | Auto-exchanged for an API key on first use. |
| `device_id` | auto | Device identity for setup-token exchange (persisted). |
| `timeout` | `30.0` | Read timeout (seconds). |
| `connect_timeout` | `5.0` | Connect timeout (seconds). |
| `max_retries` | `2` | Retries on `429` / `502` / `503` / `504` with backoff. |
| `on_error` | `"raise"` | Behaviour when the backend is unreachable. |

## Failure policy (`on_error`)

When the backend can't be reached, `check()` / `check_file()` behave according to
`on_error`:

- `"raise"` (default) — propagate `TransportError`.
- `"allow"` — return an allowed `CheckResult` (fail-open). Reason is
  `["sentraguard-unreachable"]`.
- `"block"` — return a blocked `CheckResult` (fail-closed).

```python
import sentraguard
sentraguard.configure(on_error="allow")            # global
sentraguard.check(text, on_error="block")          # per call
```

## Environment variables

| Variable | Maps to |
|---|---|
| `SENTRAGUARD_BASE_URL` | `base_url` |
| `SENTRAGUARD_API_KEY` | `api_key` |
| `SENTRAGUARD_SETUP_TOKEN` | `setup_token` |
| `SENTRAGUARD_ACCESS_TOKEN` | `access_token` |
| `SENTRAGUARD_DEVICE_ID` | `device_id` |
| `SENTRAGUARD_HOME` | overrides the `~/.sentraguard` directory |

## Retries & rate limits

`429` responses honour the `Retry-After` header. Persistent rate limiting surfaces as
`RateLimitError` with a `.retry_after` attribute.
