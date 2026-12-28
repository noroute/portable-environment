// omp notifications — parity with ~/.claude/notify.sh (Claude Code Stop /
// PermissionRequest hooks): macOS notification on session settle ("Question /
// decision needed" vs "Task complete") and on tool approval ("Approval
// needed: <tool>"), with tmux session:window (or project dir) as subtitle.
//
// Settle detection mirrors the herdr extension's guards: root UI session only
// (print/subagent contexts stay silent), duplicate/late agent_end events
// ignored via an agentActive flag, willContinue === true treated as "not
// settled yet".
// @ts-nocheck — the omp extension host API ships no types; every value is
// treated as unknown and guarded at the point of use.

import { execFileSync, spawn } from "node:child_process";
import path from "node:path";

// Shapes the host may pass; nothing is trusted beyond the runtime guards.
interface PiEvent {
  toolName?: string;
  willContinue?: boolean;
  messages?: unknown;
}
interface PiCtx {
  hasUI?: boolean;
  cwd?: string;
  isIdle?: () => boolean;
}
interface PiHost {
  on(event: string, handler: (event: PiEvent, ctx: PiCtx) => void): void;
}
interface TextBlock {
  type?: unknown;
  text?: unknown;
}
interface ChatMessage {
  role?: unknown;
  content?: unknown;
}

function esc(value: unknown): string {
  return String(value ?? "").replace(/[\\"]/g, "");
}

function paneContext(cwd?: string): string {
  if (process.env.TMUX) {
    try {
      return execFileSync("tmux", ["display-message", "-p", "#S:#W"], {
        encoding: "utf8",
        timeout: 1000,
      }).trim();
    } catch {
      // tmux query failed; fall back to the directory name
    }
  }
  return path.basename(cwd || process.cwd());
}

function notify(message: string, cwd?: string): void {
  const script =
    `display notification "${esc(message)}" with title "omp" subtitle "${esc(paneContext(cwd))}"`;
  try {
    const child = spawn("osascript", ["-e", script], {
      stdio: "ignore",
      detached: true,
    });
    child.on("error", () => {}); // notifications are best-effort
    child.unref();
  } catch {
    // osascript missing or spawn failure must not break the session
  }
}

function blockText(block: unknown): string {
  if (typeof block === "string") return block;
  const { type, text } = (block ?? {}) as TextBlock;
  return type === "text" && typeof text === "string" ? text : "";
}

function messageText(message: unknown): string {
  const { content } = (message ?? {}) as ChatMessage;
  if (typeof content === "string") return content;
  if (Array.isArray(content))
    return content.map(blockText).filter(Boolean).join("\n");
  return "";
}

function lastAssistantText(messages: unknown): string {
  if (!Array.isArray(messages)) return "";
  for (let i = messages.length - 1; i >= 0; i -= 1) {
    const { role } = (messages[i] ?? {}) as ChatMessage;
    if (role !== "assistant") continue;
    const text = messageText(messages[i]);
    if (text) return text;
  }
  return "";
}

export default function (pi: PiHost) {
  let rootSession = false;
  let agentActive = false;
  let lastCwd: string | undefined;

  function rememberCwd(ctx: PiCtx): void {
    if (typeof ctx?.cwd === "string" && ctx.cwd) lastCwd = ctx.cwd;
  }

  function activateRootSession(ctx: PiCtx): boolean {
    if (ctx?.hasUI !== true) return false; // print/subagent contexts stay silent
    rootSession = true;
    return true;
  }

  pi.on("session_start", (_event, ctx) => {
    if (!activateRootSession(ctx)) return;
    rememberCwd(ctx);
    // A reload can replace this extension mid-run without a new agent_start.
    agentActive = ctx?.isIdle?.() === false;
  });

  pi.on("session_switch", (_event, ctx) => {
    if (!activateRootSession(ctx)) return;
    rememberCwd(ctx);
    agentActive = ctx?.isIdle?.() === false;
  });

  pi.on("agent_start", (_event, ctx) => {
    if (!rootSession && !activateRootSession(ctx)) return;
    rememberCwd(ctx);
    agentActive = true;
  });

  pi.on("tool_approval_requested", (event, ctx) => {
    if (!rootSession && !activateRootSession(ctx)) return;
    rememberCwd(ctx);
    notify(`Approval needed: ${esc(event?.toolName || "tool")}`, lastCwd);
  });

  pi.on("agent_end", (event) => {
    if (!rootSession) return;
    if (!agentActive) return; // duplicate/late end event
    if (event?.willContinue === true) return; // continuation scheduled; not a settle
    agentActive = false;

    const tail = lastAssistantText(event?.messages).slice(-200);
    notify(
      tail.includes("?") ? "Question / decision needed" : "Task complete",
      lastCwd,
    );
  });
}