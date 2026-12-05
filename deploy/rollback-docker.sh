#!/bin/bash
set -Eeuo pipefail
source "$(dirname -- "$0")/docker-common.sh"
[[ $EUID -eq 0 && $# -eq 0 ]] || exit 1
exec 9>"$BASE/.release.lock"
flock -x 9
previous=$(current_release previous)
[[ "$previous" != "$(current_release current)" ]] || { echo "Previous release is already active." >&2; exit 1; }
activate_release "$previous"
printf 'Active release: %s\n' "${previous##*/}"
