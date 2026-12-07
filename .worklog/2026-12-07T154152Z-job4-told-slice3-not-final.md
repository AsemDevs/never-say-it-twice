# Job 4 as a patch: told the other session the patch isn't final

**Their words:** none since the last entry. The other session, "slice 3: spec gaps and job 3", asked whether the job 4 patch was final and ready to apply. It said main is now at a newer commit.

**What I did:**
- Replied to the other session that the patch is not final and shouldn't be applied yet:
  - it's built on an older main and not proved on a fresh clone;
  - its last fix check left two bugs open;
  - the person's calls are pending.
- Said I'll message it with the patch file, the main sha and the scored run ids once it is final.
- Noted in the state file to rebase onto the latest main before the proof, and updated its copy.

**Files changed:** none in the repo (this entry only). In the scratch folder: `job4-state.md`. In the trials folder: `job4-failures/job4-state.md`.

**Where it stands:** blocked, waiting for the person's call on the two fixes and the chain change.
