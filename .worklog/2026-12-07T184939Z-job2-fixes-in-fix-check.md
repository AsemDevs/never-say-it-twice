**Their words:**

yes A. bug 2: keep moved, but do not flag a path when the same line names the folder the file is in, like backend/ in your example. fix here

**What I did:**

- Bug 1, "yes A": a `branch-merged:` rule never ends on its own. When the branch looks merged, the check returns "ask", and session start shows the ask line. I changed `_branch` in `expiry.py` and its docstring. Tests first: four "met" expectations became "ask", and I added three never-retired cases (a stacked branch updated by a merge, a base outside main and master, main fast-forwarded through a catch-up merge). Seven tests failed before the fix and pass after.
- Bug 2: a missing file found elsewhere still counts as moved, unless the same line names the folder that holds it (`backend`, `backend/`, `./backend`). `handwritten.py` gained `_names_folder` and passes each span's line through. Tests first: three new cases failed before and pass after.
- The review's notes:
  - the end ask now needs a kept rule in `state.json`, not just the file (`_has_rules` in `main.py`, with a test);
  - a file found elsewhere whose path the scrubber would change isn't named (with a test);
  - HEAD as a merge target is unchanged, since a merge now only brings an ask.
- DECISIONS: §9 gets the "yes A" call, §10 the bug 2 call and my two note fixes.
- `./test` passed (exit 0). I started one fix check. It is still running; I have no result yet.

**Files changed:** `solution/hooks/nsit/expiry.py`, `solution/hooks/nsit/handwritten.py`, `solution/hooks/nsit/main.py`, `tests/test_plugin_expiry.py`, `tests/test_plugin_handwritten.py`, `tests/test_plugin_ending.py`, `DECISIONS.md` (on top of the applied job 2 patch, all uncommitted)

**Where it stands:** waiting for the fix check. Then commit and push job 2, then job 4 c's runs.
