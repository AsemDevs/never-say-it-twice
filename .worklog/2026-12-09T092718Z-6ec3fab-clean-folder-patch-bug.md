**Their words:** none since the last entry.

**What I did:**
- Job 4 sent its lesson-folder patch for review, relaying the person's words. I checked its sha256 and applied it on `583929e` in a fresh trials clone. gitleaks found nothing in it, and `./test` is running there.
- I read the patch. It has one bug. A `cd` to an absolute path is kept in the lesson as written, and nothing makes it project-relative. When Claude runs `cd /Users/<name>/<project> && make test`, the user's home path goes into the committed rule file and into the deny text. A `cd` to the project root also gives a folder that tells the next session nothing. I sent job 4 the bug, a fix direction and two notes, and told slice 3 to hold the patch.
- Slice 3 landed cleanup's results r3 and the `.env` patch as `6ec3fab`, with CI green. I checked that:
  - outside the work log, it is identical to the two patches I reviewed;
  - `./check` has no FAIL, and the plugin validates;
  - gitleaks over all commits finds the same fixture-only set as before;
  - no eval key, fake key or personal detail in files or history.
- No blockers on `6ec3fab`.

**Files changed:**
- this entry;
- in the trials folder: one more review clone and another gitleaks report.

**Where it stands:**
- Main at `6ec3fab` has passed the hand-in review, with no blockers.
- The lesson-folder patch isn't clean yet: one bug, sent back to job 4. If it misses the deadline, the person's rule applies: ship without it and add it to the known limits.
