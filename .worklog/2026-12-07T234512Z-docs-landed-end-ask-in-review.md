**Their words:**

no scope c ask and no scope d ask for now. the d ask keys on words from our own scenario, and c and d swing on unchanged code. the full set runs them 6 times each, then i decide

**What I did:**

- The README fix check reported nothing open and recorded its verdict. Its notes are small edge cases in the backstop list: a guarded-rule repeat is told back in an unflagged turn, a refused guard tag is told back when no add tag is present, and a restated rule's guard ask replaces the plain ask.
- I committed the calls docs unit as `58e72d8` (`./test` and `git commit` exit 0) and pushed. CI's `ci` (47946859137) and `check` (47946859056) both succeeded.
- I applied the end-ask patch (sha 9ec1985d…, clean). `./test` passed and `./check` has no FAIL. I started a reviewer on it; it is still running.
- I passed the person's call to the job 4 session (scope c and d run 6 times each in the full set) and the job 5 session (no scope c or d ask for now). It goes into DECISIONS in the next docs commit, since no edits happen while a reviewer runs.

**Files changed:** `58e72d8` (`README.md`, `DECISIONS.md`, `notes/spec.md`). Uncommitted: the end-ask patch (`main.py`, `nominate.py`, `tests/test_plugin_end_ask.py`).

**Where it stands:** waiting for the end-ask reviewer.
