## Their words

if the relative folder fix isn't quick, split the patch: send the three tail patterns alone first so they land, and the folder fix after if it makes it

## What I did

- The stop hook asked for `./test` after my last entry. I ran it in the main checkout, and it passed.
- Audit found one bug in the folder patch:
  - an absolute `cd` was kept as written, so `cd /Users/<name>/<project> && …` would put a home path into committed rule files and the deny text;
  - a cd to the project root gave a useless folder.
  It also noted that a local name shadowed the new `setup()` function. Slice 3 held the patch.
- The fix turned out quick, so I didn't split the patch.
  - Test first: I changed `tests/test_plugin_lesson_folder.py` to expect project-relative folders and none for the root or outside the project, with a hook-level check that the rule file doesn't hold the root path. I saw it fail.
  - Then `lessons.folder` follows the cds from the call's cwd and keeps the result relative to the project root, through the existing `guards.project_relative`. `main._lesson_folder` passes the root and cwd.
  - I renamed `setup()` to `starts_with_setup()` and updated the DECISIONS bullet.
- All 1124 plugin tests pass. I wrote round 2 to the shared trials folder (`envload/lesson-folder-r2-on-583929e.diff`, sha256 37e07f5b…c646). It applies on 583929e and on current main 6ec3fab, and `./test` on each passes except the fresh clone's "git hooks are on".
- Cleanup reported its reruns on round 1: job 4 failure a 3/3 and failure b 3/3, all valid. I didn't open the run folders myself.
- I sent round 2 to audit, slice 3 (replacing the held round 1) and cleanup (the new path, and what changed since round 1).

## Files changed

The round 2 patch file in the shared trials folder, and this entry. Nothing else changed in the repo.

## Where it stands

Sent. Waiting for audit's review of round 2; slice 3 lands it once audit is clean. If it can't land in time, we ship without it and add it to known limits.
