# Job 2: the scope move deferred to its own unit; the clone is on main; the review started

**Their words:** "yes build scope move, but as its own unit after you hand over the job 2 patch."

**What I did:**
- **Recorded the person's call in DECISIONS.md §10**, in the scratch clone: job 2 updates the anchor path only, and the `paths:` scope move becomes its own unit after the job 2 patch is handed over.
- **Brought the clone up to main's latest commit, `ff46510`.**
  - Main had gained five commits since the clone's last update, two of them touching `tags.py` and `nominate.py`.
  - One conflict, a docstring in `tags.py`: I kept my `parse_every` split and took main's newer wording ("no or an empty `scope`").
  - Putting my changes back left them all staged together, so the modules part and the wiring part are no longer split in git. I'll separate them when I build the patch file.
  - `./test` passes all seven checks.
- **Started a fresh `reviewer` agent** on the job 2 wiring, with the same rules. Told it not to report the two items the person has already ruled on: the deferred scope move and the mid-turn tags question.
- No edits since it started.

**Files changed:** none in the repo (this entry only). In the scratch clone: `DECISIONS.md` and `tags.py` (the conflict).

**Where it stands:** waiting on the reviewer. The person's call on tags written mid-turn is still open.
