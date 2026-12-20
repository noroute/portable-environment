#!/bin/bash
# @raycast.schemaVersion 1
# @raycast.title Open Gmail
# @raycast.mode silent
# @raycast.packageName Browser
# @raycast.icon 📧
# @raycast.description Switch to Gmail in Brave, or open it in a new tab
exec "$HOME/.local/bin/browser-tab" "https://mail.google.com/"
