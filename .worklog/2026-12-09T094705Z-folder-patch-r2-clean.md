**Their words:** none since the last entry.

**What I did:**
- Job 4 sent round 2 of its lesson-folder patch, fixing the absolute-path bug I found. It replaces round 1.
- I checked its sha256 and applied it on main `6ec3fab` in a fresh trials clone.
  - `./test` passes, except the throwaway clone's git-hooks check.
  - gitleaks found nothing in it.
- I read the fix. The folder is now followed from the call's own folder and kept only as a path inside the project. It is dropped at the project root and outside the project, so no home path reaches a rule file. The name shadowing I noted is fixed too.
- I sent "clean" to job 4 and slice 3, and asked slice 3 for the sha once it lands.

**Files changed:**
- this entry;
- in the trials folder: one more review clone.

**Where it stands:**
- Main at `6ec3fab` passed the hand-in review.
- The folder patch round 2 is clean and ready to land. Once it is pushed, its sha needs one check that it matches.
