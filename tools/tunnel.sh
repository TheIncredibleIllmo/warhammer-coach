#!/bin/sh
# Run the whole app and show it through a private dev tunnel: tools/tunnel.sh up | down | status
# The tunnel is private: opening it needs a login with the owner's GitHub account. Never add --allow-anonymous.
set -eu
cd "$(dirname "$0")/.."
name=warhammer-coach
port=5173
here=$(pwd)

up() {
  sh tools/stack.sh up
  if ! devtunnel show "$name" >/dev/null 2>&1; then
    devtunnel create "$name" -d "Warhammer coach, local app" >/dev/null
    devtunnel port create "$name" -p "$port" --protocol http >/dev/null
  fi
  pkill -f "devtunnel host $name" 2>/dev/null || true
  mkdir -p "$here/.gemma"
  nohup devtunnel host "$name" > "$here/.gemma/tunnel.log" 2>&1 &
  for _ in $(seq 1 30); do
    if devtunnel show "$name" 2>/dev/null | grep -q "Connect via browser"; then break; fi
    sleep 1
  done
  echo "Tunnel: $(devtunnel show "$name" 2>/dev/null | sed -n 's/.*\(https:[^ ]*\).*/\1/p' | head -1)"
  echo "Log: .gemma/tunnel.log"
}

down() {
  pkill -f "devtunnel host $name" 2>/dev/null || true
  sh tools/stack.sh down
  echo "Stopped the tunnel and the app"
}

status() {
  if pgrep -f "devtunnel host $name" >/dev/null; then echo "Tunnel: running"; else echo "Tunnel: not running"; fi
  if curl -sf -m 2 -o /dev/null "http://localhost:$port/api/formats"; then echo "App: answers on http://localhost:$port"; else echo "App: not answering"; fi
}

case "${1:-}" in
  up) up ;;
  down) down ;;
  status) status ;;
  *) echo "Usage: tools/tunnel.sh up | down | status" >&2; exit 2 ;;
esac
