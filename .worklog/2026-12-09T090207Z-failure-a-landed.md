**Their words:** continue

drop the shop line, the readme example stays as is

**What I did:** The failure-a light review passed: the diff matches the patch, `./test` passed, `./check` had no FAIL, and README and docs are unchanged. I committed it as 583929e (pre-commit `./test` passed), pushed, and watched CI: `ci` and `check` both passed. The audit session reported its final hand-in review of 5c4d92b: no blockers, what landed matches what it reviewed, secrets clean, and the example-rule blocker resolved. It also reviewed the failure-a fix clean. Cleanup sent results r3 (one added sentence on what ran where), which I hash-checked and confirmed applies on 583929e. The person dropped the README shop line. The last batch is job 4's folder fix plus results r3, one push. I sent 583929e to the audit, cleanup and job 4 sessions.

**Files changed:** DECISIONS.md, solution/hooks/nsit/lessons.py, tests/test_plugin_chained_rerun.py, tests/test_plugin_lessons.py and .worklog entries (in 583929e).

**Where it stands:** waiting for job 4's folder fix, then the last batch.
