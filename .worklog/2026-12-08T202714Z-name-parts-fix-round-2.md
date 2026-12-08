**Their words:**

(none since the last entry; this follows the first fix check's report)

**What I did:**

- The fix check (a fresh stand-in) reported 1 bypass: the same leak class through the allowed end characters. `auth:hunter*2hunter2`, `session:admin,2024xyz`, `cookie: MySecret*2024`, `cookie: AdminPass(99x)` and `session::abc;…` were kept whole. It said fixes 2 and 3 check out.
- Fix round 2, test first: I added its six rows and saw 6 failures. Then I changed the code: the value checked is exactly the run main dropped (up to a space or a quote), and it must fullmatch a shape, with only closing `),;` after it (`*` too after a command name), or a call's arguments after a `::` path.
- I updated the DECISIONS §15 wording to match the code.
- In the clone, all 1205 unit tests pass and ruff is clean.
- Started a fresh stand-in to check round 2 only. This is the second round on the same problem: if it fails, I stop and report.

**Files changed:** this entry. In the trials clone: scrub.py, test_plugin_scrub.py, DECISIONS.md.

**Where it stands:** not finished. I'm waiting for the round 2 fix check.
