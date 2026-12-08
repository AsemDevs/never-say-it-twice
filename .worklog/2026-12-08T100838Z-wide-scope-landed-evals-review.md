**Their words:**

(none since the last entry)

**What I did:**

- The wide-scope fix check found nothing open. Its notes:
  1. A guard written in answer to the no-guard ask in the same reply can still carry a wide glob onto the narrowed rule.
  2. The touched list has no lock between parallel hooks.
  3. `apart` isn't carried over by the replace.
- Committed the wide-scope ask as `85bc9ae` (`./test` and `git commit` exit 0) and pushed. CI's `ci` (48035879334) and `check` (48035879496) both succeeded.
- Applied the job 4 evals patch (sha 720bfead…, clean). I added the reader known limit to DECISIONS §12 item 11, as the person confirmed. `./test` passed and `./check` has no FAIL. I started a reviewer; it is still running.
- Two patches arrived:
  - hand-lines round 2 from the job 5 session (sha 3261adc7…), its last round, with root code files counted and the walk shared through `expiry.Files`;
  - `.env` leaks from the finishing session (sha 8f82801c…).
- I queued the `.env` leaks first, since it's secrets, and told both sessions.

**Files changed:** `85bc9ae` (`main.py`, `nominate.py`, `tests/test_plugin_wide_scope.py`, `DECISIONS.md`). Uncommitted: the evals patch and the reader-limit bullet.

**Where it stands:** waiting for the evals reviewer. Queue: `.env` leaks, hand-lines round 2; the widened tag unit comes later.
