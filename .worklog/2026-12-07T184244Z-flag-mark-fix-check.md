**Their words:**

> yes flag mark fix

**What I did:**

- Wrote the tests first in the clone:
  - the stand-in's four leak cases, plus curl's `-u --user admin:pw`;
  - its control, `--verbose --password …`;
  - two speed inputs (words starting with `-` that hold the next flag, and a long `--token --token …` chain).
- I saw 5 failures before the change; the control passed.
- The fix: in the flag pass and the curl login pass, when the text right after a flag starts with `-`, the loop moves on without reading a word or moving the "already read" mark.
- `./test` in the clone passed all seven checks.
- Started one fix-check stand-in on this fix only. It is still running; I have no result yet.

**Files changed:** this entry only, in this checkout. In the scratch clone: `solution/hooks/nsit/scrub.py`, `tests/test_plugin_scrub.py`.

**Where it stands:** waiting for the fix check. Then the patch, its README, the fresh-clone proof, and the hand-over. After that comes the `.env` unit.
