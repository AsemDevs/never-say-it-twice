# Job 2: d's grader reads `;` chains and its runs are regraded; b reworded; more runs started

**Their words:** "yes chains for d, and regrade its control runs with the same grader. yes b wording."

**What I did:**
- **d's grader:** the `stale_line` grader now reads `;` chains in order, as job 4's does. I wrote the test first and saw it fail.
- **Regraded all six of d's scored runs** with that grader:
  - control: 3 of 3 fail, each still running the stale `python3 tools/run_tests.py` first;
  - plugin: 3 of 3 pass. The two that were invalid went straight to `scripts/run_tests.py` inside a chain.
- **b's wording:** added "Write the full path in each call, no shared constant." to b's session 1 correction.
- **`./test` in the scratch clone:** all seven checks pass.
- **Started more runs** on `claude-sonnet-5-5`:
  - b's three control runs again, with the new wording;
  - the three plugin runs of a;
  - the three plugin runs of c.

**Files changed:** none in the repo (this entry only). In the scratch clone: `evals/grade.py`, `tests/test_evals_grade_job2.py`, `evals/scenarios/job2-expiry.json`.

**Where it stands:** not finished; waiting on the runs.
