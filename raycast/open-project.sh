#!/bin/bash
# @raycast.schemaVersion 1
# @raycast.title Open Project
# @raycast.mode silent
# @raycast.packageName agentic-mac
# @raycast.icon 📂
# @raycast.description Open a project in your editor and in herdr
# @raycast.argument1 { "type": "text", "placeholder": "part of the name" }
exec "$HOME/.config/agentic-mac/bin/open-project" "$1"
