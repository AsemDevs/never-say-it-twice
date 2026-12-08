**Their words:**

yes both reviewer lines. get ci green first, before any other landing. the wide scope patch from job 4 lands after your review, like the cue stems. scope c and d need no call from me, the fixes are in work

**What I did:**

- The narrowed verb-list reviewer reported nothing open. Its notes:
  1. Its path and file-name patterns also match code words (`try/except`, `console.log`), so some how-tos read as forbidding again.
  2. A how-to naming a file forbids, which also turns off lesson pairing for that turn.
- I committed the verb list locally (`./test` and `git commit` exit 0), not yet pushed, so CI runs on the speed fix on top of it.
- Raised the scrubber's speed bound from 2.0 to 3.5 s (5× its local 0.71 s), with a comment. `./test` passed. I started a reviewer on it; it is still running.
- The finishing session asked me to hold the no-add-tag patch for a wider version. The job 4 session sent the wide-scope ask (sha 0ac0d661…), which its person approved for me to review and land.
- Took the person's calls:
  - both reviewer lines, after CI is green;
  - CI green before any other landing;
  - the wide-scope ask lands after my review;
  - scope c and d need no call from them.
- Told both sessions.

**Files changed:** local commit: the narrowed verb list (`nominate.py`, its tests, `DECISIONS.md`). Uncommitted: `tests/test_plugin_scrub.py`.

**Where it stands:** waiting for the speed-fix reviewer; then push both and get CI green. Queue: the reviewer lines, the cue stems, the wide-scope ask; the no-add tag on hold for its wider version.
