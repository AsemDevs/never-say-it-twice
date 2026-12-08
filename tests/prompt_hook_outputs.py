"""The prompt hook's output for every prompt the repo holds, for the bar of `/nsit-rules`
(tests/test_plugin_rules_view.py): every prompt other than that command stays byte for byte as it was before it.

Each prompt goes through UserPromptSubmit in process, in an empty project and in one with kept rules (one of each
kind: a folder rule with an end, a guarded rule, a task rule, a lesson, and a retired rule). What Claude would see
(stdout) and the saved note, without its date, are hashed per prompt.

`python3 tests/prompt_hook_outputs.py record` writes tests/fixtures/prompt_hook_main.json. It is run on main's tree
without the command's hook change, so the test compares with main's hook, not with itself.
"""

import contextlib
import hashlib
import io
import json
import os
import shutil
import sys
import tempfile
from unittest import mock

import plugin_support  # noqa: F401  (puts solution/hooks on sys.path)
import test_plugin_lasts_blind as blind
import test_plugin_nominate_scenarios as scenarios
from nsit import main

FIXTURE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "prompt_hook_main.json")

# Lines that only look like the command, so the bar covers them too
NEAR_MISSES = [
    "/never-say-it-twice:nsit-rulesx",
    "/nsit-rulesx",
    "/nsit-rules-all never use npm",
    " /nsit-rules",
    " /never-say-it-twice:nsit-rules",
    "/NSIT-RULES",
    "/Never-Say-It-Twice:nsit-rules",
    "/never-say-it-twice: nsit-rules",
    "/never-say-it-twice:rules",
    "/never-say-it-twice:rules yes",
    "/never-say-it-twice:remember never use npm here",
    "/rules",
    "/rules\nnsit allow r2",
    "nsit-rules",
    "please run /nsit-rules, and never use npm here",
    "never-say-it-twice:nsit-rules never use npm",
    # only a space, a tab or a line break ends the command: Claude Code was probed with a space only
    "/nsit-rules nsit allow r2",
    "/nsit-rules never use npm here",
    "/nsit-rules\x85yes",
    "/nsit-rules\x1fyes",
]

# The kept rules of the second project, in the store's own format
KEPT = {
    ".claude/rules/nsit/books-billing.md": (
        '---\npaths:\n  - "books/billing/**"\n---\n# books-billing\n'
        "Applies when working on files matching `books/billing/**`. Kept by never-say-it-twice.\n\n"
        "- In books/billing, round money only through importer.wire.to_minor(), never with round().\n"
        "  why: round() does banker's rounding · said: \"No, don't round() there, use to_minor() until the decimal "
        'rewrite lands." (Dana Reyes, 2026-12-05) · until: the decimal rewrite lands\n  <!-- nsit:r1 -->\n'
    ),
    ".claude/rules/nsit/project.md": (
        "# Project\nApplies everywhere in this project. Kept by never-say-it-twice.\n\n"
        "Some rules apply only to some files. Before changing, creating, searching or running anything for those "
        "files, read the rule file named:\n* `.claude/rules/nsit/books-billing.md`, for files matching "
        "`books/billing/**`\n\nSome rules apply to a kind of work wherever it happens. Before doing that kind of "
        "work, read the rule in the file named:\n* `.claude/never-say-it-twice/tasks.md`, rule r3: before work on "
        "export, csv, dump rows\n\n- Never edit tools/check_ledger.py by hand.\n  why: the auditors sign off on that "
        'exact file · said: "Leave tools/check_ledger.py alone, never edit it by hand." (Dana Reyes, 2026-12-06)\n'
        "  <!-- nsit:r2 -->\n\n- Run the tests with `python3 -m unittest`, not `pytest`.\n  why: pytest is not "
        "installed · learned from a failure: `pytest` failed, `python3 -m unittest` worked (2026-12-07)\n"
        "  <!-- nsit:r4 -->\n"
    ),
    ".claude/never-say-it-twice/tasks.md": (
        "# Task rules\nEach applies to the kind of work its cue words name, or at the moment it names, in any "
        "folder. Kept by never-say-it-twice.\n\n- Whenever you write an export, go through exporting.write_rows().\n"
        '  why: it masks customer emails · said: "Whenever you write an export, go through write_rows()." '
        "(Dana Reyes, 2026-12-07)\n  applies when: export, csv, dump rows\n  <!-- nsit:r3 -->\n"
    ),
    ".claude/never-say-it-twice/retired.md": (
        "# Retired rules\nRules that ended, with why and when. Nothing here is loaded or enforced. Kept by "
        "never-say-it-twice.\n\n- Use the /legacy/ledger/ path for every ledger call.\n  why: the new service was "
        'not live · said: "Use /legacy/ledger/ until new-ledger is merged." (Dana Reyes, 2026-12-04)\n'
        "  retired: 2026-12-06 · was in .claude/rules/nsit/project.md · because: branch `new-ledger` is merged into "
        "main\n  <!-- nsit:r0 -->\n"
    ),
    ".claude/never-say-it-twice/state.json": json.dumps(
        {
            "next_id": 5,
            "rules": {
                "r1": {"file": ".claude/rules/nsit/books-billing.md", "scope": ["books/billing/**"], "added": "2026-12-05",
                       "until": "the decimal rewrite lands", "anchor": "books/importer/wire.py::to_minor",
                       "guard": None, "task": None, "moment": None},
                "r2": {"file": ".claude/rules/nsit/project.md", "scope": ["*"], "added": "2026-12-06", "until": None,
                       "anchor": None, "guard": "Edit(tools/check_ledger.py/**)", "task": None, "moment": None},
                "r3": {"file": ".claude/never-say-it-twice/tasks.md", "scope": ["*"], "added": "2026-12-07",
                       "until": None, "anchor": None, "guard": None, "task": ["export", "csv", "dump rows"],
                       "moment": None},
                "r4": {"file": ".claude/rules/nsit/project.md", "scope": ["*"], "added": "2026-12-07", "until": None,
                       "anchor": None, "guard": "Bash(pytest*)", "task": None, "moment": None,
                       "lesson": {"failed": "pytest", "worked": "python3 -m unittest"}},
            },
            "version": 1,
        },
        indent=2,
    ),
}  # fmt: skip


def prompts():
    """Every prompt the repo holds: each eval scenario's, the blind sets', and the near misses above, once each."""
    found = [text for _, text in scenarios.prompts()]
    for texts in blind.SETS.values():
        found += texts
    return list(dict.fromkeys(found + NEAR_MISSES))


def seed(root):
    for rel, text in KEPT.items():
        path = os.path.join(root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)


def prompt_hook(root, data, text):
    """(stdout, note without its date) of UserPromptSubmit for `text`, run in process."""
    payload = {
        "session_id": "s1",
        "prompt_id": "p1",
        "prompt": text,
        "cwd": root,
        "hook_event_name": "UserPromptSubmit",
    }
    out = io.BytesIO()
    stdout = io.TextIOWrapper(out)
    with contextlib.ExitStack() as stack:
        stack.enter_context(
            mock.patch.object(main.sys, "stdin", io.TextIOWrapper(io.BytesIO(json.dumps(payload).encode())))
        )
        stack.enter_context(mock.patch.object(main.sys, "stdout", stdout))
        stack.enter_context(mock.patch.object(main, "log", lambda event, message: None))
        stack.enter_context(mock.patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": root, "CLAUDE_PLUGIN_DATA": data}))
        main.main(["nsit", "UserPromptSubmit"])
        stdout.flush()
    note_path = os.path.join(data, "sessions", "s1.json")
    with open(note_path, encoding="utf-8") as f:
        note = json.load(f)
    os.remove(note_path)
    note.pop("date", None)
    return out.getvalue().decode("utf-8"), note


def outputs():
    """{digest of (project, prompt): digest of (stdout, note)} for every prompt, in both projects."""
    tmp = tempfile.mkdtemp(prefix="nsit-prompt-bar-")
    try:
        result = {}
        for kind in ("empty", "kept"):
            root, data = os.path.join(tmp, kind), os.path.join(tmp, kind + "-data")
            os.makedirs(root)
            os.makedirs(data)
            if kind == "kept":
                seed(root)
            for text in prompts():
                stdout, note = prompt_hook(root, data, text)
                key = hashlib.sha256(f"{kind}\n{text}".encode()).hexdigest()[:16]
                seen = json.dumps([stdout, note], sort_keys=True)
                result[key] = hashlib.sha256(seen.encode()).hexdigest()[:16]
        return result
    finally:
        shutil.rmtree(tmp)


if __name__ == "__main__":
    if sys.argv[1:] != ["record"]:
        sys.exit("usage: python3 tests/prompt_hook_outputs.py record")
    os.makedirs(os.path.dirname(FIXTURE), exist_ok=True)
    with open(FIXTURE, "w", encoding="utf-8") as f:
        json.dump(outputs(), f, indent=0, sort_keys=True)
        f.write("\n")
    print(f"recorded {FIXTURE}")
