**Their words:**

(none since the last entry)

**What I did:**

- The Stop hook asked for `./test`. I declined in this checkout, because a run there would stamp the slice 3 session's tree, and showed the clone's passing run instead.
- The review stand-in reported one bug, reproduced through the hooks harness: a git user name that isn't valid UTF-8 (a Latin-1 `José`) made the shared git helper raise, and the Stop hook kept no rule. Its notes:
  - outside a repo, the global name is used;
  - the tests' isolation needs git 2.32 or later;
  - the same crash could hit job 2's other git calls.
- Fix round 1, test first. A Latin-1 name test failed with the reviewer's error. The fix: the shared helper now replaces bytes that aren't UTF-8 (`errors="replace"`), which covers job 2's calls too.
- The `UserName` tests now also point `HOME` and `XDG_CONFIG_HOME` at a temp folder.
- Recorded in DECISIONS §6 that the global name is used outside a repo (*mine*), and the decode fix.
- The clone's `./test` passed all seven checks.
- Started a fresh fix-check stand-in on the fixes only. It is still running.

**Files changed:** this entry only, in this checkout. In the scratch clone: `expiry.py`, `test_plugin_expiry.py`, `DECISIONS.md`.

**Where it stands:** waiting for the fix check. This is the unit's one fix round: a new bug there means I stop and report.
