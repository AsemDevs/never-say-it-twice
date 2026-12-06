"""PreToolUse guard on Bash for the reviewer subagent: read-only commands and the repo's checks only.
One simple command per call. Words are checked after shell quote removal (shlex), so quoting
tricks like "-de""lete" or --out""put don't slip past."""

import json
import re
import shlex
import sys

# EXACT: the whole command. PREFIXES: the first words; more words may follow.
EXACT = {
    ("./test",),
    ("./check",),
    ("python3", "-m", "unittest", "discover", "-s", "tests", "-q"),
    # the reviewer's "nothing open" for the commit gate (review_marker.py); it writes only in the git folder
    ("python3", ".claude/hooks/review_marker.py", "verdict"),
}
PREFIXES = [
    ("git", "diff"),
    ("git", "log"),
    ("git", "show"),
    ("git", "status"),
    ("git", "blame"),
    ("git", "ls-files"),
    ("git", "rev-parse"),
    ("claude", "plugin", "validate"),
    ("ls",),
    ("cat",),
    ("head",),
    ("tail",),
    ("wc",),
    ("grep",),
]
META = re.compile(r"[;&|<>`\n]|\$\(")
# options that write files or run programs, in any allowed command
BAD_WORD = re.compile(r"^(--output|--ext-diff|--textconv|--open-files-in-pager|-O)")


def decide(command):
    cmd = command.strip()
    if META.search(cmd):
        return "Reviewer: one plain command per call; no ; & | < > ` $( in it."
    try:
        words = shlex.split(cmd)
    except ValueError as e:
        return f"Reviewer: can't parse the command ({e})."
    if not words:
        return "Reviewer: empty command."
    allowed = tuple(words) in EXACT or any(tuple(words[: len(p)]) == p for p in PREFIXES)
    if not allowed:
        return (
            "Reviewer is read-only. Allowed: ./test, ./check, git diff/log/show/status/blame/ls-files/"
            "rev-parse, claude plugin validate, ls/cat/head/tail/wc/grep, "
            "python3 -m unittest discover -s tests -q and python3 .claude/hooks/review_marker.py verdict. "
            "Use Read/Grep/Glob for the rest."
        )
    bad = [w for w in words[1:] if BAD_WORD.match(w)]
    if bad:
        return f"Reviewer: option not allowed (writes files or runs programs): {bad[0]}"
    return None


def main():
    try:
        data = json.load(sys.stdin)
        reason = decide((data.get("tool_input") or {}).get("command", ""))
    except Exception as e:  # noqa: BLE001  fails closed by design: any error denies, and says why
        reason = f"reviewer_bash_guard failed ({type(e).__name__}: {e}); denied to be safe."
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
