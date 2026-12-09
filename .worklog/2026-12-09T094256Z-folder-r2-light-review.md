**Their words:** (none since the last entry)

**What I did:** The job 4 session sent round 2 of the lesson-folder fix. The folder is now project-relative, resolved from the call's cwd, and None at the root or outside the project, so no absolute or home path reaches a rule file. Round 1 is dropped. Its sha256 matches (37e07f5b…), and it applied cleanly with a plain `git apply --index` on 6ec3fab. I staged it with the work-log entries and started one light `reviewer`. It lands only once audit's review is also clean.

**Files changed:** staged: solution/hooks/nsit/lessons.py, main.py, store.py, two new test files, docs/how-it-works.md, DECISIONS.md, and .worklog entries.

**Where it stands:** not finished: waiting for the light review and audit's read.
