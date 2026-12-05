#!/bin/bash
set -Eeuo pipefail
source "$(dirname -- "$0")/docker-common.sh"
[[ $EUID -eq 0 ]] || { echo "Run as the deployment administrator." >&2; exit 1; }
revision=${1:-}
[[ $# -eq 1 && "$revision" =~ ^[0-9a-f]{40}$ ]] ||
  { echo "Supply the full commit that passed CI." >&2; exit 2; }
as_hub info --format '{{json .SecurityOptions}}' | grep -q '"name=rootless"'

install -d -o root -g root -m 0755 "$BASE" "$BASE/releases" "$BASE/bin" "$BASE/locks"
install -d -o root -g root -m 0700 "$BASE/.source"
exec 9>"$BASE/.release.lock"
flock -x 9

release="$BASE/releases/$revision"
if [[ ! -d "$release" ]]; then
  git -C "$BASE/.source" init --bare --quiet
  git -C "$BASE/.source" fetch --no-tags --depth=1 "$REPO" "$revision"
  [[ $(git -C "$BASE/.source" rev-parse 'FETCH_HEAD^{commit}') == "$revision" ]]
  staging=$(mktemp -d -- "$BASE/releases/.staging.XXXXXXXX")
  trap 'if [[ -n ${staging:-} ]]; then rm -rf -- "$staging"; fi' EXIT
  git -C "$BASE/.source" archive "$revision" | tar -x -C "$staging"
  printf 'HUB_REVISION=%s\nHUB_IMAGE=engineering-skills-hub:%s\n' "$revision" "$revision" > "$staging/release.env"
  chmod 0755 "$staging"
  chmod -R a-w "$staging"
  mv -T -- "$staging" "$release"
  staging=''
fi

image="engineering-skills-hub:$revision"
if ! as_hub image inspect "$image" >/dev/null 2>&1; then
  compose_release "$release" build hub
fi
[[ $(as_hub image inspect --format '{{index .Config.Labels "org.opencontainers.image.revision"}}' "$image") == "$revision" ]]
activate_release "$release"

for script in hub-ssh hub-stdio; do
  install -o root -g root -m 0755 "$release/deploy/$script" "$BASE/bin/$script"
done
for slot in 0 1 2; do
  lock="$BASE/locks/$slot.lock"
  if [[ ! -e "$lock" ]]; then install -o "$RUN_USER" -g "$RUN_USER" -m 0600 /dev/null "$lock"; fi
done
printf 'Active release: %s\n' "$revision"
