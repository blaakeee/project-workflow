#!/usr/bin/env python3
"""
Pre-tool-use guard for agent instruction files, merge gates and destructive commands.

Agents may propose changes to the files that govern them, but a person applies them.
Instructions alone can't hold that line (the model chooses whether to follow them), so this
runs before every file edit and shell command, which per-path permission rules miss
(`sed -i`, `>`, scripts).

One script, two agents, so their lists never drift:

  claude:  plugin hooks/hooks.json   -> guard_protected.py claude  (prints an "ask" decision)
  codex:   .codex/hooks.json         -> guard_protected.py codex   (exit 2 = refused; Codex
                                                                    has no per-file "ask")

Protected inside the current repo: CLAUDE.md, AGENTS.md and AGENTS.override.md at any depth,
.claude/, .codex/, .githooks/, scripts/merge-pr.sh, and any path listed (one per line) in the
repo's `.protected-paths`, which is itself protected. Paths outside the repo are ignored, so
an agent's own memory under ~/.claude is not caught.

Reads the hook's JSON on stdin: tool_name, cwd, and tool_input.command (Codex: the patch text
for apply_patch, the shell command for Bash) or tool_input.file_path (Claude's Edit/Write).
Fails closed: Codex runs the tool anyway when a hook crashes, so any error refuses.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys

PROTECTED_NAMES = {"CLAUDE.md", "AGENTS.md", "AGENTS.override.md", ".protected-paths"}
PROTECTED_DIRS = (".claude", ".codex", ".githooks")
PROTECTED_FILES = ("scripts/merge-pr.sh",)
EXTRA_FILE = ".protected-paths"

SHELL_NAMES = r"CLAUDE\.md|AGENTS(?:\.override)?\.md|\.claude|\.codex|\.githooks|merge-pr\.sh|\.protected-paths"
WRITES = re.compile(
    r">|\btee\b|\bsed\b[^|;&]*\s-i|\bperl\b|\bpython3?\b|\bnode\b|\bruby\b|\bmv\b|\bcp\b|\brm\b"
    r"|\btruncate\b|\bdd\b|\bln\b|\bchmod\b|\binstall\b|\bpatch\b|\bed\b|\bex\b|\bvi(m)?\b"
    r"|\bgit\s+(checkout|restore|apply|am|mv|rm|stash|reset|clean|commit|cherry-pick|revert|merge|rebase)\b"
)
# Never done by an agent on its own say-so, whatever it touches.
FORBIDDEN_SHELL = [
    (re.compile(r"\bgit\s+push\b.*\s(--force|-f|--force-with-lease|--no-verify)\b"), "force or unverified push"),
    (re.compile(r"\bgit\s+commit\b.*\s--no-verify\b"), "commit skipping hooks"),
    (re.compile(r"\bgit\s+reset\s+--hard\b"), "git reset --hard"),
    (re.compile(r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*f|\brm\s+-[a-zA-Z]*f[a-zA-Z]*r"), "rm -rf"),
    (re.compile(r"\bgh\s+pr\s+merge\b"), "merging outside scripts/merge-pr.sh"),
]

PATCH_PATH = re.compile(r"^\*\*\* (?:Add|Update|Delete) File: (.+)$|^\*\*\* Move to: (.+)$", re.M)


def repo_root(cwd: str) -> str:
    try:
        out = subprocess.run(["git", "-C", cwd, "rev-parse", "--show-toplevel"],
                             capture_output=True, text=True, timeout=5)
        if out.returncode == 0 and out.stdout.strip():
            return os.path.realpath(out.stdout.strip())
    except (OSError, subprocess.SubprocessError):
        pass
    return os.path.realpath(cwd)


def extra_paths(root: str) -> list[str]:
    try:
        with open(os.path.join(root, EXTRA_FILE), encoding="utf-8") as f:
            lines = [ln.strip().strip("/") for ln in f]
    except OSError:
        return []
    return [ln for ln in lines if ln and not ln.startswith("#")]


def relative_to_repo(path: str, root: str, cwd: str) -> str | None:
    """The path relative to the repo root, or None when it lies outside the repo."""
    path = os.path.expanduser(path.strip())
    full = os.path.realpath(path if os.path.isabs(path) else os.path.join(cwd, path))
    rel = os.path.relpath(full, root)
    if rel == ".." or rel.startswith(".." + os.sep):
        return None
    return rel.replace(os.sep, "/")


def is_protected(path: str, root: str, cwd: str, extras: list[str]) -> bool:
    rel = relative_to_repo(path, root, cwd)
    if rel is None:
        return False
    parts = [p for p in rel.split("/") if p not in ("", ".")]
    if not parts:
        return False
    if parts[-1] in PROTECTED_NAMES or any(p in PROTECTED_DIRS for p in parts):
        return True
    joined = "/".join(parts)
    return any(joined == f or joined.startswith(f + "/") for f in (*PROTECTED_FILES, *extras))


def shell_pattern(extras: list[str]) -> re.Pattern[str]:
    names = SHELL_NAMES + "".join("|" + re.escape(e) for e in extras)
    return re.compile(r"(?<![\w.-])(?:" + names + r")(?![\w-])")


def reason_for(tool: str, tool_input: dict, root: str, cwd: str) -> str | None:
    extras = extra_paths(root)
    command = tool_input.get("command")
    if tool == "apply_patch" and isinstance(command, str):
        for m in PATCH_PATH.finditer(command):
            path = (m.group(1) or m.group(2)).strip()
            if is_protected(path, root, cwd, extras):
                return f"{path} is protected"
        return None
    if tool in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
        path = str(tool_input.get("file_path") or tool_input.get("notebook_path") or "")
        return f"{path} is protected" if path and is_protected(path, root, cwd, extras) else None
    if tool == "Bash" and isinstance(command, str):
        for pattern, what in FORBIDDEN_SHELL:
            if pattern.search(command):
                return f"{what} needs a person's go-ahead"
        if shell_pattern(extras).search(command) and WRITES.search(command):
            return "this command could change a protected file"
    return None


def main() -> int:
    agent = sys.argv[1] if len(sys.argv) > 1 else "codex"
    try:
        event = json.load(sys.stdin)
        tool = str(event.get("tool_name", ""))
        tool_input = event.get("tool_input") or {}
        if not isinstance(tool_input, dict):
            tool_input = {}
        cwd = str(event.get("cwd") or os.getcwd())
    except (ValueError, AttributeError):
        print("guard_protected: could not read the hook input; refusing to be safe", file=sys.stderr)
        return 2
    reason = reason_for(tool, tool_input, repo_root(cwd), cwd)
    if reason is None:
        return 0
    message = f"Guarded: {reason}."
    if "protected" in reason:
        message += (" Agents propose changes to instruction files and merge gates as a diff;"
                    " a person approves each one.")
    if agent == "claude":
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": message,
        }}))
        return 0
    print(message, file=sys.stderr)
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # noqa: BLE001 — fail closed on anything unexpected
        print(f"guard_protected: {e!r}; refusing to be safe", file=sys.stderr)
        sys.exit(2)
