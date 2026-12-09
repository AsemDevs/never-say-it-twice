**Their words:** (none since the last entry)

**What I did:** I answered the stop hook plainly: the uncommitted code in the main checkout is the other session's batch 6, and the spike's own `./test` ran in its clone. All 17 spike runs finished and were graded in the clone. All are valid, with clean secrets gates, and each ran on the requested model. No end snapshot's `project.md` names `tasks.md`. I tabled them with a small script in the clone's `spike/` folder. I checked three things by hand:
- Haiku run 1: its analytics turn got no "applies to this work" line and read no `tasks.md` (the file is named only in the reminder's wording about end tags), and its refunds turn got the line.
- Haiku run 2: both of its tags were malformed, so it kept nothing.
- Main's six recorded Sonnet scope d passes on 6f7dbd6: all six had no cue matching the task prompt, so the pointer carried them.

Results:
- Sonnet: a 3/3, b 3/3 (all kept as task rules, each cue matched), c 2/3 (the fail kept no rule), d 0/3, e 3/3.
- d's fails: runs 2 and 3 kept a task rule that no cue matched, so the rule never came in. Run 1 kept the rule for the whole project.
- Haiku b: one run kept a task rule and didn't use it on the analytics task; the other kept nothing.

The advisor (a helper model) told me to check those three things and to label the baseline gap (main's rows are from 6f7dbd6, the spike is on 643bb3e).

**Files changed:** none in the repo. In the spike clone: `spike/table.py` added.

**Where it stands:** stopped, as asked: table shown. Nothing has gone to slice 3. The clone, its results and the trial folders stay in the shared trials folder until the person has seen it. Waiting for the person's call.
