# cr and the scripts behind the Hyper keys. Last, so nothing else is shadowed.
path=($path $HOME/.config/agentic-mac/bin(N))

(( $+commands[lazygit] )) && alias lg=lazygit

# y: browse files with yazi, and be in that folder when you quit
if (( $+commands[yazi] )); then
  y() {
    local tmp cwd
    tmp=$(mktemp -t yazi-cwd)
    yazi "$@" --cwd-file="$tmp"
    cwd=$(<"$tmp")
    command rm -f -- "$tmp"
    [[ -n $cwd && $cwd != $PWD ]] && cd -- "$cwd"
  }
fi
