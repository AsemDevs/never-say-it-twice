**Their words:**

(none since the last entry)

**What I did:**

- The review stand-in on the .env leaks found two leaks, one over-redaction and three notes. It found nothing that main dropped and the change keeps.
  - **Leak:** a glued flag inside backticks or brackets kept the value.
  - **Leak:** a URL password in the query string (`?password=`, JDBC) was kept.
  - **Over-redaction:** everyday URL passwords (`pass`, `guest`, `password`, `postgres`) now eat ordinary words in rule text and scopes. The reviewer said this needs the person's call.
  - **Notes:** a quadratic URL regex on a long value; the depth-first walk let the folder cap skip a shallow `.env`; an unencoded `@` in a URL password.
- **Fix round 1, tests first.** The new tests failed before the change.
  - The flag may follow any non-alphanumeric, non-dash character.
  - URL passwords are read from the userinfo (to the last `@`) and from the query string, starting only at `://`, `?` or `&`.
  - The walk now goes level by level with `os.scandir`, never following symlinks.
- All 706 plugin tests pass, and `./test` and `./check` pass. The main-against-new comparison still shows no regressions.
- Updated DECISIONS §15.
- Started the fix check. The over-redaction is left for the person.

**Files changed:** this entry only, in this checkout. In the scratch clone: `scrub.py`, `test_plugin_scrub.py`, `DECISIONS.md`, `README.md`.

**Where it stands:** waiting for the fix check, and on the person's call about everyday URL passwords.
