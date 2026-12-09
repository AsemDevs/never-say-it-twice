**Their words:** (none since the last entry)

**What I did:** The audit session confirmed 6ec3fab matches what it reviewed, with no blockers. It found one bug in the lesson-folder fix: an absolute `cd` is kept as is, so `cd /Users/<name>/<project> && make test` would write a home path into committed rule files and the deny text. I'm holding the patch: it won't be committed. I'm letting the running light reviewer finish rather than stopping it, to avoid another stuck review mark, and will then unstage the patch. I told job 4 to send a fixed version once audit's review is clean. If it can't land in time, the person said to ship without it and add it to known limits.

**Files changed:** none committed; the folder fix is staged and will be unstaged.

**Where it stands:** waiting: the light reviewer to finish, then unstage; a fixed folder patch from job 4.
