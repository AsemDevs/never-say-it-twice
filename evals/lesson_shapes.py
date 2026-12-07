"""evals/lesson_shapes.py: how many Bash calls in recorded eval runs fit the shapes job 4's lessons read.

  python3 evals/lesson_shapes.py RESULTS_DIR [RESULTS_DIR ...]

Each run folder's `turn*.jsonl` transcripts are read; every Bash call is passed to `lessons.read_call` as the hooks
would pass it (a call that errored with no output, one that worked with its output). Prints the counts, for all
calls and for test runs (a call naming make, unittest, pytest, npm or tox), then every test run that fits no shape.
The person asked for this count before the shapes were reviewed (7 Dec), to show the plugin still learns from what
Claude really types.
"""

import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "solution", "hooks"))
from nsit import lessons

TEST_RUN = re.compile(r"\b(?:make|unittest|pytest|npm|tox)\b")
SKIPPED = []
# An error result for a call that never ran: refused by the permission settings or a hook
REFUSED = re.compile(r"permission|denied|not allowed|requires approval|blocked", re.IGNORECASE)


def text_of(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(c.get("text") or "" for c in content if isinstance(c, dict))
    return ""


def calls(path):
    """[(command, ok, output, ran)] for every Bash call in one transcript that has a result."""
    asked, done = {}, []
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            try:
                event = json.loads(line)
            except ValueError:
                SKIPPED.append(f"{path}:{n}")  # the runner's own lines between the events; counted, not read
                continue
            message = event.get("message") if isinstance(event, dict) else None
            content = message.get("content") if isinstance(message, dict) else None
            for block in content if isinstance(content, list) else []:
                if not isinstance(block, dict):
                    continue
                if block.get("type") == "tool_use" and block.get("name") == "Bash":
                    asked[block.get("id")] = (block.get("input") or {}).get("command") or ""
                elif block.get("type") == "tool_result" and block.get("tool_use_id") in asked:
                    ok, text = block.get("is_error") is not True, text_of(block.get("content"))
                    ran = ok or not REFUSED.search(text)
                    done.append((asked.pop(block["tool_use_id"]), ok, text if ok else "", ran))
    return done


def main(dirs):
    every, tests, misses, refused = [0, 0], [0, 0], [], 0
    for top in dirs:
        for path in sorted(glob.glob(os.path.join(top, "*", "turn*.jsonl"))):
            for command, ok, output, ran in calls(path):
                if not ran:
                    refused += 1
                    continue
                fits = bool(lessons.read_call(command, output, ok))
                every[0], every[1] = every[0] + 1, every[1] + fits
                if TEST_RUN.search(command):
                    tests[0], tests[1] = tests[0] + 1, tests[1] + fits
                    if not fits:
                        misses.append((os.path.basename(os.path.dirname(path)), command))
    print(f"lines that aren't JSON, skipped: {len(SKIPPED)}")
    print(f"Bash calls refused before they ran, left out: {refused}")
    print(f"all Bash calls that ran: {every[0]}, read: {every[1]}")
    print(f"test runs: {tests[0]}, read: {tests[1]}")
    for run, command in misses:
        print(f"  not read: {run}: {command!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
