**Their words:**

(none since the last entry)

**What I did:**

- The README fix check reported nothing open. I committed the final set's per-job results as `f84760f` (`./test` and `git commit` exit 0) and pushed. CI's `ci` (47960204348) and `check` (47960204274) both succeeded.
- The fix check's notes found two causes that didn't match the run logs:
  1. In job 4 c run 3, session 1's sourcing call was refused by the permission list, not run.
  2. The invalid definition's first example didn't match a recorded reason.
- I confirmed from the moment e r2 log that the permission list refused session 1's check command. I corrected both sentences in a small follow-up unit. `./test` passed and `./check` has no FAIL. I started a reviewer on it; it is still running.

**Files changed:** `f84760f` (`README.md`). Uncommitted: `README.md` (two sentences).

**Where it stands:** waiting for this reviewer, the scrubber fix and the replace-form unit.
