**Their words:** (none since the last entry)

**What I did:** The reviewer on the job 2 fixes reported nothing open, with three notes, all known-limits material. First, the shared `complete` flag lets an oversized file in an anchor's own dist/ make later anchors "unknown". Second, BUILD_DIRS differs from handwritten.py's list and is lowercase only. Third, a real top-level build/ or vendor/ with source now counts as gone, per the person's call. I committed it with the untracked work-log entries as ab933b1 (pre-commit `./test` passed) and pushed. CI `ci` and `check` both passed. I told the kept list session the sha. I applied the name-parts pin patch; `./test` passed. I started a fresh `reviewer`, still running, no result yet. The job 5 session sent the mentions-creds patch: the secret-mention check counts credentials. I took it as the "secret words patch" on the person's list and queued it.

**Files changed:** DECISIONS.md, solution/hooks/nsit/expiry.py, handwritten.py, main.py, store.py, five test files (in ab933b1); DECISIONS.md, notes/spec.md, tests/test_plugin_scrub.py (name-parts pin, applied, not yet committed).

**Where it stands:** not finished: waiting for the reviewer on the name-parts pin, then the rest of the queue.
