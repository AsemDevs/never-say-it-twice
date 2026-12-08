**Their words:**

new unit, a failing test first, goes before the symlink unit. in a real project i kept "never console.log in app/api" with a guard, then said "i changed my mind: console.log is fine in app/api from now on". claude closed with an end tag for r2 and told me the rule was dropped, but the plugin refused the end because my words did not name r2. the rule and its guard stayed, and nothing told me. when an end of a guarded rule is refused, the person must see it: tell claude to say so and to ask me to confirm with the id, and do not let it say the rule is gone. patch and sha to slice 3

count credsfile and cookies. yes probe skill links

**What I did:**

- Refused-end unit, in a clone of main ab933b1:
  - Failing tests first: 2 errors, because the stop was silent.
  - `main._end` now returns an ask for a refused end of a guarded rule. The stop blocks once with it: the rule and its guard are still in force, don't say it was dropped, and ask the person to confirm with the id ("end r1"). Tests cover the person's case end to end, with an add in the same reply and an unguarded end.
  - Recorded it in DECISIONS (When a rule ends) and the README.
  - All 1218 tests and ruff pass. A stand-in review is running.
- Symlink unit: the stand-in review found 2 bugs and 1 note.
  - Several tests passed on main's code too.
  - A refusal partway through lost a rule (a linked retired.md) or settled a proposal before the log refused.
  - Note: other proposal fields still reach the log unchecked.
  - Fix round 1, test first: new tests that fail on main's code (I checked by stashing the code changes for one run) and on the round-0 code. `_refuse_store_links` now checks the whole store at the first touch, and DECISIONS §3 says so and lists the other proposal fields as a known limit.
  - All 1220 tests and ruff pass. A fresh fix check is running.
- Credentials, round 2 (the person's call): failing tests first (5). `creds` now counts anywhere, and `cookies` counts as an assigned name part. Updated DECISIONS §6. All 1207 tests and ruff pass, and a check of this round is running. I told slice 3 to hold the earlier credentials patch and that a replacement is coming.
- Slice 3 said mentions-creds is on tonight's landing list after its current queue. The name-parts pin is in its review.
- Skill-links probe (the person's call): a throwaway project in the shared trials folder with state.json and tasks.md as links to files outside it, each holding a marker. One `claude -p "/nsit-rules"` run with Haiku (Claude Code 2.1.340), a side run, never scored.
  - Both linked reads were denied: "resolves through a symlink to … outside the allowed working directories". No marker reached the reply, and the table said it couldn't read them.
  - Interactively, this would be a permission prompt naming the target, not a silent read.

**Files changed:** this entry. In the refused-end clone: main.py, tests/test_plugin_ending.py, DECISIONS.md, README.md. In the symlink clone: tests/test_plugin_no_links.py, store.py, DECISIONS.md. In the credentials clone: scrub.py, test_plugin_scrub.py, DECISIONS.md. In the trials folder: the probe project, its outside files and run1.jsonl.

**Where it stands:** not finished. Three reviews are running (refused end, symlink fix round 1, credentials round 2). The probe's result goes into DECISIONS §3 in the symlink clone once its fix check reports.
