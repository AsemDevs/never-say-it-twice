**Their words:**

> yes stash, only the code and DECISIONS. keep the worklog out of it so the checkpoint commits it

**What I did:**

- I stashed only the stopped scrubber work, as `stash@{0}`, "scrubber v2, stopped after two rounds (rebuild narrow, a-d)": `solution/hooks/nsit/scrub.py`, `tests/test_plugin_scrub.py`, `tests/test_plugin_hooks.py`, `tests/plugin_support.py`, `DECISIONS.md`.
- The work-log entries stay in the tree (one staged, the rest untracked), so the checkpoint can commit them.
- `./test` passed on the tree without the stash.

**Files changed:** none committed. The five files above went back to `732014c`'s version, and their changes are in the stash.

**Where it stands:** ready for the person's `/checkpoint` and `/clear`. In the stash's DECISIONS, the rebuild can reuse the §2 line and the dropped e run with Bash allowed. "Narrow, (a) to (d)" still has to be recorded in DECISIONS.
