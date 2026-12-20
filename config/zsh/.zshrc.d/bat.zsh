(( $+commands[bat] )) || return 0

# The same theme as Ghostty and herdr. delta uses it for git diffs, too.
export BAT_THEME="Catppuccin Mocha"

# Like cat, but with syntax colors. Plain text in pipes; the original is `command cat`.
alias cat='bat -pp'
