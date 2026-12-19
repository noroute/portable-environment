#!/bin/bash
# @raycast.schemaVersion 1
# @raycast.title Kill Port
# @raycast.mode compact
# @raycast.packageName agentic-mac
# @raycast.icon 🔌
# @raycast.description End the program that listens on a port
# @raycast.argument1 { "type": "text", "placeholder": "port, for example 3000" }
set -uo pipefail
port=$1
case "$port" in "" | *[!0-9]*) echo "Not a port: $port" && exit 1 ;; esac

pids=$(/usr/sbin/lsof -ti "tcp:$port" -sTCP:LISTEN)
if [ -z "$pids" ]; then
  echo "Nothing listens on $port"
  exit 0
fi
for pid in $pids; do
  name=$(ps -o comm= -p "$pid")
  if kill "$pid"; then echo "Ended ${name##*/} on $port"; fi
done
