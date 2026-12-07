**Their words:**

(none since the last entry)

**What I did:**

- The round 3 fix check found one more shape: `git show v1.0:src/a.py` before a flagged `src/a.py`, where the accept rewrote the historical reference. Its note was `./test*.sh` before `./test`. It also confirmed that every span job 2 flags stands alone at its backticked spot.
- Following the person's last-round call, I didn't chase the shape. I replaced the edge regex with the person's rule: an edit happens only when the stale span is on its line exactly once (`_alone`).
  - `from_stale` raises no edit proposal otherwise, and job 2's session-start line still names the line as stale.
  - `_apply` re-checks at accept time and closes with nothing edited.
- Tests: all four shapes (which failed first) and a line that gained a second copy while pending. `./test` passed and `./check` has no FAIL.
- I started one fix check on this change only; it is still running.

**Files changed:** uncommitted: job 5 (33 files), my conflict resolution, `solution/hooks/nsit/proposals.py`, `tests/test_plugin_proposals.py`.

**Where it stands:** waiting for the fix check.
