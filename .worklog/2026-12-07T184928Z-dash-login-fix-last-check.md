**Their words:**

> yes dash login fix. this is the last round on these passes: after its fix check anything new goes to known limits and you hand over. if this fix breaks something that worked, undo it and list the dash login instead

**What I did:**

- Before this, the Stop hook asked for `./test` again. I didn't run it in this checkout, for the same reason as before. Nothing in the clone had changed since its last passing run.
- Wrote the test first in the clone with the five leaking dash logins, and saw 5 failures.
- The fix: the curl login pass skips a word after a flag only when it looks like a flag (`-`, then letters, digits, `_` and `-`, up to a space, `=` or the end). Anything else is read as the login.
- `./test` in the clone passed all seven checks, including the earlier flag-after-flag and speed tests.
- I reran the last fix check's own probe scripts. All 37 leak cases still drop their value, and all 28 timing shapes stay linear (0.049 s at most at 200 KB). So far nothing that worked has broken.
- Added a DECISIONS §15 line in the clone with the person's calls.
- Started the last fix-check stand-in, on this fix only. It is still running; I have no result yet. Per the person's call: anything new it finds goes to known limits. If the fix broke something that worked, I undo it and list the dash login instead. Then I hand over.

**Files changed:** this entry only, in this checkout. In the scratch clone: `solution/hooks/nsit/scrub.py`, `tests/test_plugin_scrub.py`, `DECISIONS.md`.

**Where it stands:** waiting for the last fix check. Then the patch, its README, the fresh-clone proof and the hand-over. After that comes the `.env` unit.
