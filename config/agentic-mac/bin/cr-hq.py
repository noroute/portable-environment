# /// script
# requires-python = ">=3.11"
# dependencies = ["textual==8.2.8"]
# ///
"""cr hq: all agents in herdr on one screen.

Y approves, but only the question that is on the screen: the agent is fixed by its pane, and right before
the key is sent we check that it still asks the same thing.
"""

import json
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

from rich.text import Text
from textual import on, work
from textual.app import App
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import DataTable, Footer, Input, Label, RadioButton, RadioSet, RichLog, Static

READ_FIRST = 1.0  # seconds a question must be on the screen before Y works
HERE = Path(__file__).resolve().parent
AGENTS = {"claude": "Claude Code", "codex": "Codex", "agy": "Antigravity"}
STATES = {  # order on the screen, label, color
    "blocked": ("needs you", "bold red"),
    "done": ("done", "green"),
    "working": ("working", "yellow"),
    "idle": ("idle", "dim"),
    "unknown": ("unknown", "dim"),
    "none": ("no agent", "dim"),
}


def run(*cmd, cwd=None, timeout=5):
    try:
        r = subprocess.run(cmd, check=False, cwd=cwd, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, str(e)
    return r.returncode, (r.stdout + (r.stderr if r.returncode else "")).rstrip()


def herdr(kind):
    code, out = run("herdr", kind, "list")
    try:
        return json.loads(out)["result"][f"{kind}s"] if code == 0 else []
    except (ValueError, KeyError):
        return []


def git(folder, *args):
    code, out = run("git", "-C", folder, *args)
    return out if code == 0 else ""


@dataclass
class Row:
    key: str  # the pane of the agent, or the workspace if it has none
    state: str
    name: str
    project: str
    agent: str
    folder: str
    question: int = 0  # changes with every new state of the agent
    port: str = ""
    branch: str = ""
    changes: int = 0

    def __post_init__(self):
        self.branch = git(self.folder, "branch", "--show-current")
        self.changes = len(git(self.folder, "status", "--porcelain").splitlines())
        port = Path(git(self.folder, "rev-parse", "--absolute-git-dir") or "/nowhere") / "agentic-mac-port"
        self.port = port.read_text().strip() if port.is_file() else ""

    @property
    def has_agent(self):
        return self.state != "none"


def load():
    spaces = {s["workspace_id"]: s for s in herdr("workspace")}
    rows = []
    for a in herdr("agent"):
        space = spaces.get(a["workspace_id"], {})
        folder = a.get("cwd") or ""
        tree = space.get("worktree") or {}
        state = a.get("agent_status", "unknown")
        name = space.get("label", a["pane_id"])
        rows.append(
            Row(
                a["pane_id"],
                state if state in STATES else "unknown",
                name,
                tree.get("repo_name", ""),
                a.get("agent") or "",
                folder,
                a.get("state_change_seq", 0),
            )
        )
    busy = {a["workspace_id"] for a in herdr("agent")}
    for key, space in spaces.items():
        tree = space.get("worktree")
        if tree and key not in busy:
            rows.append(Row(key, "none", space["label"], tree["repo_name"], "", tree["checkout_path"]))
    return sorted(rows, key=lambda r: (list(STATES).index(r.state), r.project, r.name))


def screen_of(pane):
    return run("herdr", "pane", "read", pane, "--source", "visible", "--ansi")[1]


def changes_of(row):
    """Everything this branch adds to the main project, committed or not."""
    root = git(row.folder, "worktree", "list", "--porcelain").split("\n")[0].removeprefix("worktree ")
    base = git(row.folder, "merge-base", "HEAD", git(root, "rev-parse", "HEAD")) if root else ""
    if not base:
        return "Not a Git project."
    new = git(row.folder, "ls-files", "--others", "--exclude-standard")
    parts = [f"New files, not in Git yet:\n{new}\n"] if new else []
    parts.append(git(row.folder, "diff", "--color=always", base))
    return "\n".join(p for p in parts if p) or "No changes."


class Ask(ModalScreen):
    BINDINGS = [("escape", "dismiss(None)", "Cancel")]


class NewAgent(Ask):
    def __init__(self, project):
        super().__init__()
        self.project = project

    def compose(self):
        installed = [k for k in AGENTS if run("/usr/bin/which", k)[0] == 0] or list(AGENTS)
        with Vertical(classes="box"):
            yield Label(f"New agent in {self.project}", classes="title")
            yield Input(placeholder="name, for example login-form", id="name")
            yield Input(placeholder="task", id="task")
            with RadioSet(id="agent"):
                for n, k in enumerate(installed):
                    yield RadioButton(AGENTS[k], value=n == 0, name=k)
            yield Label("Tab: next field   Space: choose   Enter in a text field: start   Esc: cancel", classes="hint")

    @on(Input.Submitted)
    def done(self):
        name = self.query_one("#name", Input).value.strip().lower().replace(" ", "-")
        if name:
            self.dismiss((name, self.query_one("#task", Input).value.strip(), self.query_one(RadioSet).pressed_button.name))


class Tell(Ask):
    def __init__(self, name):
        super().__init__()
        self.agent_name = name

    def compose(self):
        with Vertical(classes="box"):
            yield Label(f"Tell {self.agent_name}", classes="title")
            yield Input(placeholder="what to do next", id="text")
            yield Label("Enter: send   Esc: cancel", classes="hint")

    @on(Input.Submitted)
    def done(self, event):
        self.dismiss(event.value.strip() or None)


class Cockpit(App):
    CSS = """
    #top { height: 1; padding: 0 1; text-style: bold; }
    DataTable { width: 3fr; }
    #side { width: 2fr; border-left: solid $primary; padding: 0 1; }
    #what { text-style: bold; color: $accent; }
    RichLog { height: 1fr; }
    Ask { align: center middle; }
    .box { width: 76; height: auto; border: round $primary; padding: 1 2; background: $surface; }
    .title { text-style: bold; margin-bottom: 1; }
    .hint { color: $text-muted; margin-top: 1; }
    RadioSet { width: 100%; }
    """
    BINDINGS = [
        ("enter", "go", "Go there"),
        ("n", "new", "New agent"),
        ("p", "tell", "Prompt"),
        ("y", "approve", "Approve"),
        ("d", "diff", "Changes"),
        ("r", "reload", "Refresh"),
        ("q", "quit", "Quit"),
    ]
    ENABLE_COMMAND_PALETTE = False

    def __init__(self):
        super().__init__()
        self.rows = {}
        self.selected = None  # the key of a row, so it stays on the same agent when the order changes
        self.diff = False
        self.shown = None  # pane, diff or not, text, question
        self.shown_since = 0.0

    def compose(self):
        yield Static("Cockpit", id="top")
        with Horizontal():
            yield DataTable(cursor_type="row")
            with Vertical(id="side"):
                yield Static("", id="what")
                yield RichLog(wrap=False, auto_scroll=False)
        yield Footer()

    def on_mount(self):
        self.query_one(DataTable).add_columns("State", "Name", "Project", "Agent", "Port", "Branch", "Changes")
        self.reload()
        self.set_interval(3, self.reload)

    @work(thread=True, exclusive=True, group="load")
    def reload(self):
        rows = load()
        self.call_from_thread(self.fill, rows)

    def fill(self, rows):
        table = self.query_one(DataTable)
        self.rows = {r.key: r for r in rows}
        if self.selected not in self.rows:
            self.selected = rows[0].key if rows else None
        with self.prevent(DataTable.RowHighlighted):
            table.clear()
            for r in rows:
                label, style = STATES[r.state]
                cells = [r.name, r.project, AGENTS.get(r.agent, r.agent), r.port, r.branch, str(r.changes or "")]
                table.add_row(Text(label, style), *(Text(c) for c in cells), key=r.key)
            if self.selected:
                table.move_cursor(row=table.get_row_index(self.selected))
        waiting = sum(r.state == "blocked" for r in rows)
        agents = sum(r.has_agent for r in rows)
        top = f"Cockpit   {agents} agent{'' if agents == 1 else 's'}" + (f", {waiting} waiting for you" if waiting else "")
        self.query_one("#top", Static).update(top if rows else "Cockpit   Nothing open. Open a project with Hyper O.")
        self.look()

    @on(DataTable.RowHighlighted)
    def moved(self, event):
        self.selected = event.row_key.value
        self.look()

    @work(thread=True, exclusive=True, group="look")
    def look(self):
        row, diff = self.rows.get(self.selected), self.diff
        if not row:
            text = ""
        elif diff or not row.has_agent:
            text = changes_of(row)
        else:
            text = screen_of(row.key)
        self.call_from_thread(self.show, row, diff, text)

    def show(self, row, diff, text):
        if not row or row.key != self.selected or diff != self.diff:
            return
        self.query_one("#what", Static).update(Text(f"{row.name}: {'what it says' if row.has_agent and not diff else 'changes'}"))
        now = (row.key, diff, text, row.question)
        if now == self.shown:
            return
        log = self.query_one(RichLog)
        same = self.shown and self.shown[:2] == (row.key, diff)
        self.shown = now
        self.shown_since = time.monotonic()
        at = log.scroll_y if same else 0
        log.clear()
        log.write(Text.from_ansi(text))
        log.scroll_to(y=at, animate=False)

    @on(DataTable.RowSelected)
    def action_go(self):
        row = self.rows.get(self.selected)
        if row:
            run("herdr", "agent" if row.has_agent else "workspace", "focus", row.key)

    def action_diff(self):
        self.diff = not self.diff
        self.look()

    def action_reload(self):
        self.reload()

    @work(thread=True, exclusive=True, group="approve")
    def action_approve(self):
        pane, diff, text, question = self.shown or (None, True, "", 0)
        row = self.rows.get(pane)
        if not row or pane != self.selected or diff or row.state != "blocked":
            problem = "Nothing to approve here. The question must be on the screen."
        elif time.monotonic() - self.shown_since < READ_FIRST:
            problem = "This question has just appeared. Read it first."
        else:
            now = next((a for a in herdr("agent") if a["pane_id"] == pane), {})
            same = now.get("agent_status") == "blocked" and now.get("state_change_seq", 0) == question
            if same and screen_of(pane) == text:
                code, out = run("herdr", "pane", "send-keys", pane, "enter")
                problem = out if code else ""
            else:
                problem = "The question has changed. Nothing was sent, please read it again."
        if problem:
            self.call_from_thread(self.notify, problem, severity="warning", markup=False)
        else:
            self.call_from_thread(self.notify, f"Approved for {row.name}", markup=False)
        self.call_from_thread(self.reload)

    def action_tell(self):
        row = self.rows.get(self.selected)
        if not row or not row.has_agent:
            self.notify("There is no agent in this row. N starts one.")
        elif row.state == "blocked":
            self.notify("It has a question first. Y approves it, Enter takes you there.")
        else:
            self.push_screen(Tell(row.name), lambda text: text and self.in_background("herdr", "agent", "prompt", row.key, text))

    def action_new(self):
        row = self.rows.get(self.selected)
        if not row or not row.project:
            self.notify("Choose a row with a Git project, or open one with Hyper O.")
            return

        def start(answer):
            if answer:
                name, task, agent = answer
                self.notify(f"Starting {AGENTS[agent]} in {name} ...")
                self.in_background(str(HERE / "cr"), "new", f"--{agent}", name, *([task] if task else []), cwd=row.folder)

        self.push_screen(NewAgent(row.project), start)

    @work(thread=True)
    def in_background(self, *cmd, cwd=None):
        code, out = run(*cmd, cwd=cwd, timeout=90)
        if code:
            self.call_from_thread(self.notify, Text(out).plain, severity="error", timeout=20, markup=False)
        self.call_from_thread(self.reload)


if __name__ == "__main__":
    Cockpit().run()
