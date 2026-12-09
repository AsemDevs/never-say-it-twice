**Their words:** land failure a fix now, its reruns passed 3 of 3 on a and b. last batch after that: job 4's folder fix, the shop line in the readme, and cleanup's results, one push

**What I did:** I applied job 4's failure-a fix on 5c4d92b (sha256 already checked earlier; clean `git apply --index`). I staged it with the work-log entries and started one light `reviewer`: diff equals patch, `./test`, `./check`, and no README or docs change. I took the person's last batch: job 4's folder fix, the README shop line, and cleanup's results, in one push. I told job 4 and cleanup, and asked who is building the README shop line.

**Files changed:** staged: DECISIONS.md, solution/hooks/nsit/lessons.py, tests/test_plugin_chained_rerun.py, tests/test_plugin_lessons.py, and .worklog entries.

**Where it stands:** not finished: waiting for the light review, then commit and push the failure-a fix.
