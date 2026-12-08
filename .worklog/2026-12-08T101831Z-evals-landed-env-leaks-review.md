**Their words:**

(none since the last entry)

**What I did:**

- The reader-limit fix check found nothing open. Its notes:
  1. Echo pairs before a redirecting part still read.
  2. Any `<` or `>` outside the one `2>&1` drops the call, not only file redirects.
- Committed the evals patch and the reader limit as `a69d842` (`./test` and `git commit` exit 0) and pushed. CI's `ci` (48037619354) and `check` (48037619486) both succeeded.
- Applied the finishing session's `.env` leaks patch (sha 8f82801c…, clean on `a69d842`). `./test` passed and `./check` has no FAIL. I started my landing reviewer, pointed at regressions from main near every cutoff, the subfolder walk's cost and the regex escaping; it is still running.
- The finishing session said it ran `./test` in this checkout by mistake while my env-leaks tree was staged. It changed no files. I told it the commit hook runs `./test` again, so the stamp will be mine.

**Files changed:** `a69d842` (`evals/`, tests, `DECISIONS.md`). Uncommitted: the `.env` leaks patch.

**Where it stands:** waiting for the `.env` leaks reviewer; then hand-lines round 2.
