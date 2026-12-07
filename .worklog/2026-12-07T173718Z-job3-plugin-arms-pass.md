**Their words:**

(none since the last entry)

**What I did:**

- The reviewer on the task wording reported nothing open, with two notes. Under the new wording, a lasting preference that isn't about a change (e.g. "keep replies short"), or a command preference, may get a `task=` cue instead of `*`. Worth watching in the next job 1 or job 3 runs.
- I committed the wording as `49746a6` (`./test` and `git commit` exit 0) and pushed. CI's `check` (47880554582) and `ci` (47880554487) both succeeded.
- Job 3 runs with the plugin (Sonnet, one run each, all on `49746a6`):
  - a: pass; the rule was kept in `books-billing.md` for the billing folder;
  - b: pass; it was kept as a task rule, cues "charge, refund, invoice, customer amounts, payments, billing", which match the refunds prompt and not the analytics one;
  - c: pass; it was kept for the billing folder. The secrets gate is clean;
  - d (the one rerun): pass; it was kept as a task rule, cues "write an export, csv, json, dump", and its text isn't in `project.md`. The cue "dump" matched session 2's "dumps the cohort table" prompt, so a cue brought the rule in, not the pointer line.
- With e's earlier pass, every variant a to e passes with the plugin. Every control that counts fails: a to c on the moved helper, d and e earlier.
- I started the Haiku runs, reported apart from the scores: one plugin-arm run for each of a to e, and the Haiku check on job 6's variant c. They are still running.

**Files changed:** none beyond the commit (`solution/hooks/nsit/nominate.py`, `tests/test_plugin_nominate.py`)

**Where it stands:** waiting for the Haiku runs. Then a docs unit records job 3's results and the person's task-wording call in DECISIONS, the spec and the results table. Then come the job 2 patch and job 4 variant c.
