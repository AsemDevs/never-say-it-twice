**Their words:**

> yes drop backslash fix

**What I did:**

- **The code:** I removed the Windows-path exception from `scrub.py` (`_path_folder`, `_ESCAPE_LETTERS`, `_uuid` and the early returns). The bare pass is back to what is committed. Only the secret-named anchor fix remains.
- **Tests:**
  - I removed the "Windows paths survive" test;
  - the escape test is now a guard: values between two backslashes or escapes stay dropped, with octal, NUL, `\s` and `\Q…\E` cases added;
  - a new accepted-cost test pins that a random-looking folder between two `\` is redacted, while an anchor's path keeps it whole.
- **DECISIONS §15:**
  - I removed (c2);
  - a new bullet records the Windows-path redaction as an accepted cost, with your call and why the fix failed;
  - the no-`reviewer.md`-line note now names both escapes.
- **An edit-tool quirk:** it turned `"` in a comment into a plain quote, so that comment uses `\x22` instead.
- `./test` passed.
- I started a fresh reviewer on this change. It is running, and I have no result yet.

**Files changed:** `solution/hooks/nsit/scrub.py`, `tests/test_plugin_scrub.py`, `DECISIONS.md` (unstaged, in review), this entry.

**Where it stands:** waiting for the reviewer. If nothing is open: commit, then ask you to approve pushing both commits.
