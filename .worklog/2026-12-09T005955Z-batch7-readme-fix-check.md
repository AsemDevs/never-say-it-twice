**Their words:** keep unpaired ask. the fix is that readme line: a reply with no tag gets no second ask, except to guard a rule you said again or after a command that didn't run and a different one worked. docs only, then land it with pipe failure and the split fix

**What I did:** The batch 7 reviewer found one bug, a doc line. README line 91 said a reply with no tag gets no second ask, which the unpaired ask makes untrue. Its notes: `didnt_run` is judged on the whole call's output, so a code failure can ride along an ask that fires anyway; and in an `nsit allow` turn the ask can ask for a lesson that already exists. Following the drop rule, I started to take unpaired ask out. The reverse-apply failed (atomic, nothing changed), and I removed my hand-ported docs sentence. Then the person said to keep it and fix the line. I restored the docs sentence and changed README line 91 to the person's wording. `./test` passed and `./check` has no FAIL. A fresh `reviewer` is doing the fix check on that line only, still running.

**Files changed:** staged, not yet committed: DECISIONS.md, README.md, docs/how-it-works.md, evals/README.md, solution/hooks/nsit/lessons.py, main.py, nominate.py, tests.

**Where it stands:** not finished: waiting for the fix check, then commit and push batch 7.
