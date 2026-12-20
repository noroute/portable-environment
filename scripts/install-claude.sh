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

  # Hooks that earlier versions installed. herdr notifies now.
  def retired:
    .type == "command" and
    (.command == "~/.claude/notify.sh stop" or
     .command == "~/.claude/notify.sh permission");

  def without_retired:
    if type != "array" then error("Expected hook arrays") else . end
    | map(
        if (.hooks | type) != "array" then error("Expected a hook group")
        elif any(.hooks[]; retired) then
          .hooks |= map(select(retired | not)) | select(.hooks != [])
        else . end
      );

  ($shared | single_object) as $repo
  | if ($repo.statusLine.command | type) != "string"
    then error("Invalid shared settings") else . end
  | (if $input == "/dev/null" then {} else $current | single_object end)
  | .statusLine = $repo.statusLine
  | if has("hooks") and (.hooks | type) != "object"
    then error("Expected a hooks object") else . end
  | reduce ("Stop", "PermissionRequest") as $event (.;
      if (.hooks // {} | has($event)) then
        .hooks[$event] |= without_retired
        | if .hooks[$event] == [] then del(.hooks[$event]) else . end
      else . end)
  | if .hooks == {} then del(.hooks) else . end
' > "$tmp"

if [[ -f "$target" ]]; then
    if cmp -s "$target" "$tmp"; then exit 0; fi
    backup=$(mktemp "$dir/settings.json.backup.XXXXXXXX")
    cat "$target" > "$backup"
    echo "Saved previous settings to $backup"
fi
mv -f "$tmp" "$target"
