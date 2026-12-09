**Their words:** entry redacted

batch 7 is only pipe failure, unpaired ask and split fix, push it as soon as its review is clean. everything after goes in batch 8

**What I did:** Batch 6 landed as 0d4d958 (guard paths, the fixed stale rename, stale sentence). Pre-commit `./test` passed, and CI `ci` and `check` both passed. For batch 7, pipe failure and unpaired ask were built before the README split, so their README hunks conflicted with the moved text. I first reset and staged only the split fix. Then, after the person's message, I applied both patches with `--exclude=README.md`, and made their two one-line README edits by hand in docs/how-it-works.md, where that text now lives. The fixture re-recorded unchanged; `./test` passed and `./check` has no FAIL. One `reviewer` is on batch 7, told to check the hand port word for word. The job 5 session sent secrets split r2 and lasts about rule r2 (hashes checked), queued for batch 8. It also sent "marks scrubbed", which changes the person's earlier §15 call and needs their word.

**Files changed:** batch 6 in 0d4d958. Batch 7 staged, not yet committed: DECISIONS.md, docs/how-it-works.md, evals/README.md, solution/hooks/nsit/lessons.py, main.py, nominate.py, tests.

**Where it stands:** not finished: waiting for the batch 7 reviewer, and the person's word on marks scrubbed.
