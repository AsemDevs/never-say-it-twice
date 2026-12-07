**Their words:**

> yes option A. after the hand-over your next unit is the .env values drop from the finishing list, exact match, built on top of this patch in the same clone

**What I did:**

- Wrote the tests first in the clone:
  - four new speed inputs (`curl` with glued `-u'`, `-u"`, `-u'a`, and repeated `'--token`); the speed test took 12.7 s before the fix;
  - one known-gap test that pins the six shapes the fix check found and you chose to list (each secret is still in the output).
- The fix: `_drop_logins` and `_drop_flag_values` read each word once, and skip a flag that starts inside a word already read.
- `./test` in the clone passed all seven checks.
- Listed the six shapes as known limits in the clone's README and DECISIONS §15, with your call, and as one item on the spec's Finishing list.
- Started one fix-check stand-in on the speed fix only. It is still running; I have no result yet.
- Noted the next unit: the `.env` values drop, exact match, built on this patch in the same clone, after the hand-over.

**Files changed:** this entry only, in this checkout. In the scratch clone: `solution/hooks/nsit/scrub.py`, `tests/test_plugin_scrub.py`, `README.md`, `DECISIONS.md`, `notes/spec.md`.

**Where it stands:** waiting for the fix check. Then the patch, its README, the fresh-clone proof, and the hand-over. After that comes the `.env` unit.
