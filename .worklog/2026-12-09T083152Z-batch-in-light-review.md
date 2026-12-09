**Their words:** the stuck review mark is cleared, don't wait. go now: line 9, one light reviewer on its own, commit and push

[the person ran a command at the prompt that removed the stuck review mark file]

**What I did:** My first line 9 edit was still refused, because the mark file was still there. Meanwhile I applied requirements r4 and the env prefix fix with git apply, both cleanly. I told the person the mark hadn't cleared and didn't delete it myself. I also told the Stop hook why I wasn't running `./test` yet: the person said the commit hook runs it, and the tree wasn't final. After the person removed the mark, I changed line 9 to "every test in the final set on `6f7dbd6` passes with the plugin…". I staged it with the work-log entries and started one light `reviewer` on its own for the whole batch: tidy r10, requirements r4, the env prefix fix, and README lines 9 and 25.

**Files changed:** staged, 53 files: README.md, DECISIONS.md, docs/how-it-works.md, solution/hooks/nsit/lessons.py, tests, and .worklog entries.

**Where it stands:** not finished: waiting for the light review, then commit and push.
