# Handoff

Written by /checkpoint on 6 Dec 2026, after the repo setup session. Edited by hand later that day for the switch to vertical slices.

## Where we are

Repo setup is **done**. The plugin hasn't started. On 6 Dec the layered build order below became a backlog: we now build vertical slices, and after slice 1 the evals pick the order (DECISIONS.md, "Build slices"). The old table, kept for reference:

| Step | State |
|---|---|
| 1. Shared core (sh launcher, store, scrubber, caps/dedupe) | not started |
| 2. Stop hook | not started |
| 3. UserPromptSubmit | not started |
| 4. SessionStart | not started |
| 5. PreToolUse guard | not started |
| 6. PostToolUse / PostToolUseFailure | not started |
| 7. Finishing (README, `/simplify` pass, demo video, `./check` clean, separate Haiku check) | not started (owner name already done) |

`solution/` still holds only `plugin.json`. Deadline: Wed 9 Dec 2026, 09:00 CET.

## Done since the last checkpoint, with proof

Each commit went in through the pre-commit gate (`./test` passed) after the `reviewer` agent had nothing open. The one exception is `82fd89e`, committed before its re-review; that re-review ran on `82fd89e` plus `abba515` together.

- `73cc1ed` commit gate: `.githooks/` (pre-commit, commit-msg), `./setup`, `./test`, worklog_guard, untested_stop, read fence, push asks. **Proof:** a fresh clone refused a failing test, a non-conventional message, a work-log block edit and a changed old entry, and accepted a good commit.
- `633f88f` `reviewer` (Opus, Bash guard) and `researcher` (Sonnet) agents. **Proof:** the reviewer's guard refused one of its own commands (probe 5).
- `643a551` eval runner `evals/run` and keyhelper.
- `7857d2d` CI: separate `test` and `check` jobs, Ubuntu, macOS and Python 3.8. First run on the push of `a3d8f0c` (6 Dec): all three `test` jobs green; both `check` jobs red only for the expected reasons below.
- `98f820f` `/checkpoint`. **Proof:** Claude Code refused when Claude tried to call it.
- Fresh-session checks (6 Dec), with the person watching: pushed with their OK; probe 6 passed (push and `git -C` push both prompted in auto mode, the person confirmed); the reviewer's guard refused `echo guard-probe`; `/checkpoint` refused Claude's call.
- `82fd89e`, `abba515` docs: rules in CLAUDE.md, harness notes and probe results in `evals/README.md`, Repo setup decisions in DECISIONS.md, owner name set.

Eval runs (both harness smoke runs, not scenario runs):
- `20261205T233434Z-smoke`: claude-haiku-5-5, valid.
- `20261205T235518Z-smoke`: claude-haiku-5-5, valid. The reworked runner: both turns billed through apiKeyHelper, same session. Leak scan clean.

## Open

- **CI annotation:** `actions/checkout@v4` and `actions/setup-python@v5` target the deprecated Node.js 20 (forced onto 24 for now).
- **`./check` is red, as expected:**
  - README is still the brief, and `solution/` holds only `plugin.json` (Finishing, and the slices);
  - WARN: three old work-log entries contain a shared-folder path, which can't be edited;
  - `claude plugin validate` warns about a missing LICENSE (directory check only, it doesn't fail).
- **Known and accepted (recorded in DECISIONS.md "Repo setup" or `evals/README.md`):**
  - disguised hook skips (`git -c`, `GIT_CONFIG_*`, aliases) aren't caught; merge, cherry-pick and reset aren't allowed, so they prompt;
  - the read fence is best-effort against Bash;
  - an eval child could read the keychain itself (use the leak scan);
  - an untracked work-log entry can still be changed through Bash.
- No reviewer findings unresolved.

## Decisions taken (all recorded)

- **In DECISIONS.md "Repo setup":**
  - commit gate, with no extra hook-skip guard;
  - permission-only read fence;
  - one fixed eval model `claude-sonnet-5-5`;
  - Haiku only for smoke tests and the separate pre-hand-in check;
  - no code-improver agent, with the `/simplify` pass in Finishing.
- **In DECISIONS.md "Build slices"** (6 Dec): vertical slices, slice 1 = one correction remembered end to end, then the evals pick the order; pass bar, slice-1 scope and known gaps marked *mine*.
- **Working rules in CLAUDE.md:**
  - commit per unit, after `./test` and the reviewer, then a push the person approves (6 Dec);
  - Edit/Write only;
  - never `cd`, `git -C` only for other folders;
  - eval children only in throwaway projects under the shared trials folder.

## Next step

Slice 1's eval-harness unit (DECISIONS.md, "Build slices"):
- in `evals/run`: `--new-session` and `--no-plugin`;
- scenario files;
- `evals/grade.py`;
- the api-client template;
- the job-1 scenario.
Then run its control arm once: it must fail.

First command: `./test`, to confirm the tree is green before starting.
