**Their words:**

(none since the last entry)

**What I did:**

- The scope-move reviewer found 2 bugs, no bypass:
  - a folder anchor (`anchor="src/api"`) that moved turned the scope into the bare path `lib/api`, which loads for no file;
  - a glob under `.claude/` left the scope, because the file walk skips `.claude/`.
  - Its note: a same-depth namesake can still widen a scope to a whole folder when the old folder was deleted. That fits the patch's stated rename rule.
- First fix round, here, tests first (three tests failed before, pass after):
  - `moved_scope` keeps the scope when a covered glob's literal folder equals the old anchor path;
  - `_move_scope` keeps it when the new anchor path is a folder on disk;
  - a covered glob under `.claude/` never leaves.
- `./test` passed (exit 0). Pyright flagged `main.py:245`; it unpacks three values, matching `move_anchor`, so the warning is stale. I started one fix check. It is still running.

**Files changed:** `solution/hooks/nsit/store.py`, `tests/test_plugin_scope_move.py` (on top of the applied scope-move patch, uncommitted)

**Where it stands:** waiting for the fix check. Then commit and push scope-move, then record the person's scope call. Two questions to the person are still open (the brief-check reading, and when to land the `.env` patch).
