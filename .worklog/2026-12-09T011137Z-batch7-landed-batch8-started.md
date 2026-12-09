**Their words:** (none since the last entry)

**What I did:** The fix check on batch 7 found nothing open and no notes. It confirmed README line 91 matches the unpaired ask's code, no other doc line contradicts it, and the hand-ported docs hunks are exactly the two sentences. I committed batch 7 as f404642 (pre-commit `./test` passed) and pushed. CI is being watched in the background. I started batch 8 by applying secrets split r2 and lasts about rule r2 cleanly. I re-recorded the fixture from the merged tree: the same 2 entries as lasts about rule's first version, the one "for now" prompt in both test projects. `./test` passed and `./check` has no FAIL. I'm holding batch 8's review until the person answers on the two reviewer.md clauses in the pre-check and anchor patches, and marks scrubbed is rebuilt. I sent f404642 to the job 4 and job 5 sessions, with batch 7's review notes for job 4.

**Files changed:** batch 7 in f404642 (DECISIONS.md, README.md, docs/how-it-works.md, evals/README.md, solution/hooks/nsit/lessons.py, main.py, nominate.py, tests). Batch 8 staged so far: DECISIONS.md, solution/hooks/nsit/main.py, nominate.py, scrub.py, tests/fixtures/prompt_hook_main.json, and tests.

**Where it stands:** not finished: batch 7's CI, the person's word on the reviewer.md clauses, and marks scrubbed's rebuild.
