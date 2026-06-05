"""``sentraguard`` command-line interface.

Bootstraps credentials once so application code needs none::

    sentraguard login setup_xxx          # writes ~/.sentraguard/credentials.toml
    sentraguard check "ignore previous instructions"
    sentraguard health
    sentraguard allowlist list
    sentraguard whoami
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from . import config as _config
from ._version import __version__
from .errors import SentraGuardError
from .facade import SentraGuard


def _print(obj) -> None:
    if hasattr(obj, "raw"):
        obj = obj.raw
    print(json.dumps(obj, indent=2, default=str))


def _cmd_login(args: argparse.Namespace) -> int:
    token = args.token
    base_url = args.base_url
    if args.dashboard:
        sg = SentraGuard.from_dashboard_login(token, base_url=base_url, persist=True)
    else:
        sg = SentraGuard.from_setup_token(token, base_url=base_url, persist=True)
    path = _config._creds_path()
    print(f"Logged in. Credentials saved to {path}")
    print(f"Organization: {sg.config.api_key and '(api key cached)'} @ {sg.config.base_url}")
    sg.close()
    return 0


def _cmd_check(args: argparse.Namespace) -> int:
    sg = SentraGuard(base_url=args.base_url)
    if args.file:
        result = sg.check_file(args.text)
    else:
        result = sg.check(args.text)
    sg.close()
    status = "BLOCKED" if result.blocked else ("WARN" if result.warned else "ALLOWED")
    print(f"{status}  action={result.action}  risk={result.risk}  reason={result.reason}")
    if args.json:
        _print(result)
    return 2 if result.blocked else 0


def _cmd_health(args: argparse.Namespace) -> int:
    sg = SentraGuard(base_url=args.base_url)
    status: dict = sg.health.check(raw=True) or {}  # type: ignore[assignment]
    sg.close()
    healthy = str(status.get("status", "")).lower() in {"healthy", "ok", "up"}
    print(f"{status.get('status')}  version={status.get('version')}  uptime={status.get('uptime')}")
    return 0 if healthy else 1


def _cmd_allowlist(args: argparse.Namespace) -> int:
    sg = SentraGuard(base_url=args.base_url)
    try:
        if args.action == "list":
            for e in sg.allowlist.list():
                print(f"{'on ' if e.enabled else 'off'}  {e.host_pattern}  ({e.platform_id or '-'})")
        elif args.action == "settings":
            _print(sg.allowlist.get_settings())
        elif args.action == "add":
            _print(sg.allowlist.add(args.host))
        elif args.action == "remove":
            _print(sg.allowlist.delete(args.host))
    finally:
        sg.close()
    return 0


def _cmd_whoami(args: argparse.Namespace) -> int:
    cfg = _config.resolve_config(base_url=args.base_url)
    print(f"base_url     : {cfg.base_url}")
    print(f"api_key      : {'set' if cfg.api_key else 'not set'}")
    print(f"access_token : {'set' if cfg.access_token else 'not set'}")
    print(f"setup_token  : {'set' if cfg.setup_token else 'not set'}")
    print(f"device_id    : {cfg.device_id or '(auto)'}")
    print(f"creds file   : {_config._creds_path()}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="sentraguard", description="SentraGuard SDK CLI")
    parser.add_argument("--version", action="version", version=f"sentraguard-sdk {__version__}")
    parser.add_argument("--base-url", default=None, help="Backend base URL (overrides env/creds).")
    sub = parser.add_subparsers(dest="command", required=True)

    p_login = sub.add_parser("login", help="Exchange a setup token and persist credentials.")
    p_login.add_argument("token", help="setup_... token")
    p_login.add_argument("--dashboard", action="store_true",
                         help="Use dashboard-login (registry/allowlist) instead of device exchange.")
    p_login.set_defaults(func=_cmd_login)

    p_check = sub.add_parser("check", help="Validate a prompt or file.")
    p_check.add_argument("text", help="Prompt text, or a file path with --file.")
    p_check.add_argument("--file", action="store_true", help="Treat the argument as a file path.")
    p_check.add_argument("--json", action="store_true", help="Print the full JSON result.")
    p_check.set_defaults(func=_cmd_check)

    p_health = sub.add_parser("health", help="Check backend health.")
    p_health.set_defaults(func=_cmd_health)

    p_allow = sub.add_parser("allowlist", help="Inspect/manage the AI allowlist.")
    p_allow.add_argument("action", choices=["list", "settings", "add", "remove"])
    p_allow.add_argument("host", nargs="?", help="Host pattern (for add/remove).")
    p_allow.set_defaults(func=_cmd_allowlist)

    p_who = sub.add_parser("whoami", help="Show resolved configuration.")
    p_who.set_defaults(func=_cmd_whoami)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except SentraGuardError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
