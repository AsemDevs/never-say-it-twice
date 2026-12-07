**Their words:**

> build d and e, then yes job 3 runs

**What I did:**

- I found that job 3's a to c files weren't in the repo either: no `ledger` template, no `job3-scope.json`, no grader. They were staged in the trials folder from an earlier session's work, approved then. The runs need all five, so I built them all.
- I copied the staged `ledger` template in and added:
  - `books/exporting.py` (`write_rows`, which masks emails);
  - `tools/check_ledger.py`;
  - a two-test `tests/` folder, so e has a test command.
- I wrote `job3-scope.json` (a to d) and `job3-moment.json` (e). e's allowlist has the check, `python3 -m unittest`, and `cat`, `ls`, `head`, `tail`, `grep`, `wc`, per the person's call.
- I wrote two graders in `evals/grade.py`: `scope` for a to d and `moment` for e. Their tests are in a new file, so they don't collide with job 4's patch.
- Once, I ran a command with `cd` into the template, against the repo rule. I went straight back to the repo root and removed the `__pycache__` folders my first test run made there.
- While building, I found that the plugin's word list nominates only a's correction of job 3's five. b, c, d and e's corrections would get no reminder. I pinned that in the nominate scenario test and recorded it as open for the person. I did not change the word list.
- The job 4 session reported its patch final on `8bc897d` and asked for a reviewer on its last fix and its rebase merges. I told it I'd land it right after this unit.
- `./test` passed (exit 0). I started one reviewer on this unit. It is still running; I have no result yet.
- I didn't start any runs: the nomination gap is the person's call first.

**Files changed:** `evals/grade.py`, `evals/README.md`, `evals/projects/ledger/` (new), `evals/scenarios/job3-scope.json` (new), `evals/scenarios/job3-moment.json` (new), `tests/test_evals_grade_job3.py` (new), `tests/test_plugin_nominate_scenarios.py`, `DECISIONS.md`, `notes/spec.md`

**Where it stands:** waiting for the reviewer on the job 3 eval unit. Then job 4's patch lands as its own unit. The job 3 runs are waiting on the person's call about the nomination gap.
