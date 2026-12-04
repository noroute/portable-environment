#!/bin/bash

# Required parameters:
# @raycast.schemaVersion 1
# @raycast.title Connect AirPods
# @raycast.mode compact

# Optional parameters:
# @raycast.icon 🎧
# @raycast.packageName Bluetooth
# @raycast.description Connect the paired AirPods via Bluetooth (needs blueutil).

# Picks the first paired device whose name contains "AirPods". Set
# AIRPODS_ADDRESS (e.g. 6c-b1-33-97-b7-ec) to pin a specific pair instead.

set -euo pipefail
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"

if ! command -v blueutil >/dev/null; then
  echo "blueutil not found: brew install blueutil"
  exit 1
fi

address="${AIRPODS_ADDRESS:-}"
if [[ -z "$address" ]]; then
  address=$(blueutil --paired | grep -i 'name: ".*airpods' | head -1 \
    | sed -E 's/^address: ([0-9a-f-]+),.*/\1/' || true)
fi
if [[ -z "$address" ]]; then
  echo "No paired AirPods found"
  exit 1
fi

name=$(blueutil --paired | grep "^address: $address," \
  | sed -E 's/.*name: "([^"]*)".*/\1/')
name="${name:-AirPods}"

if [[ "$(blueutil --power)" != 1 ]]; then
  blueutil --power 1
  sleep 1
fi

if [[ "$(blueutil --is-connected "$address")" == 1 ]]; then
  echo "$name already connected"
  exit 0
fi

# blueutil can hang on AirPods (seen with --disconnect), so cap each call.
with_timeout() {
  local secs=$1; shift
  "$@" & local pid=$!
  ( sleep "$secs"; kill "$pid" 2>/dev/null ) & local watchdog=$!
  wait "$pid" 2>/dev/null; local rc=$?
  kill "$watchdog" 2>/dev/null || true
  return "$rc"
}

# The first attempt sometimes fails while the AirPods are attached to
# another device, so retry a few times.
for _ in 1 2 3; do
  with_timeout 10 blueutil --connect "$address" 2>/dev/null || true
  if blueutil --wait-connect "$address" 5 2>/dev/null; then
    echo "$name connected"
    exit 0
  fi
done

echo "Could not connect $name"
exit 1
