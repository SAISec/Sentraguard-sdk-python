"""Manage the AI allowlist + ML settings with a dashboard-login client.

    sentraguard login --dashboard setup_xxx     # or pass setup_token below
    python examples/05_manage_allowlist.py
"""

import os

from sentraguard import SentraGuard

token = os.environ.get("SENTRAGUARD_SETUP_TOKEN")
base_url = os.environ.get("SENTRAGUARD_BASE_URL", "http://127.0.0.1:3001")

sg = (
    SentraGuard.from_dashboard_login(token, base_url=base_url)
    if token
    else SentraGuard(base_url=base_url)
)

print("Current allowlist:")
for entry in sg.allowlist.list():
    state = "on " if entry.enabled else "off"
    print(f"  [{state}] {entry.host_pattern}  ({entry.platform_id or '-'})")

settings = sg.allowlist.get_settings()
print(f"\nML settings: profile={settings.ml_risk_profile}  "
      f"ui={settings.ml_block_ui_mode}  policy={settings.org_unknown_site_policy}")

# Example mutation (commented out so the example is read-only by default):
# sg.allowlist.add("slack.com", description="false-positive fix")
# sg.allowlist.update_settings(ml_risk_profile="strong")

sg.close()
