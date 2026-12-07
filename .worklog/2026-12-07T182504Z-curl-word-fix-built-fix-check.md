**Their words:**

> yes curl word fix

**What I did:**

- Wrote the tests first in the clone:
  - partly quoted logins (`admin:"pw"`, `"$USER":pw`, `'admin':pw`);
  - `--token "$TOKEN"hunter2x9`;
  - `^`, backtick, `\` and CRLF continuations, and a value on the next line;
  - reference-only logins that must stay;
  - speed inputs.
- I changed three earlier rows: a quoted login or flag value now loses its quotes too. I saw 14 failures before the change.
- Changed `scrub.py`:
  - a curl login or secret flag value is read as one shell word, with its quoted and unquoted pieces joined, and goes whole unless every piece is a reference;
  - lines ending in `\`, `^` or a backtick join the next line into one command, and a command is read for curl logins when it holds `curl`.
- Updated DECISIONS §15 in the clone with the person's call. `./test` in the clone passed all seven checks.
- Started one fix-check stand-in on this fix only. It is still running; I have no result yet.

**Files changed:** this entry only, in this checkout. In the scratch clone: `solution/hooks/nsit/scrub.py`, `tests/test_plugin_scrub.py`, `DECISIONS.md`.

**Where it stands:** waiting for the fix check. If it finds another leak in this pass, that is the second failed fix round, and I stop and report.
