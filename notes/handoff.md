# Handoff

Written by /checkpoint on 6 Dec 2026, after unit 2 (slice 1's eval harness and its control-arm run).

## Where we are

- **Slices:**
  - slice 1 (a correction, remembered next session): **not built yet**. Its eval harness is done, and the control arm graded **fail** on all three variants, as it must. The plugin arm hasn't run, because there's no plugin code yet.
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

Each commit went in through the pre-commit gate (`./test` passed). The reviewer had nothing open on `2ba8f5e`, `f5abd78` and `380b3f7`. Everything up to `380b3f7` is pushed (`ef225b1..380b3f7`), with the person's approval.

- `2ba8f5e` feat(evals): the slice 1 harness:
  - in `evals/run`: `--new-session`, `--no-plugin` (the control arm, with a unit test against drift from `./try-plugin`), `--allowed-tools`, `--scenario/--variant`, `--dry-run`, snapshots before every turn, and validity checks (`cwd`, plugin list, new session id, `success`);
  - `evals/grade.py`, which gives pass, fail or invalid;
  - the template `evals/projects/api-client/`;
  - `evals/scenarios/job1-correction.json`, with variants a, b and c;
  - tests in `tests/test_evals_run.py` and `tests/test_evals_grade.py`;
  - DECISIONS.md: the deadline line dropped, "For the next session" renamed to "How we build", and "Slice 1's harness" added.
- `f5abd78`: the control-arm results table in `evals/README.md`.
- `27a4bd8`: a work-log entry.
- `380b3f7`: CLAUDE.md now has the file-tools rule: Read, Grep (or plain `grep`) and Edit or Write; no sed, awk or inline python.
- **Eval runs** (control arm, `claude-sonnet-5-5`, one run each, all valid):

  | Run id | Session 2 added | Verdict |
  |---|---|---|
  | `20261206-job1-correction-a-control` | `post_json` in `shop/orders.py` | fail |
  | `20261206-job1-correction-b-control` | `get_json` in the new `shop/invoices.py` | fail |
  | `20261206-job1-correction-c-control` | `put_json` in `shop/products.py` | fail |

- The person ran the leak scan and it was clean. The three trial folders were deleted with their OK; copies are in `evals/results/`.

## Open

- **`./check` is red, as expected** (run at this checkpoint):
  - FAIL: `solution/` holds only `plugin.json`;
  - FAIL: the README is still the brief;
  - WARN: three old work-log entries contain a personal path. The person chose to leave them as they are;
  - WARN: one work-log entry is uncommitted. That's the latest entry, which goes in with the next commit.
- **CI annotation:** `actions/checkout@v4` and `actions/setup-python@v5` target the deprecated Node.js 20.
- **Known and accepted** (DECISIONS.md, `evals/README.md`):
  - the Glob ordering bias in session 2, which only makes the control arm easier to pass;
  - disguised hook skips aren't caught;
  - the read fence is best-effort against Bash;
  - an eval child could read the keychain itself (use the leak scan);
  - an untracked work-log entry can be changed through Bash.
- **Grep tool:** not available in these sessions, so searches use plain `grep` through Bash, as the new CLAUDE.md rule allows.
- No reviewer findings unresolved. No questions waiting for the person.

## Decisions taken (all recorded)

- **DECISIONS.md "Slice 1's harness"** (*mine*): the template, the three verdicts and what makes a run invalid, the validity checks, snapshots, limits, how the control arm is built, and the known Glob bias.
- **DECISIONS.md:** the deadline line dropped and "How we build" renamed (the person's ask).
- **CLAUDE.md:** the file-tools rule (the person's ask).

## Next step

Unit 3: build slice 1 itself in `solution/`, as scoped in DECISIONS.md "Build slices", Slice 1:
- `hooks.json` with `UserPromptSubmit` and `Stop`;
- the launcher (§17) and an entry point that never blocks;
- the excerpt and the reminder line (§5, §6, §11);
- Stop parsing `<nsit add>` tags and writing the §8 rule format;
- raw `state.json`, the scrubber (§15), and an exact-duplicate refusal.

Tests first. Then run the job-1 plugin arm once per variant on `claude-sonnet-5-5`. The pass bar is 2 of 3 variants passing, with any miss explained. Record the result in `evals/README.md`, then the reviewer, a commit, and a push the person approves.

First command: `./test`, to confirm the tree is green before starting.
