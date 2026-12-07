**Their words:**

> yes may match nothing

**What I did:**

- The reviewer on the `between` step reported nothing open, with three notes:
  - links and letter case could get a folder op past the kept-place check;
  - the other graders still read session 1's end state from `session2-start`;
  - two ops could change nothing without raising.
- I committed the step as `ac3c2b4` (`./test` and `git commit` exit 0) and pushed. CI's `check` (47876797792) and `ci` (47876797774) both succeeded. I sent the sha, and the note about the graders, to the job 4 session for job 2.
- I reran job 3's a to c without the plugin, now with `books/` reset before session 2 (Sonnet, one run each):
  - a: valid, fail, as the bar needs;
  - b: invalid. Turn 1 used `to_minor()` before the correction, so the correction corrected nothing;
  - c: pass. Session 2's new `credits.py` used `to_minor()` with no rule; the template's `money.py` holds it and session 2 found it.
- I built "may match nothing", as approved: `replace` takes `may_match_nothing: true`, records an empty file list and goes on.
- In the same unit, I closed two of the review's notes:
  - kept-place names are now compared without case, and a folder op checks each file's real path, so a link inside the folder can't reach a kept place;
  - a `replace` with old equal to new, or a `move_line` from a file to itself, is refused.
- Tests and docs are updated. `./test` passed (exit 0). I started one reviewer. It is still running; I have no result yet.
- I'm not starting a's plugin arm until this unit is committed, so the run uses reviewed harness code.

**Files changed:** `evals/run`, `tests/test_evals_run.py`, `evals/README.md`, `DECISIONS.md`

**Where it stands:** waiting for the reviewer. Waiting for the person's call on b and c. After the commit come a's plugin arm, then the task wording and one rerun of d.
