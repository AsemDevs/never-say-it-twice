# Branch-merged unit: review found 1 bypass and 1 bug; fixed; fix check running

**Their words:** none since the last entry.

**What I did:**
- **The general-purpose reviewer reported 1 bypass, 1 bug and 3 notes,** reproduced on real git repos:
  - **the bypass:** the proof search left out `*/new-orders` as the branch's own remote copies. That glob also matched a teammate's `origin/alice/new-orders`, so a branch with no commits of its own got proof and would retire when alice's branch merged;
  - **the bug:** a rule written as `branch-merged:origin/feat` never left out its own tracked ref, so it could never end;
  - **the notes:** a catch-up merge counted as the branch's own work; two harness steps could quietly do the wrong thing (checking out a folder name, merging a branch already in HEAD); the store didn't check the record itself.
- **Fixed all five test-first:**
  - the proof search now names the branch's own refs exactly, and leaves every other ref out by name on stdin;
  - a proof commit can't be a merge;
  - checkout verifies a branch and passes `--`, and a merge that moves nothing raises;
  - the store checks the record.
- `./test` in the clone: all seven checks pass. DECISIONS §9 updated.
- **Started a fresh general-purpose agent for the one fix check.** It is still running.

**Files changed:** this entry in the repo. In the third scratch clone: `expiry.py`, `store.py`, the runner, DECISIONS and two test files.

**Where it stands:** waiting on the fix check.
