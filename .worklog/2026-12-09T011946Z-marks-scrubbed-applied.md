**Their words:** (none since the last entry)

**What I did:** The job 5 session sent marks scrubbed r2, built to the person's rule. prompt_marks come from the scrubbed prompt when it mentions a secret or the scrubber changes it, and from the raw prompt otherwise. It also sent a reviewer.md line as a separate patch. I checked both sha256s and applied marks scrubbed r2 to batch 8 cleanly. The fixture re-recorded with the same 2 entries as before, so marks scrubbed changes none. `./test` passed and `./check` has no FAIL. The reviewer.md line needs the person's word here, together with the two clauses from the finishing session. That session also said it once ran `./test` in this checkout, which rewrote the tested-tree record; my later runs have rewritten it since.

**Files changed:** batch 8 staged: DECISIONS.md, solution/hooks/nsit/main.py, nominate.py, scrub.py, tests/fixtures/prompt_hook_main.json, and tests.

**Where it stands:** waiting: the person's word on three reviewer.md clauses, then the pre-check and anchor go in and batch 8's review starts.
