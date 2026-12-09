**Their words:** none since the last entry.

**What I did:**
- `./test` passed on the pre-check clone after the duplicate fix. As in every clone, the git-hooks check failed, because a fresh clone hasn't run `./setup`.
- I committed the pre-check as a scratch commit on 0d4d958 and put the anchor change on top.
- `reviewer.md` conflicted as expected. I kept the pre-check's "checkout" clause and added the approved "fetch" clause right after it.
- `./test` passed on the stacked tree apart from the hooks check, and `./check` had no FAIL.
- I saved both patches in the scratchpad:
  - `edit-guard-precheck-r3-on-0d4d958.patch`;
  - `anchor-ignored-folders-r2-on-precheck-r3.patch`.
- A general-purpose fix check is now running. It covers only the four follow-ups: the duplicate fix, the two DECISIONS sentences, the reviewer.md line, and that the stacked anchor diff matches the one already checked.

**Files changed:** this entry. In the scratchpad: the pre-check clone and the two patch files.

**Where it stands:** not finished, waiting on that fix check. After it, both patches go to the shared trials folder with their sha256 and to slice 3.
