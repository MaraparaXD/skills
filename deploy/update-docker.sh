#!/bin/bash
set -Eeuo pipefail
exec /bin/bash "$(dirname -- "$0")/deploy-docker.sh" "$@"
