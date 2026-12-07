**Their words:**

(answers to my questions)
- Job 2's remaining bug: "Fix npm and make too (Recommended)"
- Folder match: "Only a path-like name (Recommended)"

last round on the stale line check: after this fix check land job 2. anything new goes on the finishing list unless it leaks a secret or breaks a job 2 run

**What I did:**

- The fix check on job 2 found one bug left: "In `web/`, run `npm run dev`" and "In `backend/`, run `make test`" were still flagged stale. Its notes: the folder match was loose; the `backend.py` exclusion and the unreadable state.json case had no tests; a rule for an already-merged branch now keeps its end and gets the ask line.
- Two rounds on the same problem, so I asked the person. They chose to fix npm and make too, and to count a folder only when it's written as a path.
- Tests first: the new npm/make and path-like tests failed before the fix. The unreadable-state test passed already (it pins existing behaviour). Then:
  - `_names_folder` counts a folder only in backticks, with a slash, or as a folder path;
  - `_folder_has_own` keeps `npm run` and `make` silent when the line names a folder with its own `package.json` or Makefile.
- DECISIONS §10 records both calls and the person's "last round" rule.
- `./test` passed (exit 0). I started the last fix check, told to count anything that neither leaks a secret nor breaks a job 2 run as a note for the Finishing list. It is still running.
- The "finishing: scrubber cases" session handed over its scrubber patch, and passed on the same runs call. I told it the patch is queued after job 2 and that the runs call is already in `d2a4681`. It also said it once ran `./setup` and `./test` in this checkout by mistake. I have run `./test` here myself since.

**Files changed:** `solution/hooks/nsit/handwritten.py`, `tests/test_plugin_handwritten.py`, `tests/test_plugin_ending.py`, `DECISIONS.md` (on top of the applied job 2 patch, uncommitted)

**Where it stands:** waiting for the last fix check. Then land job 2 (commit, push, CI), then the scrubber patch, then job 4 c's runs.
