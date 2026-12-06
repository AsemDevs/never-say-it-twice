# Reviewed-tree check: lock built, one question on session-start clear

**Their words:**

> go with A, local, stdlib, fails safe. test two reviewers starting in the same message and one running past 30 minutes. not B, i don't want another unknown. not C, a rule in prose is what this check replaces. one commit, the refactor only exists for this feature. name the refactor parts in the commit body

**What I did:**

- I built option A in `review_marker.py`:
  - an `fcntl.flock` on a file in the git folder around start, stop and clear;
  - any other mark, whatever its age, flags both reviews as overlapped;
  - expiry only frees edits;
  - a stuck mark refuses stamps until session start;
  - a start whose git call fails still leaves a mark.
- I added tests for:
  - two starts held at the lock together;
  - a review past 30 minutes;
  - a stuck mark;
  - a failing start.
- I updated DECISIONS, and `./test` passed.
- Reviewer round 3 (a fresh agent) confirmed the design is built as described and that the lock test proves the start lock. It found 1 bypass and 4 nits:
  - the bypass: a second session's startup clear deletes a live review's mark, so a review started after it isn't flagged and can stamp on the other's verdict until that one stops;
  - nit: reviewers without an agent id shared one mark;
  - nit: no test covered the stop and clear locks;
  - nit: a failed start read as a damaged mark;
  - nit: the bare tuple from `read_mark`.
- I fixed the 4 nits:
  - a unique mark name when there's no id;
  - lock tests for stop and clear;
  - a failed start's mark names the git failure;
  - a named record type.
- `./test` passed. I didn't run another reviewer yet.
- The bypass changes the person's design (what session start clears), so I asked instead of choosing.

**Files changed:** .claude/hooks/review_marker.py, tests/test_dev_hooks.py, DECISIONS.md (plus the rest of the uncommitted reviewed-tree check).

**Where it stands:** waiting for the person's call on the session-start clear. DECISIONS still needs the nit fixes and that call recorded, then a fresh reviewer, the commit, and the push question.
