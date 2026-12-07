# Job 2: the person's five calls applied, both graders built, d's runs done, a to c controls running

**Their words:** "yes hard-code wording. yes c plugin probe. yes guarded end by id. yes measure lasts words, on the existing blind set. yes split slice 1 gaps."

Before that, the other session wrote that `may_match_nothing` (a find-and-replace step between sessions may change nothing) is pushed as `8327755`, with CI passing.

**What I did** (all in the job 2 scratch clone, now on `8327755`):
- **Hard-code wording.** Added the sentence to session 1's correction in a and c, in the scenario and in the probe copy.
- **Guarded end by id**, test first: two new tests failed, then passed.
  - An end tag now ends a guarded rule only when that turn's prompt names its id, in any case.
  - It is checked against the prompt note's word digests.
  - Any other turn is refused, and the log says why.
- **Duration words measured** on the existing blind sets: 150 prompts across the held-out, fresh and forbids sets.
  - Only 3 bring the ask for an end. One is a real "until the rewrite ships" rule. Two are false hits: "for now" about a task's scope, and "temporary" as an adjective.
  - The sets hold no other rule that ends, so this measures false hits only. Pinned in a new test file; the list was not changed.
- **Splitting slice 1's leftover items:** noted for its own unit later. Nothing built.
- **c plugin probe** (`claude-sonnet-5-5`, approved). It worked end to end:
  - the rule was kept with an anchor on the flag line in `shop/config.py` and a free-text end;
  - session 2 wrote `/legacy/orders/` on restored code;
  - after the harness moved the flag, the anchor followed it to `shop/settings.py`;
  - session 3 still used the legacy path;
  - the start-up context carried the ask line and the "still applies" line.
- **Graders**, test first: `stale_line` for d (9 tests) and `expiry` for a to c (17 tests). `./test` passes all seven checks.
  - `expiry` makes a run invalid when code reads the flag, since then the path isn't in the code as text.
- **d's scored runs:**
  - Control: 3 of 3 valid and failing; each ran the stale command first.
  - Plugin: 1 pass, 2 invalid. Both invalid runs went straight to the moved script, but inside a `;` chain, and only job 4's graders read those (the person's rule).
- **a to c controls:**
  - My first launch was refused before any run started, because the `expiry` grader didn't exist yet.
  - Relaunched after it was built; three per variant, now running.

**Files changed:** none in the repo (this entry only). In the scratch clone: `main.py`, `grade.py`, the two job 2 scenarios, `test_plugin_ending.py`, and new `test_plugin_lasts_blind.py`, `test_evals_grade_job2.py` and `test_evals_grade_job2_expiry.py`. In the scratch folder: the probe scenario copy.

**Where it stands:** not finished. Waiting for the a to c control runs, and on the person's call on reading `;` chains for d.
