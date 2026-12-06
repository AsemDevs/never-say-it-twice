# Handoff

Written by /checkpoint on 6 Dec 2026, after the ruff and file-tools-guard units.

## Where we are

- **Slices:**
  - **Slice 1 (a correction, remembered next session): done.** No eval runs since the last checkpoint. Latest graded results, `claude-sonnet-5-5`, one run each:
    - plugin arm: **pass** on a, b and c (`20261206T131158Z`, `…131230Z`, `…131309Z`);
    - control rerun: **fail** on a, b and c (`20261206T131411Z`, `…131433Z`, `…131454Z`).
- **Next-slice candidate:** none yet. The six-job eval set hasn't been built or run.
- **Finishing:** unchanged since the last checkpoint.
  - README: still the brief.
  - `/simplify` pass: not started.
  - Demo video: not started.
  - `./check` clean: no.
  - `check.yml` on push: not yet, so it still runs only on `workflow_dispatch`.
  - Haiku check: not started.
  - Extensions: picked after the six jobs.
  - Owner name: done.
- **Deadline:** Wed 9 Dec 2026, 09:00 CET. It is for planning and order only: all six jobs ship, complete and done right (the person's call, DECISIONS "Build slices").

## Done since the last checkpoint, with proof

Every commit went through the pre-commit gate with `./test` passing, and was pushed with the person's approval. CI passed all 3 jobs (ubuntu-latest, macos-latest, ubuntu-22.04 with Python 3.8) on each full sha. Escapes: 0 in every unit.

- **`7eeebce` feat(dev): file-tools guard.** `.claude/hooks/file_tools_guard.py`, a PreToolUse hook on Bash.
  - It denies `sed`/`awk`, `python3 -c`, python fed on stdin, `perl -e`/`-p`/`-i` and shell variables.
  - It matches command position only, and it fails open (the person's call).
  - The deny fired live mid-session.
  - Reviewer: 3 rounds, 2 fix rounds.
- **`7f79493` build: ruff 0.17.6.**
  - `ruff.toml`: `required-version`, py38, line length 120, `force-exclude`. `evals/run` is in; `evals/projects` and Markdown are excluded from formatting.
  - CI installs ruff with astral's pinned standalone installer.
  - Reviewer: 2 rounds, 1 fix round.
- **`134c870` style: ruff format.** Pure formatter output, AST-identical. Listed in `.git-blame-ignore-revs`. Reviewer: 1 round.
- **`3317bb2` style: style and type fixes, no behaviour change.**
  - Ruff is clean, and pyright 1.1.414 is down from 19 errors to 0.
  - Per-line `noqa`s, each with its reason: BLE001 ×6, TRY004 ×1.
  - The held-out prompts' AST is identical.
  - `./test` now runs `ruff format --check` and `ruff check`.
  - Reviewer: 2 rounds, 1 fix round.
- **`761fb48` docs:**
  - the checkpoint skill proposes standing instructions as CLAUDE.md lines;
  - two rules merged into existing CLAUDE.md lines: ask before any eval run (Evals), and the full sha for `gh` (Commits).
  
  Reviewer: 2 rounds, 1 fix round.
- **Eval runs:** none. Only `evals/run --dry-run` twice (plugin and control arms of job 1 variant a); it bills nothing and starts nothing.

## Open

- One work-log entry is uncommitted; it goes in with this checkpoint.
- **Pyright** isn't a gate (it needs Node), and it never sees `evals/run`, which has no `.py` suffix.
- **Still open from before:**
  - DECISIONS' Unknowns row on whether a scoped rule loads before a new file is written;
  - the CI annotation that `actions/checkout@v4` and `actions/setup-python@v5` target the deprecated Node.js 20.
- **Slips this session:**
  - Before the guard existed, I used `sed`, `awk`, `cat`, a shell variable and `echo $?` in read-only planning commands.
  - After it, the guard denied one `echo $?`. Nothing was changed by any of them.
- No reviewer findings are unresolved. No questions are waiting for the person.

### Proposed CLAUDE.md lines

The person approves these before they go in.

1. **Merge into "Errors surface":** "Errors surface: no `|| true`, no swallowed exceptions, no blanket lint ignores (a ruff finding is fixed, or silenced on its own line with the reason; a pyright error left in place is reported with why). The exceptions are the plugin's documented exit-0 step-aside (DECISIONS §17) and the file-tools guard, which fails open with a line on stderr (DECISIONS, Repo setup)."
   - Source: the person's "no blanket ignores, if you leave a pyright error tell me why" and "file_tools_guard should fail open".

## Decisions taken (all recorded)

- DECISIONS "Repo setup":
  - **File-tools guard:** existence and fail-open are the person's; the matching and scope are mine.
  - **Ruff:** the version, py38, three commits and no blanket ignores are the person's; the rest is mine. That covers the pin, the installer, the rules, line length, scope, staged gates, the per-line silences and pyright not being a gate.
- DECISIONS "Build slices", **Order, not scope** (the person's call, after this checkpoint): all six jobs ship; job 6 and the secrets gate first, the evals pick the rest; never shrink scope alone, say what more time is needed. It replaces the "ask what to cut" rule and the eval set's 4-hour timebox.
- No `blame.ignoreRevsFile` in `./setup`: `git blame` can fail on older checkouts without the file. The file's own header says how to use it locally.

## Next step

Build the six-job eval set, so the evals pick slice 2. First check the plan in DECISIONS ("The six jobs at a glance" and "Build slices"), then propose it to the person before building. Ask before any eval run.

First command: `./test`, to confirm the tree is green.
