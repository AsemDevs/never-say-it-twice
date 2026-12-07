# Job 4 as a patch: a piped call needs a success line

**Their words:**

> yes, a piped call needs a clear success line. cover the common runners, not only python: jest, vitest, mocha, go test, cargo.

**What I did:**
- In the scratch clone, tests first (seen failing), made a call cut with `| tail -N` count as worked only when the kept lines show a clear success line and no error line. It covers unittest, pytest, jest, vitest, mocha, go test and cargo. A call showing neither teaches nothing.
- Added the same runners' failure lines, plus TypeScript's `error TS…` and Gradle's `BUILD FAILED`. Dropped `| head`, which keeps the wrong end of the output.
- `./test` in the clone passed all seven checks. The count of recorded test runs the plugin reads is unchanged: 27 of 30.
- Rewrote the patch in the trials folder. Started a fresh stand-in reviewer for the fourth fix check, bugs and bypasses only; it hasn't reported yet.
- Updated the state file and its copy.
- Earlier this turn the Stop hook asked for `./test` in the main checkout. I didn't run it there and said why: my only changes there are work-log entries, and the rest belongs to the other session.

**Files changed:** none in the repo (this entry only). In the scratch folder: the clone (`lessons.py`, the lessons tests), `job4-state.md` and a patch copy. In the trials folder: `job4-failures/job4-learn-from-failures.patch` and `job4-failures/job4-state.md`.

**Where it stands:** not finished. Waiting on the fourth fix check. Then the scored job 4 rerun, the README and the fresh-clone proof.
