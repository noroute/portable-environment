# Ctrl+R searches the history with fzf. Ctrl+T and Option+C stay free: they are Emacs keys here.
# Only the key bindings, because fzf's own completion would take Tab from fzf-tab.
_fzf_keys=${HOMEBREW_PREFIX:-/opt/homebrew}/opt/fzf/shell/key-bindings.zsh
if [[ -r $_fzf_keys ]]; then
  FZF_CTRL_T_COMMAND= FZF_ALT_C_COMMAND=
  source $_fzf_keys
fi
unset _fzf_keys
