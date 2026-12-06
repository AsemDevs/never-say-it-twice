# Handoff

Written by /checkpoint on 6 Dec 2026, after the session that switched the plan to vertical slices.

## Where we are

- **Slices:** none built yet. Slice 1 is defined (DECISIONS.md, "Build slices"): a correction remembered in a fresh second session. Its eval harness comes first.
- **Next-slice candidate:** none yet. The six-job eval set hasn't been built or run.
- **Finishing:**
  - README: still the brief;
  - `/simplify` pass: not started;
  - demo video: not started;
  - `./check` clean: no (see Open);
  - separate Haiku check: not started;
  - extensions: the person picks them once the six jobs are done;
  - owner name: done.
- `solution/` holds only `.claude-plugin/plugin.json`. Deadline: Wed 9 Dec 2026, 09:00 CET. It is for scoping only: if something won't fit, stop and ask the person what to cut.

## Done since the last checkpoint, with proof

Each commit went in through the pre-commit gate (`./test` passed) after the `reviewer` agent had nothing open.

- **Fresh-session checks:**
  - the reviewer's guard refused `echo guard-probe`;
  - `/checkpoint` refused Claude's call;
  - `git push --dry-run` and `git -C <repo> push --dry-run` both prompted in auto mode, which the person confirmed (probe 6 passed).
- `a3d8f0c`: previous checkpoint's work-log entry. Pushed with the person's OK. The first CI run on it: all three `test` jobs green; both `check` jobs red only for the expected reasons.
- `977a65a`: probe 6 and the first CI run recorded in `evals/README.md` and the handoff.
- `ef225b1`: DECISIONS.md "Build slices" replaces the layered build order. CLAUDE.md now has every unit end with a push the person approves. The `/checkpoint` skill reports slices, grades and Finishing. Pushed.
- `be5fb95`: two CLAUDE.md rules. The deadline is only for scoping (stop and ask what to cut), and the repo is written as if it were already public (no home-folder paths, other names, other projects or cost figures). DECISIONS.md was made to match (timebox: stop and ask; extensions: the person picks). **Not pushed**, as the person asked.

Eval runs: none since the last checkpoint. Only the two earlier Haiku smoke runs exist (`20261205T233434Z-smoke`, `20261205T235518Z-smoke`, both valid). There's no `grade.json` yet.

## Open

- **`be5fb95` and this checkpoint commit are local.** They go out with the next unit's push, which the person approves.
- **`./check` is red, as expected:**
  - README is still the brief, and `solution/` holds only `plugin.json`;
  - WARN: three old work-log entries contain a personal path;
  - `claude plugin validate` warns about a missing LICENSE.
  The person chose to leave the old entries as they are, including one with cost figures.
- **Work-log slip:** the entry `2026-12-06T011045Z-rules-committed.md` says `ef225b1`'s follow-ups are local. Wrong: `ef225b1` was pushed, and only `be5fb95` is local. The guard blocks edits to existing entries, so the correction is in this checkpoint's entry.
- **CI annotation:** `actions/checkout@v4` and `actions/setup-python@v5` target the deprecated Node.js 20.
- **Known and accepted** (DECISIONS.md "Repo setup", `evals/README.md`):
  - disguised hook skips aren't caught;
  - the read fence is best-effort against Bash;
  - an eval child could read the keychain itself (use the leak scan);
  - an untracked work-log entry can be changed through Bash.
- No reviewer findings unresolved.

## Decisions taken (all recorded)

- **DECISIONS.md "Build slices"**, split into agreed and *mine*:
  - vertical slices, slice 1's scope and what's left out;
  - known gaps until SessionStart;
  - pass bar: 2 of 3 variants with the plugin, and every variant fails in the control arm;
  - job 6 and the secrets gate first and never cut;
  - fake secrets built at runtime only;
  - a 4-hour timebox for the eval set: stop and ask if it won't fit.
- **DECISIONS.md Unknowns:** does a scoped rule load before Claude creates a new matching file? Slice 1 tests it.
- **CLAUDE.md working rules:**
  - every unit ends with a push the person approves;
  - the deadline is only for scoping;
  - the public-repo writing rule.

## Next step

Unit 2, slice 1's eval harness:
- in `evals/run`: `--new-session` (a fresh session in the same trial folder, with the same-session check reset) and `--no-plugin` (the control arm: the same flags as `try-plugin` without `--plugin-dir`, and a unit test that guards against drift);
- `--allowed-tools`, taken from the scenario file;
- scenario files in `evals/scenarios/`;
- `evals/grade.py`: deterministic, with snapshots of the trial taken at each session start so it can diff what session 2 changed;
- the template `evals/projects/api-client/`, where existing code uses the "wrong" helper, so the correction can't be guessed;
- the job-1 scenario, 3 variants: session 2 edits an existing file in one variant and creates a new one in another.

Then run the control arm once on `claude-sonnet-5-5`: every variant must fail. Record the harness in `evals/README.md`. Tests go first in `tests/test_evals_run.py`.

First command: `./test`, to confirm the tree is green before starting.
