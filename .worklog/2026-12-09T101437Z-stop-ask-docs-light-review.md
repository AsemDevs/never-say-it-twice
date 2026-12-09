**Their words:** land stop ask docs

**What I did:** I applied cleanup's stop-ask results docs r2 on a267f6d (clean `git apply --index`; sha256 checked earlier). It changes only README.md (126 lines) and evals/README.md. I staged it with the work-log entries and started one light `reviewer`. It checks the diff against the patch, line 9 and the `## Results` heading, the counts against the 29 run folders, `./test`, `./check` and the guardrails.

**Files changed:** staged: README.md, evals/README.md, and .worklog entries.

**Where it stands:** not finished: waiting for the light review, then commit and push.
