#!/bin/bash
set -euo pipefail
umask 077

shared="$(cd "$(dirname "$0")/.." && pwd)/claude/settings.json"
dir="$HOME/.claude"
target="$dir/settings.json"
if [[ -L "$target" || ( -e "$target" && ! -f "$target" ) ]]; then
    echo "Expected a regular file at $target. Resolve any symlink first." >&2
    exit 1
fi

mkdir -p "$dir"
tmp=$(mktemp "$dir/.settings.XXXXXXXX")
trap 'rm -f "$tmp"' EXIT
input=/dev/null
[[ ! -f "$target" ]] || input=$target

jq -e -n --slurpfile shared "$shared" --slurpfile current "$input" \
    --arg input "$input" '
  def single_object:
    if length == 1 and (.[0] | type) == "object" then .[0]
    else error("Expected one JSON object per settings file") end;

  # Keep retired command names here when a managed hook changes.
  def managed:
    .type == "command" and
    (.command == "~/.claude/notify.sh stop" or
     .command == "~/.claude/notify.sh permission");

  def merge_event($incoming):
    if type != "array" or ($incoming | type) != "array"
    then error("Expected hook arrays") else . end
    | map(
        if (.hooks | type) != "array" then error("Expected a hook group")
        elif any(.hooks[]; managed) then
          .hooks |= map(select(managed | not)) | select(.hooks != [])
        else . end
      ) + $incoming;

  ($shared | single_object) as $repo
  | if ($repo.statusLine.command | type) != "string" or
       ($repo.hooks | type) != "object"
    then error("Invalid shared settings") else . end
  | (if $input == "/dev/null" then {} else $current | single_object end)
  | .statusLine = $repo.statusLine
  | if has("hooks") and (.hooks | type) != "object"
    then error("Expected a hooks object") else . end
  | ["Stop", "PermissionRequest"] as $events
  | if ($repo.hooks | keys) - $events != [] then
      error("Unexpected shared hook event")
    else . end
  | reduce $events[] as $event (.;
      (({Stop: [], PermissionRequest: []} + $repo.hooks)[$event]) as $incoming
      | if ($incoming | type) != "array" or
           any($incoming[]; (.hooks | type) != "array" or
               any(.hooks[]; managed | not))
        then error("Update managed commands before adding new shared hooks") else . end
      | if (.hooks | has($event)) then
          .hooks[$event] |= merge_event($incoming)
      elif $incoming != [] then .hooks[$event] = $incoming
      else . end
      | if .hooks[$event] == [] then del(.hooks[$event]) else . end)
' > "$tmp"

if [[ -f "$target" ]]; then
    if cmp -s "$target" "$tmp"; then exit 0; fi
    backup=$(mktemp "$dir/settings.json.backup.XXXXXXXX")
    cat "$target" > "$backup"
    echo "Saved previous settings to $backup"
fi
mv -f "$tmp" "$target"
