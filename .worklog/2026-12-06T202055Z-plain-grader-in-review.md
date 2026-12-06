**Their words:**

read notes/handoff.md and finish unit 1 with the small grader it describes. other commands like git status or ls are only listed, they don't make the run invalid, claude looking around before running the check is normal and that's not what we grade. round 4's two bugs should be gone by design, show me with a test for each. rerun the three saved runs through it and show me they still grade recall_miss, then review, commit, and ask me before pushing.

**What I did:**

- Read the handoff and checked the advisor's view on where the patterns live before changing anything.
- Replaced the `command` grader's shell splitting and `cd` tracking in `evals/grade.py` with a plain-call rule: a call decides only if it is words and single spaces (optional `cd <project root> && ` before, ` 2>&1 | tail -N` after) matching exactly one of the scenario's `right` and `wrong`. Any other call naming npm, quick-check or a folder change makes the run invalid with the call as the reason; anything else (git status, ls, cat) is only listed; no deciding call is invalid.
- Tightened the scenario's `right` and `wrong` to the plain commands.
- Rewrote the `Command` tests and added one test per round-4 bug (`test_round4_bug1_…`, five folder-change forms; `test_round4_bug2_…`, `&` in both orders). Both pass.
- Regraded the three saved `…1950*Z` runs: each is still `fail` with `recall_miss` true, no unclear call.
- Updated `evals/README.md` and DECISIONS ("Variant e, as built", and the person's "no new dev tooling" call).
- `./test` passed. Started the reviewer (round 5); it is still running as I write this.

**Files changed:** evals/grade.py, evals/scenarios/job1-recall.json, tests/test_evals_grade.py, evals/README.md, DECISIONS.md, plus the grade.json files in the three saved run folders (gitignored).

**Where it stands:** not finished: waiting for the reviewer's report, then commit, then ask the person before pushing.
