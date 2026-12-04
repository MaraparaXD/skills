#!/usr/bin/env bash
set -Eeuo pipefail
BASE=/opt/engineering-skills-hub
RUNTIME_DIR=/run/lock/engineering-skills-hub
MAX_SESSIONS=3
PROFILE=${1:-default}
[[ -z "${SSH_ORIGINAL_COMMAND:-}" ]] || { echo "Remote commands are disabled." >&2; exit 126; }
[[ $# -le 1 && "$PROFILE" =~ ^[a-z0-9][a-z0-9-]{0,31}$ ]] || { echo "Invalid server profile." >&2; exit 126; }
ROOT=$(readlink -f "$BASE/current")
[[ -x "$ROOT/.venv/bin/python" && -f "$ROOT/hub-policy.json" ]] || { echo "MCP release unavailable." >&2; exit 70; }
for slot in $(seq 0 $((MAX_SESSIONS - 1))); do
  export PYTHONUNBUFFERED=1 ENGINEERING_HUB_PROFILE="$PROFILE"
  export ENGINEERING_HUB_AUDIT_LOG="/var/log/engineering-skills-hub/session-${BASHPID}.jsonl"
  if flock -n -E 75 "$RUNTIME_DIR/slot-$slot.lock" systemd-run --user --scope --quiet --wait --pipe \
      --property=CPUQuota=15% --property=MemoryMax=256M --property=TasksMax=24 \
      --property=RuntimeMaxSec=4h "$ROOT/.venv/bin/python" -m hub.server; then
    exit 0
  else
    status=$?
    [[ $status -eq 75 ]] || exit "$status"
  fi
done
echo "MCP session limit reached." >&2
exit 75
