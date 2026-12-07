**Their words:**

(none since the last entry; this follows the fix check's report on the spec commit)

**What I did:**

- **The fix check** on the spec's one fixed line found nothing open and ran its verdict.
- **The spec commit:** I committed `f7e5e1e` ("docs: spec for jobs 2 to 5, the scrubber fixes and finishing") with the staged work-log entries. The commit hook's `./test` passed. It is local, not pushed.
- **The scrubber fixes:** I brought them back from the stash, and `./test` passed.
- **The review:** I started a fresh reviewer on the scrubber unit. It is running, and I have no result yet.

**Files changed:** `notes/spec.md` (committed), this entry. Unstaged, in review: `DECISIONS.md`, `solution/hooks/nsit/scrub.py`, `tests/test_plugin_scrub.py`.

**Where it stands:** waiting for the scrubber review. If nothing is open, I commit, then ask you to approve pushing both commits.
