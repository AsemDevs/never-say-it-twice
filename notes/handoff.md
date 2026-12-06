# Handoff

Written by /checkpoint on 6 Dec 2026, after unit 5 (slice 1's eval and records).

## Where we are

- **Slices:**
  - **Slice 1 (a correction, remembered next session): done.** Its scenario passes, `./test` is green, and the reviewer has nothing open.
    - Latest graded results, `claude-sonnet-5-5`, one run each, all valid, leak scan clean:
      - plugin arm: **pass** on a, b and c;
      - control rerun on the same harness: **fail** on a, b and c.
- **Next-slice candidate:** none yet. The six-job eval set hasn't been built or run. DECISIONS "Build slices": after slice 1, the evals pick what comes next.
- **Finishing:**
  - README: still the brief.
  - `/simplify` pass: not started.
  - Demo video: not started.
  - `./check` clean: no. README.md is still the brief, and three old work-log entries hold a personal path, which the person chose to leave.
  - `check.yml` back on `push`/`pull_request`: not yet. It runs only on `workflow_dispatch` until `./check` is clean.
  - Separate Haiku check: not started.
  - Extensions: the person picks them once the six jobs are done.
  - Owner name: done.
- **Deadline:** Wed 9 Dec 2026, 09:00 CET. It is for scoping only: if something won't fit, stop and ask the person what to cut.

## Done since the last checkpoint, with proof

Each commit went through the pre-commit gate with `./test` passing, and was pushed with the person's approval. CI passed all 3 jobs on each full sha: ubuntu-22.04 with Python 3.8, macos-latest and ubuntu-latest.

- **`36d68d2` feat(evals): the runner's own leak scan, plus visibility of what the plugin did.**
  - The leak scan runs after every run, invalid and crashed ones too. It covers the run's results, its trial folder, the profile's `projects/` and, when present, `plugins/data/`.
  - A file holding the key, or a scan that can't run, makes the run invalid, naming each file.
  - The key goes from the helper into grep inside one `sh`, so the runner still never holds it.
  - `CLAUDE_CONFIG_DIR` must be an absolute path.
  - Also new: `--include-hook-events`, and per-turn copies of the plugin's prompt note in `notes/turnN.json`.
  - **Reviewer:** 3 rounds, 2 fix rounds. **Escapes:** 0.
- **`b7f8294` docs(evals):** the docs say only what the smoke run showed about rule loading. **Reviewer:** 2 rounds, 1 fix round. **Escapes:** 0, by the person's call.
- **`65da353` docs(evals):** the results rows and variant b's scope record. The `InstructionsLoaded` observer is removed, at the person's request. The README now says that Claude Code's six built-in plugins load in both arms. **Reviewer:** 2 rounds, 1 fix round. **Escapes:** 0.
- **Eval runs:**
  - `20261206T125725Z-job1-correction-a-plugin`: Haiku smoke run, graded `invalid` (smoke).
    - Seen: a note with a `prompt_id`, the reminder, rule r1 kept.
    - The rule's load in session 2 was seen in its profile transcript, as a `nested_memory` attachment after the first in-scope Read. The observer showed nothing.
  - Plugin arm, all `pass`: `20261206T131158Z-…-a-plugin`, `20261206T131230Z-…-b-plugin`, `20261206T131309Z-…-c-plugin`.
  - Control rerun, all `fail`: `20261206T131411Z-…-a-control`, `20261206T131433Z-…-b-control`, `20261206T131454Z-…-c-control`.
- **Cleanup:** the person's manual leak scan was clean. The trial folders and the plugin's session notes are deleted; `nsit.log` is kept.

## Open

- Two work-log entries are uncommitted; they go in with this checkpoint.
- **Variant b doesn't settle DECISIONS' Unknowns row** on whether a scoped rule loads before a new file is written: its first in-scope call was a Read of another file. The row stays open.
- **Behaviour seen in b and c:** Claude once tried to rewrite `shop/products.py` through a Bash `python3` heredoc. `dontAsk` denied it, and Claude used Edit instead.
- **CI annotation:** `actions/checkout@v4` and `actions/setup-python@v5` target the deprecated Node.js 20.
- **Known and accepted**, recorded in DECISIONS "Slice 1's build":
  - the scrubber's trade-off;
  - no lock on the store;
  - `store.py`'s copy of the grader's `paths:` parser;
  - a partial write after an `OSError`.
- **Known gaps**, recorded: an unwritable project, or an unset or relative `$CLAUDE_PLUGIN_DATA`, loses the rule.
- **The person's working instructions (6 Dec):**
  - ask before any eval run;
  - when checking CI, use the full sha from `git rev-parse HEAD`.
- **Slips this session:** `sed`, plus one inline `python3 -c`, used in read-only output pipelines, against CLAUDE.md. Nothing changed by them. Use Read and grep only.
- No reviewer findings are unresolved. No questions are waiting for the person.

## Decisions taken (all recorded)

- **DECISIONS "Slice 1's harness", "Seeing the plugin work, and the leak scan"**, *mine*, with the observer's removal as the person's call:
  - the hook-events flag;
  - the note copies;
  - the runner's leak scan.
- **evals/README.md:**
  - the leak scan (by the runner, and by hand as the backstop, now covering `plugins/data/`);
  - what the plugin did per turn;
  - the built-in plugins;
  - the results rows and the b record.

## Next step

Build the six-job eval set, so the evals pick slice 2. First check the plan for it in DECISIONS ("The six jobs at a glance" and "Build slices"), then propose it to the person before building.

First command: `./test`, to confirm the tree is green.
