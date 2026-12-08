**Their words:**

for the readme pass later: known limits in the readme are only what a person using it would meet, five or six lines. the small parser edges live in DECISIONS, not the readme

**What I did:**

- The reviewer I started on spoken-secrets round 1 reported four bugs and three notes. It couldn't run code: it traced by hand. The bugs:
  - name guards missing after password;
  - a possessive before a main verb cut;
  - values a new name rule or a case-blind suffix kept (`dev-secret123`, `Pa$$word`, `admin:hunter2pass`, "Starling");
  - joined names (`PGPASSWORD`, `DB_PASS`) missed by the said-line check.
- I told slice 3 the reviewer was done.
- In the clone, tests first, then the fixes:
  - name guards after every noun;
  - after "'s", one word, and a plain word only when it ends its clause;
  - the hyphen-name rule dropped, so `ecdsa-sha2-nistp256` after key is now cut, listed as a limit;
  - `$` back in the symbol set;
  - a `:` name needs two colons or a short last part;
  - capitalised -ed/-ing/-ly is prose only when the clause goes on;
  - joined names caught;
  - already-cut text left alone.
- I put back a slowdown of the "many operators" speed test (0.86 s to 1.13 s, back to 0.88 s) by moving the joined-name check out of the regex.
- Fresh set 3: 0 of 60 kept, 1 of 80 changed (the ecdsa name). Set 2: 0 and 0.
- Note 6 from the review (a guard check can't lean on unquoted words) is recorded in DECISIONS as a cost.
- Following the person's new call on the README, I cut this patch's README addition to one line that a user would meet, pointing to DECISIONS for the shapes.
- Clone ./test: every check passes except "git hooks are on" (expected in a clone).
- I started a general-purpose agent on the reviewer rules for the fix check, in my clone only, as the person asked.

**Files changed:** this entry only. In the clone: scrub.py, DECISIONS.md, README.md, test_plugin_scrub.py, test_plugin_store.py.

**Where it stands:** waiting for the fix check. If nothing is open, I send the patch to slice 3 and start the shell check.
