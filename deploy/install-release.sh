#!/usr/bin/env bash
set -Eeuo pipefail
BASE=/opt/engineering-skills-hub
REPO=https://github.com/MaraparaXD/skills.git
SERVICE_USER=engineering-hub
COMMIT=${1:-}
[[ $EUID -eq 0 ]] || { echo "Run as deployment administrator." >&2; exit 1; }
[[ $COMMIT =~ ^[0-9a-fA-F]{40,64}$ ]] || { echo "Supply a full immutable Git commit ID." >&2; exit 2; }
id "$SERVICE_USER" >/dev/null || { echo "Dedicated runtime account is not provisioned." >&2; exit 3; }
command -v git >/dev/null && command -v uv >/dev/null || { echo "git and uv must be provisioned separately." >&2; exit 4; }
install -d -o root -g root -m 0755 "$BASE/releases" "$BASE/.source"
install -d -o "$SERVICE_USER" -g "$SERVICE_USER" -m 0700 /var/log/engineering-skills-hub
if [[ ! -d "$BASE/.source/.git" ]]; then git clone --filter=blob:none --no-checkout "$REPO" "$BASE/.source"; fi
git -C "$BASE/.source" fetch --no-tags origin "$COMMIT"
ACTUAL=$(git -C "$BASE/.source" rev-parse 'FETCH_HEAD^{commit}')
[[ "${ACTUAL,,}" == "${COMMIT,,}" ]] || { echo "Fetched commit does not match requested ID." >&2; exit 5; }
RELEASE="$BASE/releases/$ACTUAL"
[[ ! -e "$RELEASE" ]] || { echo "Release already exists; releases are immutable." >&2; exit 6; }
STAGING="$BASE/releases/.staging-$ACTUAL-$$"
trap 'rm -rf -- "$STAGING"' EXIT
install -d -o root -g root -m 0755 "$STAGING"
git -C "$BASE/.source" archive "$ACTUAL" | tar -x -C "$STAGING"
printf '{"version":"0.1.0","revision":"%s"}\n' "$ACTUAL" > "$STAGING/build-info.json"
UV_PROJECT_ENVIRONMENT="$STAGING/.venv" uv sync --locked --project "$STAGING" --python 3.14
runuser -u "$SERVICE_USER" -- "$STAGING/.venv/bin/python" "$STAGING/scripts/smoke_mcp.py"
chown -R root:root "$STAGING"
chmod -R a-w "$STAGING"
mv -- "$STAGING" "$RELEASE"
trap - EXIT
NEXT="$BASE/.current-$ACTUAL-$$"
ln -s "releases/$ACTUAL" "$NEXT"
if [[ -L "$BASE/current" ]]; then
  OLD=$(readlink "$BASE/current")
  PREV="$BASE/.previous-$ACTUAL-$$"
  ln -s "$OLD" "$PREV"
  mv -Tf -- "$PREV" "$BASE/previous"
fi
mv -Tf -- "$NEXT" "$BASE/current"
echo "Installed immutable release $ACTUAL and switched current."
