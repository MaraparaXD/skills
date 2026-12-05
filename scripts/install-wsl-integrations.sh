#!/bin/bash
set -euo pipefail
export PATH="$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin"
export UV_LINK_MODE=copy
cache=$(mktemp -d /dev/shm/engineering-hub-uv.XXXXXXXX)
trap 'rm -rf -- "$cache"' EXIT
export UV_CACHE_DIR="$cache"
root=$(cd -- "$(dirname -- "$0")/.." && pwd)
case ${1:-} in
  pal|serena) target="$root/.hub-local/$1-wsl" ;;
  postgres) target="$root/.hub-local/postgres-mcp-wsl" ;;
  *) echo "Select pal, serena or postgres." >&2; exit 2 ;;
esac
if [[ ! -x "$target/bin/python" ]]; then uv venv --python 3.13 "$target"; fi
uv pip sync --python "$target/bin/python" "$root/config/local/python/$1.txt"
if [[ "$1" == postgres ]]; then
  postgres_dir="$root/.hub-local/postgres-dist"
  mkdir -p -- "$postgres_dir"
  cd -- "$postgres_dir"
  if [[ ! -x usr/lib/postgresql/14/bin/initdb || ! -e usr/lib/x86_64-linux-gnu/libpq.so.5 ]]; then
    download_dir=$(mktemp -d "$postgres_dir/.debs.XXXXXXXX")
    (cd -- "$download_dir" && apt-get download postgresql-14 postgresql-client-14 libpq5)
    for package in "$download_dir"/*.deb; do dpkg-deb -x "$package" "$postgres_dir"; done
  fi
fi
