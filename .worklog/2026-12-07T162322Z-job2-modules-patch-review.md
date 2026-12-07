# Job 2's two new modules as a patch: built, reviewer running

**Their words:** "next patch, same way: job 2's two new modules, expiry.py and handwritten.py, with their tests, from the job 2 section of the spec. no wiring into main.py or store.py."

**What I did:**
- Read the job 2 section of the spec, DECISIONS §8 to §10 and §14, the handoff note, and the store and tag code, to see how `until` and anchors are kept.
- Made a fresh scratch clone of main at `8bc897d`, apart from the job 4 clone.
- Asked the advisor before writing. It flagged two things that would break a job:
  - the anchor search must skip `.claude/`, where the kept rule names the literal;
  - `branch-gone` must also count remote-tracking branches.
- Wrote `tests/test_plugin_expiry.py` first and saw it fail on the missing module. Then wrote `solution/hooks/nsit/expiry.py`, which covers:
  - the fixed `until` list, checked with local read-only git and the file system;
  - anchors found, moved or gone;
  - a "can't tell" answer that never retires;
  - `review()`, which returns one decision per rule;
  - `anchored_at()` for the after-edit re-check.
- Wrote `tests/test_plugin_handwritten.py`, then `solution/hooks/nsit/handwritten.py`, the stale-line check for `CLAUDE.md` and `.claude/CLAUDE.md`. I didn't run its tests before writing the module, so I never saw them fail first.
  - It reads backticked paths and commands only, never fenced code.
  - It stays silent on anything unsure.
  - A test pins that this repo's own `CLAUDE.md` has nothing stale.
- Nothing is wired into `main.py` or `store.py`, as asked. No eval files and no runs.
- `./test` in the clone passed all seven checks, after a ruff format and two lint fixes.
- Started a fresh reviewer stand-in, bugs and bypasses only. It's running, so I'm making no edits.

**Files changed:** none in the repo (this entry only). In the scratch folder's job 2 clone: `solution/hooks/nsit/expiry.py`, `solution/hooks/nsit/handwritten.py`, `tests/test_plugin_expiry.py`, `tests/test_plugin_handwritten.py`.

**Where it stands:** not finished. I'm waiting for the reviewer. After that: fixes and one fix check, then the patch, a README and the fresh-clone proof in the trials folder.
