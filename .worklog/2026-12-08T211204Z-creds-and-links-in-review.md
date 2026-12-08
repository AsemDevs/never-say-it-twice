**Their words:**

two units, a failing test first for each, patch and sha to slice 3. one, small, goes first: the check for a prompt that mentions a secret misses credentials and creds, so "prod db credentials are admin / Hunter-22" can end up quoted in a rule file. add them, and weigh cookie and auth against false hits. two: the plugin follows symlinks under its own folders, so a cloned repo with log.md or state.json as a symlink can make it write outside the project or copy a file from my home into it. refuse symlinks for every read and write under .claude/never-say-it-twice and .claude/rules/nsit, the lock file too, and never copy a proposal's file field into the log unchecked

**What I did:**

- Unit 1 (credentials), in a clone of main bb602a0 in the shared trials folder:
  - Wrote failing tests first: 15 failures.
  - `mentions_secret` now counts `credential` anywhere and `cred`/`creds`. `auth` and `cookie` count only as a name part with `=` or `:` after it, weighed against false hits such as "the auth middleware" and "the cookie banner".
  - Every prompt the repo holds reads as before: the recorded prompt-hook hashes include the note's `mentions_secret`.
  - The stand-in review found 1 bug: camelCase `credsFile` was missed, because the lookahead also stopped at a capital. It also made 2 notes: `Authorization:`/`OAUTH=` didn't count, and some false hits weren't written down.
  - Fix round 1, test first (7 failures): the lookahead is lower-case only, `authorization` and `oauth` count, and DECISIONS §6 lists the accepted false hits. All tests and ruff pass. A fresh fix check is running.
- Unit 2 (symlinks), in a second clone of bb602a0:
  - Wrote a new test file first: 10 failures.
  - Added `store.refuse_links`, called before every read, write, lock, log append and rules-folder listing. Proposals name their file to the log, retired.md and Claude only when it's a hand-written file.
  - Recorded it in DECISIONS §3 with two known limits: the race between check and open, and the `/nsit-rules` skill's own Read tool.
  - All 1213 tests and ruff pass. A stand-in review is running.
- Earlier, the round 2 check of the name-parts narrowing reported, and slice 3 queued the pin patch pending the person's word. Both are in earlier entries.

**Files changed:** this entry. In the unit 1 clone: scrub.py, test_plugin_scrub.py, DECISIONS.md. In the unit 2 clone: store.py, proposals.py, tests/test_plugin_no_links.py (new), DECISIONS.md.

**Where it stands:** not finished. Both units are waiting on their reviews; patches go to slice 3, unit 1 first, once each has nothing open.
