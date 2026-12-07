**Their words:**

(none since the last entry)

**What I did:**

- The `.env` reviewer found 1 bug: a scope or guard holding a `.env` value was kept broken. With `DB_PASSWORD=admin`, `Edit(app/admin)` became `Edit(app/[redacted]/**)`, which blocks nothing, and a scope `db/postgres/**` became one that loads nowhere, with no ask.
- Its notes:
  - a value glued to a short flag (`-phunter2`) is still kept;
  - a virtualenv folder named `.env` logs a line on every hook call;
  - a multi-word value split by a line break slips past.
- First fix round, tests first: `guards.clean` now refuses a guard the scrubber would change, and `store.add` refuses a rule whose scope it would change. An older guards test that pinned a command guard kept as `[redacted]` (a dead guard too) now expects it refused. DECISIONS §15 records this as *mine*. `./test` passed. I started one fix check; it is still running.
- The "finishing: scrubber cases" session handed over a source-name patch, a rule's source naming the person from the git user name. It is queued after the speed-bounds unit.
- It also says its person gave it the README parts for jobs 2 to 4, so I'm not to write them. It relayed two calls as the person's: the failed speed test needs no escape note, and no job 1 source run. I'm waiting for the person to say these here before acting on them.

**Files changed:** uncommitted: the `.env` patch's seven files, plus `solution/hooks/nsit/guards.py`, `solution/hooks/nsit/store.py`, `tests/test_plugin_scrub.py`, `tests/test_plugin_guards.py`, `DECISIONS.md`

**Where it stands:** waiting for the fix check. Then commit, the speed-bounds unit, push and read CI, then the source-name patch.
