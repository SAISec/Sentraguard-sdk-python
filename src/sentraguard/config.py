"""Configuration resolution and credential persistence.

The whole point is *fewest changes after import*: an application should be able
to do ``import sentraguard; sentraguard.check(...)`` with no arguments. To make
that work we resolve configuration from, in order of precedence:

1. Explicit keyword arguments passed to a client.
2. Environment variables (``SENTRAGUARD_BASE_URL``, ``SENTRAGUARD_API_KEY``,
   ``SENTRAGUARD_SETUP_TOKEN``, ``SENTRAGUARD_ACCESS_TOKEN``).
3. A persisted credentials file at ``~/.sentraguard/credentials.toml`` (written
   once by the CLI ``sentraguard login`` or ``from_setup_token(persist=True)``).
4. The local-dev default base URL ``http://127.0.0.1:3001``.
"""

from __future__ import annotations

import os
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

try:  # Python 3.11+
    import tomllib as _toml_reader  # type: ignore
except ModuleNotFoundError:  # pragma: no cover - 3.9/3.10 fall back to no reader
    _toml_reader = None  # type: ignore

DEFAULT_BASE_URL = "http://127.0.0.1:3001"
ENV_BASE_URL = "SENTRAGUARD_BASE_URL"
ENV_API_KEY = "SENTRAGUARD_API_KEY"
ENV_SETUP_TOKEN = "SENTRAGUARD_SETUP_TOKEN"
ENV_ACCESS_TOKEN = "SENTRAGUARD_ACCESS_TOKEN"
ENV_DEVICE_ID = "SENTRAGUARD_DEVICE_ID"
ENV_HOME = "SENTRAGUARD_HOME"

OnError = str  # "raise" | "allow" | "block"


def _creds_dir() -> Path:
    override = os.environ.get(ENV_HOME)
    if override:
        return Path(override).expanduser()
    return Path.home() / ".sentraguard"


def _creds_path() -> Path:
    return _creds_dir() / "credentials.toml"


@dataclass
class ClientConfig:
    """Resolved, ready-to-use client configuration."""

    base_url: str = DEFAULT_BASE_URL
    api_key: Optional[str] = None
    access_token: Optional[str] = None
    setup_token: Optional[str] = None
    device_id: Optional[str] = None
    timeout: float = 30.0
    connect_timeout: float = 5.0
    max_retries: int = 2
    on_error: OnError = "raise"
    extra_headers: dict = field(default_factory=dict)

    def with_overrides(self, **kwargs) -> "ClientConfig":
        data = self.__dict__.copy()
        for key, value in kwargs.items():
            if value is not None and key in data:
                data[key] = value
        return ClientConfig(**data)


def _read_creds_file() -> dict:
    path = _creds_path()
    if not path.is_file() or _toml_reader is None:
        return {}
    try:
        with path.open("rb") as fh:
            return _toml_reader.load(fh)
    except Exception:
        return {}


def save_credentials(
    *,
    base_url: str,
    api_key: Optional[str] = None,
    access_token: Optional[str] = None,
    setup_token: Optional[str] = None,
    device_id: Optional[str] = None,
    organization_id: Optional[str] = None,
) -> Path:
    """Persist credentials to ``~/.sentraguard/credentials.toml`` (mode 0600).

    Written by the CLI and by ``from_setup_token(persist=True)`` so later
    processes need no arguments. We hand-write minimal TOML to avoid a writer
    dependency (the stdlib only ships a reader).
    """
    directory = _creds_dir()
    directory.mkdir(parents=True, exist_ok=True)
    path = _creds_path()

    def _line(key: str, value: Optional[str]) -> str:
        if value is None:
            return ""
        escaped = str(value).replace("\\", "\\\\").replace('"', '\\"')
        return f'{key} = "{escaped}"\n'

    body = "# SentraGuard SDK credentials. Generated file — do not edit by hand.\n"
    body += _line("base_url", base_url)
    body += _line("api_key", api_key)
    body += _line("access_token", access_token)
    body += _line("setup_token", setup_token)
    body += _line("device_id", device_id)
    body += _line("organization_id", organization_id)

    path.write_text(body, encoding="utf-8")
    try:
        path.chmod(0o600)
    except OSError:  # pragma: no cover - non-POSIX
        pass
    return path


def generate_device_id() -> str:
    """Stable, persisted device id. Reuses the cached one if present."""
    creds = _read_creds_file()
    existing = creds.get("device_id") or os.environ.get(ENV_DEVICE_ID)
    if existing:
        return str(existing)
    return f"sdk-{uuid.uuid4().hex[:16]}"


def resolve_config(
    *,
    base_url: Optional[str] = None,
    api_key: Optional[str] = None,
    access_token: Optional[str] = None,
    setup_token: Optional[str] = None,
    device_id: Optional[str] = None,
    timeout: Optional[float] = None,
    connect_timeout: Optional[float] = None,
    max_retries: Optional[int] = None,
    on_error: Optional[OnError] = None,
) -> ClientConfig:
    """Resolve a :class:`ClientConfig` using the documented precedence order."""
    creds = _read_creds_file()

    resolved_base_url = (
        base_url
        or os.environ.get(ENV_BASE_URL)
        or creds.get("base_url")
        or DEFAULT_BASE_URL
    )
    resolved_api_key = api_key or os.environ.get(ENV_API_KEY) or creds.get("api_key")
    resolved_access_token = (
        access_token or os.environ.get(ENV_ACCESS_TOKEN) or creds.get("access_token")
    )
    resolved_setup_token = (
        setup_token or os.environ.get(ENV_SETUP_TOKEN) or creds.get("setup_token")
    )
    resolved_device_id = (
        device_id or os.environ.get(ENV_DEVICE_ID) or creds.get("device_id")
    )

    return ClientConfig(
        base_url=resolved_base_url.rstrip("/"),
        api_key=resolved_api_key,
        access_token=resolved_access_token,
        setup_token=resolved_setup_token,
        device_id=resolved_device_id,
        timeout=timeout if timeout is not None else 30.0,
        connect_timeout=connect_timeout if connect_timeout is not None else 5.0,
        max_retries=max_retries if max_retries is not None else 2,
        on_error=on_error or "raise",
    )
