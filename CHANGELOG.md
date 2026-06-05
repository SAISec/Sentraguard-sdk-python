# Changelog

All notable changes to `sentraguard-sdk` are documented here. The format is based
on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and this project adheres
to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-06-04

### Added
- Zero-config module API: `sentraguard.check()`, `check_file()`, `check_many()`,
  `classify()`, `guard()`, `health()`, `configure()`.
- `SentraGuard` (sync) and `AsyncSentraGuard` (async) clients with auto-resolved
  configuration (explicit args → env → `~/.sentraguard/credentials.toml` → localhost).
- Setup-token auto-exchange with device-id caching; `from_setup_token`,
  `from_dashboard_login`, `from_env`, and `login` constructors.
- Full typed resource coverage of the backend: health, keys, setup, auth,
  organizations, configuration, validate, analytics, registry, allowlist (incl.
  settings), ban_topic, rbac, security, backup, rate_limits, api_mode.
- Drop-in provider guardrails: `sentraguard.integrations.{openai,anthropic,gemini}`
  mirroring the official SDK surfaces, plus `guard_messages()` and `@guarded`.
- `sentraguard` CLI: `login`, `check`, `health`, `allowlist`, `whoami`.
- Friendly `CheckResult` with `.allowed/.blocked/.warned` and truthiness.
- Configurable failure policy (`on_error="raise"|"allow"|"block"`), timeouts, and
  retry/backoff on 429 / 5xx.
