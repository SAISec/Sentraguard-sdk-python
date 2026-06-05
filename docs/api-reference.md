# API reference

Every method maps to a backend endpoint. Async variants are identical on
`AsyncSentraGuard` (await them).

## Convenience (facade + module-level)

| Call | Endpoint | Returns |
|---|---|---|
| `check(text, ...)` | `POST /validate` | `CheckResult` |
| `check_file(path)` | `POST /validate/{pdf,image}` | `CheckResult` |
| `check_many([...])` | `POST /validate/batch` | `list[CheckResult]` |
| `classify(text, topics=...)` | `POST /ban-topic/classify` | `BanTopicResult` |
| `guard(text)` | `POST /validate` | `CheckResult` (raises `Blocked`) |
| `guard_messages(messages)` | `POST /validate` (+ `/ban-topic`) | `CheckResult` |

## `sg.validate`

| Method | Endpoint |
|---|---|
| `text(input_value, ...)` | `POST /validate` |
| `file(path)` / `image(...)` / `pdf(...)` | `POST /validate/{image,pdf}` |
| `batch(inputs)` | `POST /validate/batch` |
| `stats()` | `GET /validate/stats` |

## `sg.ban_topic`

`classify(text, custom_topics=)`, `classify_batch(texts)`, `metrics()`, `health()`
→ `/ban-topic/*`.

## `sg.allowlist`

| Method | Endpoint |
|---|---|
| `version()` | `GET /ai-allowlist/version` |
| `list()` | `GET /ai-allowlist` |
| `add(host_pattern, ...)` | `POST /ai-allowlist/entries` |
| `update(entry_id, ...)` | `PATCH /ai-allowlist/entries/{id}` |
| `delete(entry_id)` | `DELETE /ai-allowlist/entries/{id}` |
| `get_settings()` | `GET /ai-allowlist/settings` |
| `update_settings(ml_risk_profile=, ml_block_ui_mode=, org_unknown_site_policy=)` | `PATCH /ai-allowlist/settings` |

## `sg.registry`

`version()`, `list()`, `add()`, `update(entry_id)`, `delete(entry_id)`
→ `/ai-registry/*`.

## `sg.analytics`

`event(event_type, session_id, data=)`, `dashboard()`, `session(id)`, `export()`
→ `/analytics/*`.

## `sg.setup`

`validate_token()`, `exchange_token()`, `dashboard_login()`, `register_device()`,
`health()` → `/setup/*`.

## `sg.health`

`check()`, `detailed()`, `ready()`, `live()`, `telemetry()` → `/health`, `/ready`,
`/live`, `/health/telemetry`.

## Admin surfaces

| Accessor | Endpoints |
|---|---|
| `sg.keys` | `/keys/*` |
| `sg.auth` | `/auth/*` |
| `sg.organizations` | `/organizations*` |
| `sg.configuration` | `/configuration*` |
| `sg.rbac` | `/rbac/roles*` |
| `sg.security` | `/security/*` |
| `sg.backup` | `/backup/*` |
| `sg.rate_limits` | `/admin/rate-limits/*` |
| `sg.api_mode` | `/api-mode/openai/chat/completions` |

## `CheckResult`

`action`, `valid`, `risk`, `score`, `reasons`, `reason` (first), `jailbreak`,
`pii_detected`, `malicious`, `matches`, `metadata`, `raw`. Properties: `blocked`,
`warned`, `allowed`. `bool(result)` is `True` when allowed.
