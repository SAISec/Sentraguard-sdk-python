# Authentication

The SDK reuses the backend's existing auth mechanisms. There are three ways to get a
usable credential, in increasing order of privilege scope.

## Device key (validate + analytics) — `from_setup_token`

Exchanges a setup token for a device-scoped API key. This is what most apps need
(prompt/file checks + analytics).

```python
from sentraguard import SentraGuard

sg = SentraGuard.from_setup_token("setup_xxx", persist=True)   # caches creds + device id
```

`persist=True` writes the API key and a generated device id to
`~/.sentraguard/credentials.toml`, so later processes just do `SentraGuard()`.

The CLI does the same:

```bash
sentraguard login setup_xxx
```

## Dashboard key (registry + allowlist) — `from_dashboard_login`

Exchanges a setup token for a key with registry/allowlist read+write. **No device is
consumed.** Use this for managing the allowlist and ML settings.

```python
sg = SentraGuard.from_dashboard_login("setup_xxx")
sg.allowlist.list()
sg.allowlist.update_settings(ml_risk_profile="strong")
```

```bash
sentraguard login --dashboard setup_xxx
```

## Existing API key

If you already have a key, pass it directly or via env.

```python
sg = SentraGuard(base_url="https://sg.example.com", api_key="...")
```

```bash
export SENTRAGUARD_BASE_URL=https://sg.example.com
export SENTRAGUARD_API_KEY=...
```

## User JWT (org/admin endpoints)

For organization, configuration, and admin rate-limit endpoints:

```python
sg = SentraGuard()
sg.login("user@example.com", "password")   # stores the JWT for subsequent calls
sg.organizations.list()
```

## Resolution order

When you don't pass values explicitly, configuration resolves as:

1. Explicit keyword arguments
2. Environment (`SENTRAGUARD_BASE_URL`, `SENTRAGUARD_API_KEY`,
   `SENTRAGUARD_SETUP_TOKEN`, `SENTRAGUARD_ACCESS_TOKEN`)
3. `~/.sentraguard/credentials.toml`
4. Default `http://127.0.0.1:3001`

If only a setup token is present, the client auto-exchanges it for an API key on
first use and caches it.
