**Their words:** last small docs change, readme known limits, two or three short lines: a plain question or a request with "every time" in it can get one extra stop hook turn. a rule said in another language can be kept without a block. a working command chained with another may not pair with the failure. if claude edits the CLAUDE.md line itself, the proposal can be stale. keep the readme within its line limit. light review, commit, push. if it can't be pushed well before the deadline, drop it and leave main as it is

**What I did:** Audit confirmed c832405 has no blockers. I wrote three README Known-limits lines from the person's words: the Stop hook asking when it needn't, or a rule in another language kept without a block; a chained working command not pairing; and a stale CLAUDE.md proposal after Claude edits the line. README is now 129 lines, inside the 130 limit. I staged it with the work-log entries and started one light `reviewer`, which also checks each line against the code. If it can't land well before the deadline, I drop it and leave main at c832405.

**Files changed:** staged: README.md (three lines) and .worklog entries.

**Where it stands:** not finished: waiting for the light review, then commit and push.
