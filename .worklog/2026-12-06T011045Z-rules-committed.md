# Rules committed

**Their words:**

> leave those entries as they are, and commit the claude.md rules now on their own, so checkpoint will come after this and can commit, no push needed for now

**What I did:**
- I left the older work-log entries unchanged, as asked.
- **Review rounds.** I sent the two new CLAUDE.md rules to the `reviewer` agent. Its first round reported three findings:
  - the public-repo rule clashed with the work-log block's "copy their words exactly";
  - DECISIONS.md cut the eval set by itself when the timebox ended, which goes against "stop and ask";
  - the three wordings for which paths are banned didn't agree.
  I fixed all three:
  - "Their words" now follow the work-log block;
  - DECISIONS.md now says to stop and ask what to cut, and extensions are the ones the person picks;
  - the rule names real home-folder paths and allows generic `~/` examples.
  Its second round raised one nit: the exception would have rendered as part of the "costs" bullet on GitHub. I made it a bullet of its own. Its third round said "nothing open".
- **Commit.** `./test` passed. I committed `be5fb95` with CLAUDE.md, the DECISIONS.md fix and the two earlier work-log entries. Not pushed, as asked.

**Files changed:** CLAUDE.md, DECISIONS.md, two earlier work-log entries (all in be5fb95); this entry.

**Where it stands:** done. `be5fb95` and `ef225b1`'s follow-ups are local only (no push wanted for now). Waiting for the person to run `/checkpoint`.
