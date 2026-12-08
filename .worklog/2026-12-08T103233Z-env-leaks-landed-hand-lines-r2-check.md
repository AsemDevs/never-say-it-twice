**Their words:**

(none since the last entry)

**What I did:**

- The `.env` leaks reviewer found nothing open: by reading, every value main drops is still dropped. Its notes:
  1. A speed bound might be under 7×. I timed it at 0.22 s against 3.5 s, about 15×, so I left it.
  2. The subfolder walk runs in every hook with no deadline.
  3. A token-only URL user part gives no value; main misses it too.
- Committed `.env` leaks as `1182cc6` (`./test` and `git commit` exit 0) and pushed. CI's `ci` (48040068355) and `check` (48040068195) both succeeded.
- Applied hand-lines round 2 (sha 3261adc7…, clean on `1182cc6`). `./test` passed. I started its fix check, its last round on that session's person's terms; it is still running.
- The job 4 session reported Haiku smoke runs of job 1 with the stop-ask patch, never scored:
  - every run kept its rule on the first try;
  - no ask fired;
  - behaviour passed in a, b, c and f; e missed on recall in session 2.
  - The broken-tag ask wasn't exercised.

**Files changed:** `1182cc6` (`scrub.py`, its tests, `DECISIONS.md`, `README.md`). Uncommitted: hand-lines round 2.

**Where it stands:** waiting for the hand-lines fix check. Queue: stale-half-lines, then the stop-ask patch (review and hold).
