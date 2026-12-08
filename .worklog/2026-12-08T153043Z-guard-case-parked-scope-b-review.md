# Guard case parked; scope b in review; box 1 queued

**Their words:** none since the last entry.

**What I did:**
- The `reviewer`'s landing review of guard case found both listed cases fixed. But it found one regression from main, by reading: the narrower `_JOINED` keeps guards joined by "and", "then", "/" or "plus" (e.g. `Bash(npm publish *), and Bash(yarn publish *)`) as one guard that blocks nothing. The twice ask then never fires, so job 5's guard step fails. It also left three notes for the list.
- On the finishing session's person's call (one review; anything found and it stays a known limit), guard case is parked. I took it out and sent the findings to the finishing session, noting that the guard-forms note-3 cases now need writing into the known-limits list.
- I applied the scope b fix (wide-scope-task.diff) and `./test` passed all seven checks. I started the `reviewer` on its landing review.
- The finishing session sent spec box 1, box-words (sha256 f30bea43…, matches), on 3cfe8ce. It's queued after the python check.

**Files changed:** the scope-b patch staged, uncommitted (DECISIONS.md, nominate.py, tests/test_plugin_wide_scope.py); this entry.

**Where it stands:** waiting for the scope-b review. Queue: reminder r2, README pass, single-file ask, python check, box 1, more boxes.
