**Their words:**

(none since the last entry)

**What I did:**

- The stand-in review of the stale-rename patch found three bugs, all of which it reproduced:
  - one moved file was taken for its whole folder's rename; flattening, a split across commits and a path used again did the same;
  - the rename history was read twice per session start, and once the walk's time ran out a git-ignored path could be called stale;
  - a "remove" pending from an earlier session and a later "replace" could sit on one line, and a short yes applied the remove.
- Fix round 1, with tests first; all six new tests failed before:
  - a folder counts only when it moved whole into an empty place, and a path used again later is refused;
  - the history and each path's answer are read once per walk, on the shared walk object;
  - out of time, an ignore check that can't answer means "can't tell";
  - raising a "replace" closes a stale "remove" pending on the same line.
- Also from its notes:
  - a project below its repository's top reads its own renames;
  - the proposal says "also names other things" in place of "something still there";
  - the "same-named file wins" test now tells the two lookups apart.
- Two test-side slips (an empty folder git left behind, and a count of every `git log` call) fixed. README and DECISIONS updated. `./test`: all seven checks passed.
- Main moved to a776962 (a landing batch). I three-way applied the patch in a fresh clone with no conflicts; `./test` passed there. Wrote `stale-rename-on-a776962.patch` (sha256 6dfcc44c…) and started a fresh stand-in to check the round's fixes. It is still running.

**Files changed:** this entry. In the shared trials folder: the clones, the patches and the review clones.

**Where it stands:** waiting for the fix check. This is fix round 1 of 2.
