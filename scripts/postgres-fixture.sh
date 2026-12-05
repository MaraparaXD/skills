#!/bin/bash
# Disposable PostgreSQL fixture. A caller connects through the MCP stdio pipes.
set -euo pipefail
umask 077
exec 3<&0
exec </dev/null
root=$(cd -- "$(dirname -- "$0")/.." && pwd)
base="$root/.hub-local"
export LD_LIBRARY_PATH="$base/postgres-dist/usr/lib/x86_64-linux-gnu"
pg="$base/postgres-dist/usr/lib/postgresql/14/bin"
share="$base/postgres-dist/usr/share/postgresql/14"
mcp="$base/postgres-mcp-wsl/bin/postgres-mcp"
[[ -x "$pg/initdb" && -x "$mcp" ]] || { echo "Install the fixture binary and PostgreSQL MCP first." >&2; exit 2; }
state=$(mktemp -d /tmp/engineering-hub-postgres.XXXXXXXX)
cleanup() {
  if [[ -f "$state/data/postmaster.pid" ]]; then
    "$pg/pg_ctl" -D "$state/data" -m fast -w stop >&2
  fi
  rm -rf -- "$state"
}
trap cleanup EXIT
port=$(/usr/bin/python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
"$pg/initdb" -D "$state/data" -L "$share" --no-locale --encoding=UTF8 \
  --auth-local=trust --auth-host=reject --username=hub_fixture_admin >&2
printf 'host hub_fixture hub_reader 127.0.0.1/32 trust\n' > "$state/data/bridge-hba.conf"
cat "$state/data/pg_hba.conf" >> "$state/data/bridge-hba.conf"
mv -- "$state/data/bridge-hba.conf" "$state/data/pg_hba.conf"
"$pg/pg_ctl" -D "$state/data" -l "$state/postgres.log" \
  -o "-h 127.0.0.1 -k $state -p $port" -w start >&2
"$pg/psql" -X -v ON_ERROR_STOP=1 -h "$state" -p "$port" -U hub_fixture_admin -d postgres >&2 <<'SQL'
CREATE ROLE hub_reader LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE;
CREATE DATABASE hub_fixture;
GRANT CONNECT ON DATABASE hub_fixture TO hub_reader;
ALTER ROLE hub_reader SET default_transaction_read_only = on;
\connect hub_fixture
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
CREATE TABLE public.fixture_items (id integer PRIMARY KEY);
INSERT INTO public.fixture_items VALUES (1);
GRANT USAGE ON SCHEMA public TO hub_reader;
GRANT SELECT ON public.fixture_items TO hub_reader;
SQL
PGCONNECT_TIMEOUT=5 "$pg/psql" -X -v ON_ERROR_STOP=1 -h 127.0.0.1 -p "$port" \
  -U hub_reader -d hub_fixture -Atc 'SELECT count(*) FROM public.fixture_items' >&2
DATABASE_URI="postgresql://hub_reader@127.0.0.1:$port/hub_fixture?connect_timeout=5" \
  "$mcp" --access-mode=restricted <&3
