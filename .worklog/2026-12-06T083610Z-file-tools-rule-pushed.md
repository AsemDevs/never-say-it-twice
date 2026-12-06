**Their words:** leak scan is clean. commit the control arm log entry, then add a rule to CLAUDE.md: use Read, Grep and Edit for files, no sed, awk or inline python, they hit the read fence and stop the run. reviewer on that, then push everything. yes delete the three trial folders, copies are in results

**What I did:**
- I committed the previous work-log entry on its own as `27a4bd8`, after `./test` passed in the pre-commit gate.
- With Edit, I replaced the CLAUDE.md rule about changing files with a broader one:
  - Read to look, Grep to search, and Edit or Write to change, even when it's the same change in many places;
  - plain `grep` when the session has no Grep tool. This session has none: a Grep call failed again today;
  - no sed, awk or inline python, because they hit the read fence and stop the run;
  - a check that needs python goes in a script in the repo.
- The `reviewer` agent raised one nit: "or pipes into python" either repeated "inline python" or clashed with running a script in the repo. I cut the clause with Edit. It found nothing else: the work-log block is untouched, and the rule follows the public-repo rules.
- `./test` passed. I committed `380b3f7` and pushed main (`ef225b1..380b3f7`): six commits, from `be5fb95` to `380b3f7`.
- I checked that the trials folder held only the three control-run trials, and that copies of all three are in the results folder. Then I deleted the three trials, and the trials folder is now empty.

**Files changed:** CLAUDE.md, and this entry. Three trial folders deleted, outside the repo.

**Where it stands:** done, and waiting for you.
- Everything up to `380b3f7` is pushed. This entry is untracked and goes in with the next commit.
- Next per the plan: build slice 1 itself, then run the plugin arm of the job-1 scenario.
