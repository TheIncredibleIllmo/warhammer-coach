#!/bin/sh
# Start or stop the whole app: tools/stack.sh up | down | e2e
set -eu
cd "$(dirname "$0")/../API"
apphost=src/AppHost/AppHost.csproj
# HTTP only: without this, macOS asks for the keychain password.
export ASPIRE_CLI_GENERATE_HTTPS_CERTIFICATE=false

# Our own app holds this port itself. The others belong to helpers it started, which do not show whose they are.
running() {
  for pid in $(lsof -nP -t -iTCP:20080 -sTCP:LISTEN 2>/dev/null); do
    case "$(ps -p "$pid" -o command=)" in *"$PWD/src/AppHost/bin/"*) return 0 ;; esac
  done
  return 1
}

# Prints the first port that is taken and the program that holds it.
busy_port() {
  for port in 5173 15080 20080; do
    program=$(lsof -nP -iTCP:"$port" -sTCP:LISTEN -Fc 2>/dev/null | sed -n 's/^c//p' | head -1)
    if [ -n "$program" ]; then echo "$port $program"; return 0; fi
  done
  return 1
}

# Waits up to $1 seconds until every port is free.
check_ports() {
  attempts=$1
  while conflict=$(busy_port); do
    if [ "$attempts" -eq 0 ]; then
      case "$conflict" in
        *" ssh") advice="a pipeline is probably running, wait for it" ;;
        *) advice="stop that program or run tools/stack.sh down" ;;
      esac
      echo "Port ${conflict%% *} is held by ${conflict#* }; $advice." >&2
      return 1
    fi
    sleep 1
    attempts=$((attempts - 1))
  done
}

# The app reads the owner's texts from the private library. Without it, it plays with the practice army.
check_library() {
  if [ ! -f "$HOME/.config/warhammer-coach/library.json" ]; then
    echo "No library settings, so the app uses the practice army. See docs/library.md." >&2
  elif ! az account show >/dev/null 2>&1; then
    echo "Not signed in to Azure, so the app uses the practice army. Run: az login" >&2
  fi
}

up() {
  [ "${COACH_EPHEMERAL:-}" = true ] || check_library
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
  up) { running || check_ports 0; } && up && echo "Ready: http://localhost:5173 (dashboard: http://localhost:15080)" ;;
  down) down && echo "Stopped" ;;
  e2e)
    down
    check_ports 10
    trap down EXIT
    COACH_EPHEMERAL=true up
    (cd ../e2e && npm test)
    ;;
  *) echo "Usage: tools/stack.sh up | down | e2e" >&2; exit 2 ;;
esac
