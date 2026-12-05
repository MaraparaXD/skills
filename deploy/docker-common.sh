#!/bin/bash
# Sourced by the administrator's release scripts.
BASE=/opt/engineering-skills-hub
RUN_USER=engineering-hub
REPO=https://github.com/MaraparaXD/skills.git

as_hub() {
  local uid
  uid=$(id -u "$RUN_USER")
  runuser -u "$RUN_USER" -- /usr/bin/env -i PATH=/usr/bin:/bin HOME="/home/$RUN_USER" \
    XDG_RUNTIME_DIR="/run/user/$uid" /usr/bin/docker --host "unix:///run/user/$uid/docker.sock" "$@"
}

compose_release() {
  local release=$1
  shift
  local revision=${release##*/}
  [[ "$revision" =~ ^[0-9a-f]{40}$ && -f "$release/release.env" ]] || return 2
  as_hub compose --project-name "engineering-hub-$revision" --project-directory "$release" \
    --env-file "$release/release.env" --file "$release/compose.yaml" "$@"
}

current_release() {
  local release
  release=$(readlink -e -- "$BASE/$1") || return 1
  [[ "$release" =~ ^/opt/engineering-skills-hub/releases/[0-9a-f]{40}$ ]] || return 2
  printf '%s\n' "$release"
}

switch_link() {
  local next
  next=$(mktemp -d -- "$BASE/.link.XXXXXXXX")
  ln -s -- "$2" "$next/target"
  mv -Tf -- "$next/target" "$BASE/$1"
  rmdir -- "$next"
}

activate_release() {
  local release=$1 old=''
  if [[ -L "$BASE/current" ]]; then old=$(current_release current); fi
  if ! compose_release "$release" up --detach --no-build --wait --wait-timeout 90 ||
     ! compose_release "$release" exec -T hub /opt/hub-venv/bin/python scripts/verify_container.py ||
     ! timeout --kill-after=10s 90s bash -c \
       'source "$1"; compose_release "$2" exec -T hub /opt/hub-venv/bin/python scripts/smoke_mcp.py' \
       _ "${BASH_SOURCE[0]}" "$release"; then
    if [[ "$old" != "$release" ]]; then compose_release "$release" down || true; fi
    return 1
  fi
  if [[ "$old" != "$release" ]]; then
    if [[ -n "$old" ]]; then switch_link previous "$old"; fi
    switch_link current "$release"
    if [[ -n "$old" ]]; then
      compose_release "$old" down || echo "Previous service still running; inspect it." >&2
    fi
  fi
}
