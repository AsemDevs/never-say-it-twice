**Their words:**

(none since the last entry)

**What I did:**

- The reviewer of the job 3 eval unit reported one bug and three notes.
  - The bug: the `scope` grader's `project.md` check also read the plugin's pointer lines. Those list a task rule's cue words, so a correct d run could score fail.
- I fixed the bug: only `project.md`'s own rules are searched now. I added a regression test.
- I took all three notes:
  - failed Edit calls no longer count as file changes for e;
  - e's allowlist adds `python3 -c`, `git status` and `git diff`;
  - the template's README no longer names `exporting.py`.
- I updated `evals/README.md` and DECISIONS §1 to match. I ran the pinned formatter on the grader.
- `./test` passed (exit 0). I started one fix-check reviewer on these fixes only. It is still running; I have no result yet.

**Files changed:** `evals/grade.py`, `tests/test_evals_grade_job3.py`, `evals/scenarios/job3-moment.json`, `evals/projects/ledger/README.md`, `evals/README.md`, `DECISIONS.md`

**Where it stands:** fix round 1 of the job 3 eval unit, waiting for the fix check. Then job 4's patch, then the word-list unit, then the runs.
