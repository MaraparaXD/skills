#!/usr/bin/env bash
set -Eeuo pipefail
BASE=/opt/engineering-skills-hub
[[ -L "$BASE/current" ]] || { echo "No current release to update; use install-release.sh." >&2; exit 2; }
exec "$(dirname "$0")/install-release.sh" "${1:-}"
