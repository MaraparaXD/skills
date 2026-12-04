#!/usr/bin/env bash
set -Eeuo pipefail
BASE=/opt/engineering-skills-hub
SERVICE_USER=engineering-hub
id "$SERVICE_USER" >/dev/null || { echo "Runtime account missing." >&2; exit 2; }
[[ -L "$BASE/current" ]] || { echo "current release link missing." >&2; exit 3; }
ROOT=$(readlink -f "$BASE/current")
[[ -d "$ROOT" && -f "$ROOT/hub-policy.json" ]] || { echo "Release/policy invalid." >&2; exit 4; }
if find "$ROOT" -perm /222 -print -quit | grep -q .; then echo "Release contains writable paths." >&2; exit 5; fi
runuser -u "$SERVICE_USER" -- "$ROOT/.venv/bin/python" -m json.tool "$ROOT/hub-policy.json" >/dev/null
runuser -u "$SERVICE_USER" -- "$ROOT/.venv/bin/python" "$ROOT/scripts/smoke_mcp.py"
echo "Release, policy, runtime permissions, and local stdio smoke test passed."
