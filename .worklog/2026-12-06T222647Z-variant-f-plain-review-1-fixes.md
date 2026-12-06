**Their words:**

(none since the last entry: this reply was started by the reviewer's report on the plain-rule f)

**What I did:**

- The reviewer reported, on the plain-rule version of f's grader, one bug and two bypasses, found by reading:
  1. bug: real transcripts write calls made together as separate events sharing a message id, each followed by its result. So the "answered before the next call" check never fired on real runs. It confirmed this on two saved runs;
  2. bypass: Claude could write a note into `.claude/rules/nsit/` itself in session 1, and it would pass as the plugin's;
  3. bypass: a Read in scope with other capitals passes as outside scope on the case-insensitive trials disk.
  It also listed four nits, recorded, not fixed: the in-context check is rebuilt inline instead of shared, `touched_path` and `project_path` overlap, "exact" in DECISIONS overclaims, and a kept rule that never says stdout or stderr isn't found.
- This is the first review of the design the person chose, so I fixed rather than stopped. I checked the transcript shape myself first (three Reads in one saved turn share one message id).
- Fixes, each with a regression test:
  1. `session_events` keeps each block's message id (`session_blocks` is now built on it, unchanged for other callers), and a call whose message holds more than one call isn't plain;
  2. any Edit or Write call of Claude's in session 1 on the plugin's own folders makes the run invalid;
  3. the scope test ignores case.
- Updated the README and DECISIONS. `./test` passed. Regraded the three saved e runs: identical. Started the reviewer again; it is still running.

**Files changed:** evals/grade.py, tests/test_evals_grade.py, evals/README.md, DECISIONS.md (uncommitted, with the earlier f files).

**Where it stands:** not finished: waiting for the reviewer.
