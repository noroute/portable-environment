---
name: herdr-at-work
description: "Work visibly next to the human in herdr: show a document in a pane beside you with glow, or start a second agent in its own tab and talk to it. Use when the human asks for one of these, or asks to see, read or review something while you keep working. Requires HERDR_ENV=1."
---

# Working next to the human in herdr

You run in a herdr pane. The human sees the same screen and can step into any pane. These two patterns let them read along and work with you. For every other herdr command, `herdr --skill` prints the full guide; the installed `herdr` is the authority for syntax.

First check `test "${HERDR_ENV:-}" = 1`. If it fails, you are not inside herdr: say so and do not use these commands.

## Rules

- **The human decides.** Never answer a question or permission dialog of another agent, and never send it Enter, `y` or arrow keys. If another agent is `blocked`, tell the human which one and let them answer.
- **Close only what you opened** in this conversation. Never close, move or rename other panes, tabs, workspaces or windows.
- **Keep the focus where it is.** Use `--no-focus`. Tell the human which keys bring them there.
- **Talk only to agents you started**, or the ones the human names.
- Never stop the herdr server, never use `--trust-repository` or `--force`, never `workspace close --group`.
- IDs come from the JSON answers. Do not guess them.

## 1. Show a document beside you

```bash
pane=$(herdr pane split --current --direction right --cwd "$PWD" --no-focus | jq -r .result.pane.pane_id)
herdr pane run "$pane" "glow -p docs/plan.md"
```

Use `--direction down` if your pane is narrow (`herdr pane layout --pane "$HERDR_PANE_ID"` shows the size). Tell the human: "It is on the right. `Ctrl B`, `L` to scroll there, `Ctrl B`, `H` back."

When you changed the file, show it again in the same pane: `herdr pane send-keys "$pane" q`, then the same `pane run`. When the human is done, close only that pane: `herdr pane close "$pane"`. They can close it themselves with `Ctrl B`, `X`.

If `glow` is missing, use `less` the same way.

## 2. A second agent in its own tab

For a review, a second opinion or a side task. It gets a tab of its own, so the human can watch it and type into it.

```bash
pane=$(herdr tab create --workspace "$HERDR_WORKSPACE_ID" --cwd "$PWD" --label reviewer --no-focus | jq -r .result.root_pane.pane_id)
herdr agent start reviewer --kind codex --pane "$pane"
herdr agent prompt reviewer "Review the changes on this branch against main. Report only real problems, with file and line. Do not change files." --wait --timeout 600000
herdr agent read reviewer --source recent-unwrapped --lines 200
```

- `--kind` is `claude`, `codex` or `agy`: the one the human asks for, else a different one than you. `command -v` shows which are installed.
- If `agent start` or `--wait` ends in `blocked`, the reviewer asks something. Tell the human: "The reviewer has a question in the tab reviewer: `Ctrl B`, `G`, type `reviewer`, `Enter`." Do not answer for them.
- Use a short unique name per helper (`reviewer`, `tests`, `docs`).
- Tell the human what came back, and what you will change. The helper does not know what you know, which is the point of a review.
- When it is done and the human agrees, close its tab: `herdr tab close <tab id>` with the ID from the `tab create` answer.
