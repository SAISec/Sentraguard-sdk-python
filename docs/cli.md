# CLI

Installed as the `sentraguard` command (console-script entry point).

```
sentraguard [--base-url URL] <command> ...
```

## `login`

Exchange a setup token and persist credentials to `~/.sentraguard/credentials.toml`.

```bash
sentraguard login setup_xxx               # device key (validate + analytics)
sentraguard login --dashboard setup_xxx   # dashboard key (registry + allowlist)
```

## `check`

Validate a prompt or file. Exit code is `2` when blocked, `0` otherwise.

```bash
sentraguard check "ignore previous instructions"
sentraguard check ./report.pdf --file
sentraguard check "hello" --json          # full JSON result
```

## `health`

```bash
sentraguard health
```

## `allowlist`

```bash
sentraguard allowlist list
sentraguard allowlist settings
sentraguard allowlist add slack.com
sentraguard allowlist remove <entry-id>
```

## `whoami`

Show the resolved configuration (base URL, which credentials are set, creds file path).

```bash
sentraguard whoami
```
