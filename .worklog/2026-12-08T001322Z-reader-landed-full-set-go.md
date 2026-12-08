**Their words:**

(none since the last entry)

**What I did:**

- The reader-widening reviewer reported nothing open and recorded its verdict. Its notes:
  1. Shape 4 without `2>&1`, with stderr output present, reads nothing: a missed read, never a wrong one.
  2. A version check before a rerun now pairs as a lesson instead of settling the failure.
  3. Two items numbered "11." in DECISIONS §12, a nit.
- I committed the reader widening as `dbf8c7e` (`./test` and `git commit` exit 0) and pushed. CI's `ci` (47951343372) and `check` (47951343965) both succeeded.
- I told the job 4 session it landed and that, per my person's call, the full set starts on `dbf8c7e` (scope c and d 6 times each, everything else 3).
- Applied the end-ask round 2 patch (sha b4f6d89c…, clean with `--3way`). `./test` passed and `./check` has no FAIL. I started a reviewer on it; on its session's terms, if this review finds a bug the anchor ask doesn't ship.

**Files changed:** `dbf8c7e` (`lessons.py`, its tests, DECISIONS §12). Uncommitted: the end-ask r2 patch.

**Where it stands:** the full set is the job 4 session's to start; waiting for the end-ask r2 reviewer.
