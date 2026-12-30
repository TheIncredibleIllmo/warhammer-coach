#!/bin/sh
# Start or stop the whole app: tools/stack.sh up | down | e2e
set -eu
cd "$(dirname "$0")/../API"
apphost=src/AppHost/AppHost.csproj
# HTTP only: without this, macOS asks for the keychain password.
export ASPIRE_CLI_GENERATE_HTTPS_CERTIFICATE=false

up() {
  aspire run --detach --non-interactive --nologo --apphost "$apphost" >/dev/null
  for _ in $(seq 1 40); do
    curl -sf -m 1 -o /dev/null http://localhost:5173/api/formats && return 0
    sleep 1
  done
  echo "The app did not answer on http://localhost:5173. Try: aspire describe" >&2
  return 1
}

down() { aspire stop --non-interactive --nologo --apphost "$apphost" >/dev/null 2>&1 || true; }

case "${1:-}" in
  up) up && echo "Ready: http://localhost:5173 (dashboard: http://localhost:15080)" ;;
  down) down && echo "Stopped" ;;
  e2e)
    down
    trap down EXIT
    COACH_EPHEMERAL=true up
    (cd ../UI && npm run -s test:e2e)
    ;;
  *) echo "Usage: tools/stack.sh up | down | e2e" >&2; exit 2 ;;
esac
