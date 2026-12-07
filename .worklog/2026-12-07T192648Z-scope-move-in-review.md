**Their words:**

yes scope move

**What I did:**

- I checked the scope-move patch's sha256 against the one the job 4 session sent, and read its README. I applied it with `git apply --3way` (clean). It touches `store.py`, `main.py`, `expiry.py`, `DECISIONS.md` and a new `tests/test_plugin_scope_move.py`.
- `./test` passed (exit 0). I started one reviewer. It is still running; I have no result yet.

**Files changed:** `DECISIONS.md`, `solution/hooks/nsit/expiry.py`, `solution/hooks/nsit/main.py`, `solution/hooks/nsit/store.py`, `tests/test_plugin_scope_move.py` (from the patch, uncommitted)

**Where it stands:** waiting for the reviewer. Then commit and push (that push also runs `ci` on `75f1a19`'s tree), then the README docs unit.
