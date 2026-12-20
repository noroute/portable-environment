#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
sandbox=$(mktemp -d)
trap 'rm -rf "$sandbox"' EXIT
export HOME="$sandbox/home"
target="$HOME/.claude/settings.json"
mkdir -p "$sandbox"/{scripts,claude}
cp scripts/install-claude.sh "$sandbox/scripts/"
cp claude/settings.json "$sandbox/claude/"
install_settings() { bash "$sandbox/scripts/install-claude.sh"; }
expect_failure() {
    if install_settings 2>/dev/null; then echo "Unexpected success" >&2; exit 1; fi
}

install_settings
diff <(jq -S . claude/settings.json) <(jq -S . "$target")
install_settings
[[ ! -e "$(find "$HOME" -name 'settings.json.backup.*' -print -quit)" ]]

cat > "$target" <<'JSON'
{
  "model":"sonnet",
  "statusLine":{"command":"old","padding":1},
  "hooks":{
    "Other":[{"hooks":[{"command":"other"}]}],
    "Stop":[{"matcher":"local","hooks":[
      {"type":"command","command":"~/.claude/notify.sh stop"},
      {"type":"command","command":"~/.claude/notify.sh stop extra"}
    ]}]
  }
}
JSON
cp "$target" "$sandbox/original"
install_settings
cmp "$sandbox/original" "$HOME"/.claude/settings.json.backup.*
jq -e --slurpfile repo claude/settings.json '
  .model == "sonnet" and .statusLine == $repo[0].statusLine and
  .hooks.Other[0].hooks[0].command == "other" and
  .hooks.Stop[0].matcher == "local" and
  .hooks.Stop[0].hooks == [{"type":"command","command":"~/.claude/notify.sh stop extra"}] and
  .hooks.Stop[1:] == $repo[0].hooks.Stop and
  .hooks.PermissionRequest == $repo[0].hooks.PermissionRequest
' "$target" >/dev/null
cp "$target" "$sandbox/merged"
install_settings
cmp "$target" "$sandbox/merged"

shared="$sandbox/claude/settings.json"
jq '.statusLine.command="updated" | .hooks.Stop[0].hooks[0].timeout=5 | del(.hooks.PermissionRequest)' claude/settings.json > "$shared"
install_settings
jq -e '.statusLine.command=="updated" and (.hooks.Stop|length)==2 and
       .hooks.Stop[1].hooks[0].timeout==5 and (.hooks|has("PermissionRequest")|not)' "$target" >/dev/null
cp "$target" "$sandbox/merged"
echo '{' > "$shared"
expect_failure
cmp "$target" "$sandbox/merged"
cp claude/settings.json "$shared"
for invalid in '' '{' '[]' '{} {}' '{"hooks":{"Stop":{}}}'; do
    echo "$invalid" > "$target"
    expect_failure
    echo "$invalid" | cmp - "$target"
done
rm "$target"
ln -s "$shared" "$target"
expect_failure
[[ -L "$target" ]]
cmp "$shared" claude/settings.json
echo "Claude settings tests passed"
