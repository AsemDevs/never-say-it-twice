"""Stop hook: if files outside .worklog/ changed since the last passing ./test, block once and say so."""

import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fingerprint

REASON = (
    "Files changed since the last passing ./test. Run ./test and show its output, "
    "or say plainly why you are not running it."
)


def has_changes(root):
    out = subprocess.run(
        ["git", "-C", root, "status", "--porcelain", "--", ".", ":(exclude).worklog"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    return bool(out.strip())


def tested(root):
    try:
        with open(fingerprint.stamp_path(root)) as f:
            return f.read().strip() == fingerprint.fingerprint(root)
    except FileNotFoundError:
        return False


def decide(data, root):
    if data.get("stop_hook_active"):
        return None
    if has_changes(root) and not tested(root):
        return REASON
    return None


def main():
    data = {}
    try:
        data = json.load(sys.stdin)
        root = os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd()
        reason = decide(data, root)
    except Exception as e:  # noqa: BLE001  a crashed Stop hook would fail open; block once and say why instead
        reason = (
            None
            if data.get("stop_hook_active")
            else (f"untested_stop could not check the tree ({type(e).__name__}: {e}). Run ./test and show its output.")
        )
    if reason:
        json.dump({"decision": "block", "reason": reason}, sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
