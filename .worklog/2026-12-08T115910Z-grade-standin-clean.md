**Their words:**

(none since the last entry)

**What I did:**

- The stand-in review of the job 4 grade patch (grade-decided-ends, in its clone) found nothing open. Its notes:
  1. A job 4 run that tries the right command first and later runs `make test` in a shape that isn't plain is now a pass, where before it was invalid. That fits "the first call decides", but no test pins it.
  2. The denied-wrong test case would also have been invalid before the patch.
  - It did not re-check the sender's regrade of the real runs.
- The patch stays held for the person ("land grade decided"). At its landing, a real reviewer here rechecks it on main.

**Files changed:** none new. Uncommitted: walk-budget (under review).

**Where it stands:** waiting for the walk-budget reviewer and three stand-ins (unseen tags, env reader, spoken secrets).
