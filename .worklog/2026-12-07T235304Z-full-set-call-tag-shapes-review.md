**Their words:**

the full set no longer waits for the anchor ask. tell the job 4 session to start it once the reader widening is on main. if the anchor ask lands later it lands with its own job 2 runs

**What I did:**

- The docs reviewer reported nothing open; I committed the docs unit as `cdb0c4b` (`./test` and `git commit` exit 0) and pushed. CI's `ci` (47948182487) and `check` (47948182183) both succeeded.
- Passed the person's call to the job 4 session. Recorded it in DECISIONS and the spec's "The full set again" item, in the tag-shapes unit's tree.
- Applied the finishing session's Haiku tag-shapes patch (sha cdc13551…, clean). `./test` passed and `./check` has no FAIL. I started a reviewer on it; it is still running.
- The job 4 session sent the reader-widening patch (sha 37b493ad…, on `cdb0c4b`; `lessons.py` and its tests only). It's queued after tag-shapes. That session says its person told it to hold the full set until both the anchor ask and the reader widening are on main, so it is asking its person before starting.

**Files changed:** `cdb0c4b` (`DECISIONS.md`, `notes/spec.md`). Uncommitted: the tag-shapes patch plus my two doc lines.

**Where it stands:** waiting for the tag-shapes reviewer; then the reader widening; then I send the job 4 session the sha.
