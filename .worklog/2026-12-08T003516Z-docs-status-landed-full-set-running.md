**Their words:**

(none since the last entry)

**What I did:**

- The docs-status reviewer reported nothing open and recorded its verdict. It checked every built and not-built claim against the code. Its one note: extension 3's planned `check=` notice would reuse job 5's blocking `check=` attribute.
- I committed the docs unit as `d7df21f` (`./test` and `git commit` exit 0) and pushed. CI's `ci` (47954486386) and `check` (47954486414) both succeeded.
- The job 4 session says the full set is running on `5b5008d` from a fresh clone, on Sonnet: job 3 scope c and d 6 times each, every other variant 3 times, then one Haiku smoke run per variant, reported apart. It never started on `dbf8c7e`.

**Files changed:** `d7df21f` (`DECISIONS.md`, `notes/spec.md`).

**Where it stands:** the queue of patches has landed; the full set is running in the job 4 session. Waiting on the person for the interactive run.
