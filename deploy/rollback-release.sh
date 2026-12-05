#!/usr/bin/env bash
set -Eeuo pipefail
BASE=/opt/engineering-skills-hub
[[ $EUID -eq 0 ]] || { echo "Run as deployment administrator." >&2; exit 1; }
[[ -L "$BASE/current" && -L "$BASE/previous" ]] || { echo "Current/previous release link unavailable." >&2; exit 2; }
CURRENT=$(readlink "$BASE/current"); PREVIOUS=$(readlink "$BASE/previous")
[[ -d "$BASE/$PREVIOUS" ]] || { echo "Previous release target does not exist." >&2; exit 3; }
TMP="$BASE/.rollback-$$"; ln -s "$PREVIOUS" "$TMP"; mv -Tf -- "$TMP" "$BASE/current"
ln -s "$CURRENT" "$TMP"; mv -Tf -- "$TMP" "$BASE/previous"
echo "Rolled current back to $PREVIOUS."
