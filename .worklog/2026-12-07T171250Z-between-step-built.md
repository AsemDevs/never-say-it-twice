**Their words:**

> yes reset between sessions, and build it so job 2 can use it too, the other session was about to build its own. yes task wording, one rerun of d.

**What I did:**

- I graded d's plugin arm before this message (logged then).
- I told the job 4 session I'm building the `between` step, so it doesn't build its own. It sent the formats job 2's scenarios need, and I confirmed them as they are.
- I built the step in the eval harness:
  - a variant's `between` list of ops, each run after session N: `restore`, `delete_line`, `replace` across a folder, `move_line`;
  - checked before the run. No op may touch `.claude/`, a `CLAUDE.md`, `.env` or `.git`, directly or through a link;
  - an op that changes nothing raises, so the run is invalid;
  - the trial is snapshotted as `sessionN-end` before the ops. The `scope` grader now reads session 1's work from there.
- `job3-scope.json`'s a to c restore `books/` after session 1. d is unchanged: its control failed, and the person asked for one rerun of d's plugin arm only.
- Tests: unit tests for the checks and each op, plus two end-to-end runs with the fake `claude`.
- Docs: `evals/README.md` (how it works), DECISIONS (the person's call), and the spec's job 2 checklist.
- `./test` passed (exit 0). I started one reviewer. It is still running; I have no result yet.
- The task-wording change waits until this unit is reviewed and committed, since no edits happen while a reviewer runs.

**Files changed:** `evals/run`, `evals/grade.py`, `evals/scenarios/job3-scope.json`, `tests/test_evals_run.py`, `evals/README.md`, `DECISIONS.md`, `notes/spec.md`

**Where it stands:** waiting for the reviewer. Then I commit and push, and send the sha to the job 4 session. Next come the a to c controls, the task wording, and one rerun of d's plugin arm.
