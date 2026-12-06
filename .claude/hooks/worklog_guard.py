"""PreToolUse guard for Edit/Write: the <work-log> block in CLAUDE.md and existing .worklog/ files
are never changed. New .worklog/ entries are fine. Fails closed: if it can't tell, it denies."""

import json
import os
import re
import sys

BLOCK = re.compile(r"<work-log>.*?</work-log>", re.DOTALL)


def block(text):
    m = BLOCK.search(text)
    return m.group(0) if m else None


def after_edit(current, tool, ti):
    if tool == "Write":
        return ti.get("content", "")
    edits = ti.get("edits") or [ti]  # MultiEdit carries a list
    text = current
    for e in edits:
        old, new = e.get("old_string", ""), e.get("new_string", "")
        if old not in text:
            return None  # can't simulate it exactly; the caller fails closed
        text = text.replace(old, new) if e.get("replace_all") else text.replace(old, new, 1)
    return text


def decide(data, root):
    tool = data.get("tool_name", "")
    ti = data.get("tool_input") or {}
    path = ti.get("file_path") or ""
    if not path:
        return None
    path = os.path.realpath(os.path.join(data.get("cwd") or root, path))
    root = os.path.realpath(root)
    # casefold: macOS file systems are case-insensitive, so claude.md is CLAUDE.md
    rel = os.path.relpath(path, root).casefold()

    if rel.startswith(".worklog" + os.sep) and os.path.exists(path):
        return "Existing .worklog/ files are never changed; add a new entry instead."
    if rel == "claude.md" and os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            current = f.read()
        new = after_edit(current, tool, ti)
        if new is None and block(current) is not None:
            return (
                "This edit to CLAUDE.md can't be matched exactly, so the <work-log> block can't be "
                "checked. Copy old_string exactly from the file, outside the block."
            )
        if new is not None and block(new) != block(current):
            return "The <work-log> block in CLAUDE.md is never changed. Edit only outside it."
    return None


def main():
    root = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    try:
        reason = decide(json.load(sys.stdin), root)
    except Exception as e:  # noqa: BLE001  fail closed, and say why
        reason = f"worklog_guard could not check this edit ({type(e).__name__}: {e}); denied to be safe."
    if reason:
        json.dump(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": reason,
                }
            },
            sys.stdout,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
