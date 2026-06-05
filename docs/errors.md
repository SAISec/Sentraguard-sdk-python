# Errors

All exceptions subclass `sentraguard.SentraGuardError`.

| Exception | When |
|---|---|
| `ConfigurationError` | No usable configuration (e.g. exchange returned no key). |
| `TransportError` | The request never got an HTTP response (network/timeout). |
| `APIError` | Base for HTTP error responses. |
| `BadRequestError` | HTTP 400. |
| `AuthError` | HTTP 401 — missing/invalid credentials. |
| `PermissionError_` | HTTP 403 — authenticated but not permitted. |
| `NotFoundError` | HTTP 404. |
| `PayloadTooLargeError` | HTTP 413. |
| `UnsupportedMediaError` | HTTP 415. |
| `RateLimitError` | HTTP 429 — has `.retry_after`. |
| `ServerError` / `ServiceUnavailableError` | HTTP 5xx / 503. |
| `Blocked` | A guarded call was blocked by policy — has `.result` (`CheckResult`). |

Each `APIError` carries `.status_code`, `.error_type`, `.message`, and `.response`
(the raw backend `{error, message}` body).

```python
import sentraguard
from sentraguard import RateLimitError, Blocked

try:
    sentraguard.guard(text)
except Blocked as e:
    print("blocked:", e.result.reasons)
except RateLimitError as e:
    print("retry after", e.retry_after, "seconds")
```
