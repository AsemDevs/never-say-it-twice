**Their words:**

new call on runs: while building, one control then one plugin run per variant. the full three and three set runs once at the end on final code, for all six jobs.

**What I did:**

- The reviewer on the job 3 docs unit reported nothing open and recorded its own verdict. It said it checked every cited run's grade file and found that each row matches.
- I committed it as `72e3a38` (`./test` and `git commit` exit 0) and pushed. CI's `check` (47888023070) and `ci` (47888023112) both succeeded.
- I told the job 4 session my reviewer had reported, so it can start job 2's fix check, and asked it to tell me when that reports. It had passed on the same runs call from its person.
- I recorded the person's runs call as a docs unit:
  - DECISIONS: "Runs while building", with job 3's runs counted as its building runs. *Mine*: the Haiku run per variant still goes with the building runs, and the final set has one too.
  - spec: job 2's and job 5's "3 + 3 runs" items now say one control then one plugin run per variant, and Finishing gets the full set, once, on the final code.
- `./test` passed (exit 0). No reviewer started yet: the job 4 session's fix check goes first, so our marks don't collide.

**Files changed:** `DECISIONS.md`, `notes/spec.md`

**Where it stands:** waiting for the job 4 session's fix check to report. Then one reviewer on this unit, commit and push, then the job 2 modules patch.
