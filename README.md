# portable-environment

Portable minimal, opinionated dotfiles for Mac, managed with [rcm](https://github.com/thoughtbot/rcm).

## What's included

### Shell (zsh + antidote)

[Antidote](https://getantidote.github.io/) plugin manager, with a configuration approach based on [zdotdir](https://github.com/getantidote/zdotdir). Plugins are declared in a single `.zsh_plugins.txt` file and organized by category:

- **Completions** — [fzf-tab](https://github.com/Aloxaf/fzf-tab) for fuzzy Tab completion, [zsh-completions](https://github.com/zsh-users/zsh-completions) for extra definitions, [ez-compinit](https://github.com/mattmc3/ez-compinit) for fast init
- **Editing** — sensible keybindings (Home/End/Delete just work), emacs and vi mode support
- **History** — shared across sessions, deduplication, substring search with Up/Down
- **Utilities** — macOS helpers (`cdf`, `flushdns`), safe `rm`/`mv`/`cp`, `extract` for any archive, git aliases (`gst`, `gco`, `gl`, `gp`, etc.)
- **Fish-like features** — syntax highlighting, autosuggestions (right-arrow to accept), history substring search

### Prompt

[Starship](https://starship.rs/) cross-shell prompt.
![Zsh starship prompt](img/zsh-starship.png)


### Viewing files

[bat](https://github.com/sharkdp/bat) — `cat` shows files with syntax colors (`command cat` is the original), `bat` adds line numbers, Git changes and paging.

### Directory navigation

[Zoxide](https://github.com/ajeetdsouza/zoxide) — `z` to jump to frecent directories.

### Editors

[Spacemacs configuration](spacemacs) requires a [separate installation](#install-spacemacs). With an Emacs server running, `et` opens a new client frame (`emacsclient -c`). Use `emacsclient -t` for a terminal frame. `e` opens Emacs.app.

### Terminal multiplexer

[tmux](https://github.com/tmux/tmux) configuration.

### Git

Aliases (via oh-my-zsh git plugin), global gitignore, diffs with [delta](https://github.com/dandavison/delta).

### macOS

[Optional Emacs keybindings](#install-macos-keybindings) move by word (Option-F, Option-B), delete the next word (Option-D) and jump to the start or end of the document (Option-<, Option->). They replace the special characters on those keys and work in apps that use the macOS text system and honor custom bindings. Apps with their own keyboard handling may ignore them.

[`macos-defaults.sh`](macos-defaults.sh) configures standard function keys, fast key repeat, list-view Finder, tap-to-click, auto-hiding Dock, a screen saver hot corner, an immediate lock-screen password and automatic updates for [Rectangle](https://rectangleapp.com).

`disk-advisor` (linked to `~/.local/bin`) shows where disk space goes and suggests the five most effective cleanup actions with ready-to-run commands. At start it asks for your priorities: main goal (most space / safest / least effort), how far suggestions may go (regenerating caches → re-downloadable data → your own files), a target in GB, when something counts as unused, and which areas are off-limits. The scan runs while you answer. It covers app and package-manager caches, Homebrew, stale `node_modules`/`target`/venvs, Xcode and simulators, Docker/VMs, Ollama/LM Studio/Hugging Face models, unused apps, installers, old downloads, large files, iOS backups, media folders and deleted-user leftovers. It never deletes anything itself. Answers are remembered in `~/.local/state/disk-advisor/`; `disk-advisor --defaults` skips the questions, and `--help` lists flags for scripting. For complete numbers, give your terminal Full Disk Access, since app sandboxes in `~/Library/Containers` are otherwise unreadable.

### Agents

Several coding agents at once in [herdr](https://herdr.dev), adapted from [agentic-mac](https://github.com/lab129-ai/agentic-mac) (see `config/agentic-mac/VENDORED.md`).

Install at least one agent CLI separately (`claude`, `codex` or `agy`) and start it once. Then install herdr's hooks for each one you use, so herdr can restore its sessions. They change the agent's own settings, so they are not part of this repo; `herdr integration status` shows what is installed.

```sh
herdr integration install claude
herdr integration install codex
herdr integration install antigravity-cli # agy
```

Start `herdr`, then run `cr new` inside a Git repository with at least one commit.

- `cr new -x login-form "Build the login form"` starts Codex with its own Git worktree, branch and ten ports starting at `$PORT`. Use `-c` for Claude Code or `-a` for Antigravity. The branch starts from what the main checkout has checked out.
- `cr hq` is the dashboard, `cr ls` the same as a list, `cr go [name]` jumps to an agent, `cr clean` removes merged worktrees and asks for each one.
- herdr keys (`config/herdr/config.toml`), after `Ctrl B`: `A` / `Shift A` next / previous agent, `D` lazygit, `M` main project, `Shift C` remove this worktree.
- Notifications: herdr shows them through `terminal-notifier` when an agent finishes or needs you. A click opens the terminal. Once per Mac, run this and allow notifications when macOS asks, otherwise `terminal-notifier` is refused. `terminal-notifier -diagnose` shows what is wrong; a macOS update can make the step necessary again.

  ```sh
  open -n "$(brew --prefix terminal-notifier)/terminal-notifier.app" --args -message "Test"
  ```

- Shell: `lg` (lazygit), `y` (yazi, stays in the folder you quit in), `Ctrl R` (fzf history search).
- The skill `herdr-at-work` lets agents show a document in a pane beside them or start a second agent, for example as a reviewer.

### Terminal

[Ghostty](https://ghostty.org) (`config/ghostty/config`): JetBrains Mono Nerd Font, Catppuccin Mocha, no title bar.

### Browser

[Brave](https://brave.com), set up for the keyboard with Arc's keys where Brave allows it. Install it yourself; it is not in the Brewfile, because it may come from different sources on different machines. Then, once per Mac:

- `brave://settings/system/shortcuts`:
  - **Commander** `Cmd K`, Brave's command palette. Its default is `Cmd Shift P`; `:>` in the address bar also opens it.
  - **New Split View** `Ctrl Shift +`, as in Arc. It splits the current tab with one you pick.
  - **Copy URL** `Cmd Shift C`. Remove that key from **Inspect** first.

  Brave warns about conflicts. Chrome's `Cmd Option N` opens a Tor window in Brave.
- Settings: turn on "Cycle through the most recently used tabs with Ctrl-Tab". Hold `Ctrl` and press `Tab` repeatedly to go back through recent tabs.
- [Vimium](https://github.com/philc/vimium) from the Chrome Web Store. `f` labels links and buttons so you can open them by typing, `T` searches open tabs, `^` goes to the previous tab, `yy` copies the URL. Exclude pages with their own keys, such as Gmail, in its options.

### Raycast

`raycast/` holds [Raycast script commands](https://github.com/raycast/script-commands). It is not symlinked by rcm; to use them, add the folder in Raycast under Settings → Extensions → Script Commands → Add Directories, then give a command a hotkey in its settings.

- `connect-airpods.sh` connects the first paired Bluetooth device whose name contains "AirPods" (set `AIRPODS_ADDRESS` to pin one). It turns Bluetooth on if needed and retries up to three times. Requires `blueutil`.
- `open-project.sh` searches `~/git` by part of a folder name and opens the project in herdr. To also open it in an editor, install Zed, Visual Studio Code or Cursor separately. The script tries them in that order.
- `next-agent.sh`, `agent-dashboard.sh` and `open-herdr.sh` go to the next agent that needs you, the dashboard, and a new herdr window.
- `kill-port.sh` ends the program that listens on a port.
- `open-gmail.sh` and `open-calendar.sh` switch to Gmail or Google Calendar in Brave, or open it in a new tab. They use `browser-tab` (linked to `~/.local/bin`). The first time, macOS asks whether Raycast may control Brave.

To open Raycast with `Cmd Space`, first turn off "Show Spotlight search" in System Settings → Keyboard → Keyboard Shortcuts → Spotlight. Then set `Cmd Space` as the Raycast hotkey in Raycast's settings.

Suggested hotkeys, with Raycast's Hyper Key on Caps Lock (Settings → Keyboard → Hyper Key, including Shift; no Karabiner needed): `Hyper A` Next Agent, `Hyper D` Agent Dashboard, `Hyper O` Open Project, `Hyper G` My Pull Requests, `Hyper Enter` Open herdr, `Hyper V` Clipboard History, `Hyper Space` Search Menu Items, `Hyper M` Open Gmail, `Hyper K` Open Google Calendar, and letters for apps, such as `Hyper T` for the terminal.

`My Pull Requests` comes from the [GitHub extension](https://www.raycast.com/raycast/github): install it from Raycast's Store and sign in when you first run the command.

Extensions and hotkeys live in Raycast, not in this repo. To move them to another Mac, use Raycast's `Export Settings & Data` and `Import Settings & Data` commands.

### Homebrew packages

`Brewfile` tracks shell dependencies and daily-driver tools.

### Claude Code

Custom settings and [Starship](https://starship.rs/) integration via [cship](https://cship.dev/) (`claude/`).
![cship starship pass-through](img/claude-cship.png)

Notifications come from [herdr](#agents), not from Claude Code hooks: when an agent in the background finishes or needs you. There are none for Claude Code outside herdr, or while no herdr window is open.

The safety guardrails (`claude/hooks/safety-check.py` + `safety-patterns.yaml`) are version-controlled here but dormant for Claude Code — `settings.json` doesn't wire them; the same patterns are enforced for omp via `toolInterceptor` (below). `~/.claude/hooks/auto-lint.py` (PostToolUse lint fixers) is likewise dormant and intentionally kept out of this repo.

### omp

`omp/agent/` shares Claude Code's configuration with omp instead of duplicating it:

- `AGENTS.md` → symlink to `~/.claude/CLAUDE.md` (global standing orders)
- `rules/` → whole-directory symlink to `~/.claude/rules`
- `skills/` → whole-directory symlink to `~/.claude/skills`
- `extensions/notify.ts` → macOS notifications on session settle and tool approval (`extensions/` also holds the self-managed `herdr-omp-agent-state.ts`, which stays out of this repo)

Company-context content (rules, skills) lives as real files in `~/.claude` and is never committed to this personal repo; the repo holds only the path-only symlinks above. On a new machine: clone the repo, restore company content to `~/.claude`, then run `rcup`. Missing company files degrade gracefully — omp just sees fewer rules/skills. The whole-directory links are declared in `rcrc` (`SYMLINK_DIRS`), so regenerated or newly added rules (e.g. `upvest-org.md`, which is regenerated by an upstream tool — never edit it here) and skills are picked up by omp on next start without re-running `rcup`.

omp's own `~/.omp/agent/config.yml` is machine-specific (model roles, theme) and not repo-managed. Its `toolInterceptor` block mirrors `claude/hooks/safety-patterns.yaml` as deterministic deny rules for the bash tool — pattern-only rules are always enforced, including in yolo approval mode:

```yaml
toolInterceptor:
  enabled: true
  rules:
    - tools: [bash]
      pattern: '\brm\b(?=[^;&|]*(?:--recursive\b|-[a-zA-Z]*[rR]))(?=[^;&|]*(?:--force\b|-[a-zA-Z]*f))'
      message: "Destructive delete blocked: rm with recursive+force"
    # … port every entry of claude/hooks/safety-patterns.yaml verbatim …
    # terraform-production-apply combines match+requires into one pattern:
    - tools: [bash]
      pattern: '(?:(?:terragrunt|terraform)\s+apply[\s\S]*(?:live|production|prod)|(?:live|production|prod)[\s\S]*(?:terragrunt|terraform)\s+apply)'
      flags: i
      message: "Production apply blocked. CI/CD is the only path to production."
```

## Setup

These steps assume [Homebrew](https://brew.sh/) is installed at `/opt/homebrew`, the path used by the [zsh configuration](config/zsh/.zshrc).

```sh
# Install rcm
brew install rcm

# Clone this repo
git clone https://github.com/noroute/portable-environment.git ~/git/portable-environment

# Install Homebrew packages
brew bundle --file="$HOME/git/portable-environment/Brewfile"
```

Before linking, put your name, email and GitHub username in `~/.git_userdetails`, which [gitconfig](gitconfig) includes:

```ini
[user]
  name = Your Name
  email = you@example.com
[github]
  user = your-github-username
```

Also configure GitHub SSH access or remove the rule that rewrites GitHub HTTPS URLs to SSH.

```sh
# Load the repository's exclusions and zsh symlink rule on the first run
RCRC="$HOME/git/portable-environment/rcrc" rcup
```

Open a new login shell to load the configuration.

### Install macOS keybindings

[`rcrc`](rcrc) excludes `Library`. To install the [binding dictionary](Library/KeyBindings/DefaultKeyBinding.dict) for your account, link it at [Apple’s documented path](https://developer.apple.com/library/archive/documentation/Cocoa/Conceptual/EventOverview/TextDefaultsBindings/TextDefaultsBindings.html). If you already have a dictionary, merge the entries you want into it instead. The commands below leave an existing file or symlink alone.

```sh
mkdir -p "$HOME/Library/KeyBindings"
ln -s "$HOME/git/portable-environment/Library/KeyBindings/DefaultKeyBinding.dict" \
  "$HOME/Library/KeyBindings/"
```

Quit and reopen TextEdit, type a few words, place the cursor at the start and press Option-F. The cursor should move to the end of the first word.

### Apply macOS preferences

Review [the script](macos-defaults.sh) before running it. It restarts Finder and the Dock. Log out and back in afterward for all changes to take effect.

```sh
bash ~/git/portable-environment/macos-defaults.sh
```

### Install Spacemacs

The [Brewfile](Brewfile) installs Emacs and `rcup` links `~/.spacemacs`. On a fresh Emacs setup, install Spacemacs itself before launching Emacs for the first time. If you already have an Emacs configuration, follow the [upstream installation instructions](https://github.com/syl20bnr/spacemacs#install) to preserve it.

```sh
git clone https://github.com/syl20bnr/spacemacs.git "$HOME/.emacs.d"
open -a Emacs.app
```

Let Spacemacs finish installing packages. If `et` cannot connect, run `M-x server-start` in Emacs.

### Claude Code settings

After `rcup`, run the installer below. Rerun it when [shared settings](claude/settings.json) change. If `~/.claude/settings.json` is a symlink, the installer stops. Back up its contents and replace the link with a regular local copy before retrying.

```sh
bash ~/git/portable-environment/scripts/install-claude.sh
```

The installer uses `jq` to replace `statusLine` and remove the notification hooks (`~/.claude/notify.sh`) that earlier versions added. It preserves unrelated hooks and other local settings. Before replacing an existing file, it saves a private backup beside it as `settings.json.backup.*`. Invalid JSON leaves the original untouched.

## Attribution

The zsh configuration approach is inspired by [zdotdir](https://github.com/getantidote/zdotdir).
