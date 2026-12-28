#!/usr/bin/env python3
# PreToolUse hook: block dangerous commands using patterns from safety-patterns.yaml.

import json
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None

PATTERNS_FILE = Path(__file__).parent / "safety-patterns.yaml"


def load_patterns() -> list[dict]:
    if not PATTERNS_FILE.is_file():
        return []

    text = PATTERNS_FILE.read_text()

    if yaml is not None:
        return yaml.safe_load(text) or []

    # Minimal YAML parser for list-of-dicts without PyYAML.
    patterns: list[dict] = []
    current: dict = {}
    for line in text.split("\n"):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("- "):
            if current:
                patterns.append(current)
            current = {}
            stripped = stripped[2:].strip()
        if ":" in stripped and not stripped.startswith("-"):
            key, _, val = stripped.partition(":")
            val = val.strip().strip("'\"")
            current[key.strip()] = val
    if current:
        patterns.append(current)
    return patterns


def read_json_input() -> dict:
    try:
        return json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return {}


def get_command(data: dict) -> str:
    return data.get("tool_input", {}).get("command", "")


def make_deny_response(reason: str) -> dict:
    return {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }


def is_rm_recursive_force(cmd: str) -> bool:
    """Check for rm with both recursive and force flags in any combination."""
    for rm_match in re.finditer(r"(?:^|[;&|]\s*)\brm\b([^;&|]*)", cmd):
        flags = rm_match.group(1)
        has_recursive = bool(
            re.search(r"--recursive\b", flags) or re.search(r"-[a-zA-Z]*[rR]", flags)
        )
        has_force = bool(
            re.search(r"--force\b", flags) or re.search(r"-[a-zA-Z]*f", flags)
        )
        if has_recursive and has_force:
            return True
    return False


def resolve_flags(flag_str: str) -> int:
    flags = 0
    if flag_str and "i" in flag_str:
        flags |= re.IGNORECASE
    return flags


def check_pattern(pattern: dict, cmd: str) -> str | None:
    severity = pattern.get("severity", "block")
    if severity not in ("block", "warn"):
        return None

    builtin = pattern.get("builtin", "")
    if builtin == "rm_recursive_force":
        if is_rm_recursive_force(cmd):
            return pattern.get("message", "Blocked by safety check")
        return None

    match_str = pattern.get("match", "")
    if not match_str:
        return None

    flags = resolve_flags(pattern.get("flags", ""))

    if not re.search(match_str, cmd, flags):
        return None

    requires = pattern.get("requires", "")
    if requires:
        req_flags = resolve_flags(pattern.get("requires_flags", ""))
        if not re.search(requires, cmd, req_flags):
            return None

    return pattern.get("message", "Blocked by safety check")


def check_by_names(cmd: str, names: set[str]) -> str | None:
    for p in load_patterns():
        if p.get("name", "") in names and (result := check_pattern(p, cmd)):
            return result
    return None


DESTRUCTIVE_NAMES = {
    "rm-recursive-force",
    "rm-recursive",
    "drop-table",
    "drop-database",
    "drop-schema",
    "delete-from",
    "truncate",
    "alter-table-drop",
    "git-force-push",
    "kubectl-delete",
    "bq-all-commands",
}
AUTH_NAMES = {"gcloud-auth", "gh-auth", "confluent-auth"}


def check_destructive_commands(cmd: str) -> str | None:
    return check_by_names(cmd, DESTRUCTIVE_NAMES)


def check_production_apply(cmd: str) -> str | None:
    return check_by_names(cmd, {"terraform-production-apply"})


def check_auth_attempts(cmd: str) -> str | None:
    return check_by_names(cmd, AUTH_NAMES)


def main():
    data = read_json_input()
    cmd = get_command(data)

    if not cmd:
        sys.exit(0)

    patterns = load_patterns()

    for pattern in patterns:
        reason = check_pattern(pattern, cmd)
        if reason:
            print(json.dumps(make_deny_response(reason)))
            return

    sys.exit(0)


if __name__ == "__main__":
    main()
